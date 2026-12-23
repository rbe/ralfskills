#!/usr/bin/env python3
"""pull-request of gh.mk and history-close of index.mk against a fake GitHub CLI and a local remote."""

import shutil
import tempfile
import unittest
from pathlib import Path

from tests import support

ROOT = Path(__file__).resolve().parents[1]

# The fake gh logs each call. It holds one pull request: a POST writes its
# description to $GH_LOG.body, a PATCH replaces it, and a list finds it.
FAKE_GH = """#!/bin/sh
printf '%s\\n' "$*" >> "$GH_LOG"
case "$*" in
    *"-X POST"*"/pulls"*) cp build/pull-request-body.md "$GH_LOG.body"; echo "https://github.invalid/o/r/pull/9" ;;
    *"-X PATCH"*"/pulls/9"*) cp build/pull-request-body.md "$GH_LOG.body"; echo "https://github.invalid/o/r/pull/9" ;;
    *"/pulls?head="*) if [ -e "$GH_LOG.body" ]; then echo "9 https://github.invalid/o/r/pull/9"; fi ;;
    *"/pulls/9"*) cat "$GH_LOG.body" ;;
    *) echo "fake gh: unexpected $*" >&2; exit 2 ;;
esac
"""


def history(slug, review="The gates passed.", plan="Not invoked."):
    return (
        "---\n"
        f"id: H-2026-12-13-{slug}\n"
        f"title: {slug}\n"
        "adrs: []\n"
        "skills: [r-review]\n"
        "roadmap: [W-3]\n"
        "proposals: []\n"
        "---\n\n"
        f"# {slug}\n\n"
        f"## Plan\n\n{plan}\n\n"
        "## Develop\n\nThe target closes.\n\n"
        f"## Review\n\n{review}\n"
    )


class PullRequestCloses(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.origin = self.root / "origin.git"
        support.git(self.root, "init", "-q", "--bare", "-b", "main", str(self.origin))
        self.project = self.root / "project"
        self.project.mkdir()
        shutil.copytree(ROOT / "skills", self.project / ".claude" / "skills")
        self.write("Makefile", "include .claude/skills/r-github-pipeline/sdlc.mk\n")
        self.write(".gitignore", "build/\n")
        self.write(
            "docs/roadmap/W-3.md",
            "---\nid: W-3\ntitle: The close\nkind: feature\n---\n",
        )
        # A history file that is open on main is not a file of the branch.
        self.write("docs/history/H-2026-12-01-old.md", history("old"))
        self.git("init", "-q", "-b", "main")
        self.git("remote", "add", "origin", str(self.origin))
        self.git("add", "--", "Makefile", ".gitignore", "docs", ".claude")
        self.git("commit", "-q", "-m", "project")
        self.git("push", "-q", "origin", "main")
        self.git("checkout", "-q", "-b", "task")
        self.path = support.fake_tool(self.root / "bin", "gh", FAKE_GH)
        self.gh_log = self.root / "gh.log"
        self.name = "docs/history/H-2026-12-13-task.md"

    def write(self, relative, text):
        path = self.project / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def git(self, *args):
        return support.git(self.project, *args, author="t")

    def make(self, *targets, **extra):
        env = support.git_env(
            "t",
            PATH=self.path,
            TOOLS="host",
            GH_TOKEN="t",
            GH_REPO="o/r",
            GH_LOG=str(self.gh_log),
            **extra,
        )
        return support.run_make(self.project, *targets, env=env)

    def description(self):
        return Path(f"{self.gh_log}.body").read_text(encoding="utf-8")

    def commit_task(self, text):
        self.write(self.name, text)
        self.git("add", "--", self.name)
        self.git("commit", "-q", "-m", "work")
        self.git("push", "-q", "-u", "origin", "task")

    def test_pull_request_commits_and_pushes_the_close_before_it_opens_the_pull_request(
        self,
    ):
        """id: R-162"""
        self.commit_task(history("task"))
        result = self.make("pull-request")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("https://github.invalid/o/r/pull/9", result.stdout)
        self.assertEqual(
            self.git("ls-tree", "-r", "--name-only", "origin/task", "docs").split(),
            ["docs/history/H-2026-12-01-old.md"],
        )
        self.assertEqual(
            self.git("log", "-1", "--format=%s", "origin/task").strip(),
            "Close the task of H-2026-12-13-task",
        )
        self.assertIn("-X POST repos/o/r/pulls", self.gh_log.read_text())

    def test_the_description_holds_the_text_of_the_history_file(self):
        """id: R-99"""
        self.commit_task(
            history("task", plan="See [ADR-0001](../adr/ADR-0001.md) first.")
        )
        result = self.make("pull-request", BODY="Merge order: none.")
        self.assertEqual(result.returncode, 0, result.stderr)
        text = self.description()
        self.assertTrue(text.startswith("Merge order: none.\n"))
        self.assertRegex(text, r"<!-- history: H-2026-12-13-task [0-9a-f]{40} -->\n")
        self.assertIn("## Review\n\nThe gates passed.", text)
        work = self.git("rev-parse", "HEAD^").strip()
        self.assertIn(
            f"[ADR-0001](https://github.com/o/r/blob/{work}/docs/adr/ADR-0001.md)", text
        )
        self.assertNotIn("skills: [r-review]", text)
        self.assertIn("-f title=task ", self.gh_log.read_text())

    def test_a_second_run_adds_only_the_text_of_the_new_history_file(self):
        """id: R-99"""
        self.commit_task(history("task"))
        self.assertEqual(self.make("pull-request").returncode, 0)
        self.assertEqual(self.make("pull-request").returncode, 0)
        self.assertNotIn("-X PATCH", self.gh_log.read_text())
        self.commit_task(history("task", review="The owner found a defect."))
        result = self.make("pull-request")
        self.assertEqual(result.returncode, 0, result.stderr)
        text = self.description()
        self.assertEqual(text.count("<!-- history: H-2026-12-13-task "), 2)
        self.assertEqual(text.count("The gates passed."), 1)
        self.assertEqual(text.count("The owner found a defect."), 1)

    def test_the_delete_of_an_old_history_file_adds_no_text(self):
        """id: R-99"""
        self.git("rm", "-q", "--", "docs/history/H-2026-12-01-old.md")
        self.git("commit", "-q", "-m", "Delete the old history file")
        result = self.make("pull-request")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.description(), "- Delete the old history file\n")

    def test_the_close_stops_when_the_history_file_is_not_committed(self):
        """id: R-58"""
        self.commit_task(history("task"))
        self.write(self.name, history("task", review="A later edit."))
        result = self.make("history-close")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("not committed", result.stderr)
        self.assertTrue((self.project / self.name).exists())

    def test_the_close_stops_when_a_roadmap_file_is_not_committed(self):
        """id: R-58"""
        self.commit_task(history("task"))
        self.write("docs/roadmap/W-3.md", "---\nid: W-3\ntitle: New\n---\n")
        result = self.make("history-close")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("docs/roadmap/W-3.md", result.stderr)
        self.assertTrue((self.project / self.name).exists())

    def test_a_delete_that_is_not_committed_stops_the_pull_request(self):
        """id: R-58"""
        self.commit_task(history("task"))
        self.assertEqual(self.make("history-close").returncode, 0)
        self.assertNotEqual(self.make("history-check").returncode, 0)
        result = self.make("pull-request")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(self.name, result.stderr)
        self.assertFalse(self.gh_log.exists())

    def test_the_close_stops_when_another_document_names_the_history_file(self):
        """id: R-58"""
        self.write("docs/roadmap/W-8.md", "Found in H-2026-12-13-task.\n")
        self.git("add", "--", "docs/roadmap/W-8.md")
        self.commit_task(history("task"))
        result = self.make("history-close")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("docs/roadmap/W-8.md names H-2026-12-13-task", result.stderr)
        self.assertTrue((self.project / self.name).exists())

    def test_pull_request_pushes_a_branch_without_a_history_file(self):
        """id: R-162"""
        self.write("notes.md", "A change without a task.\n")
        self.git("add", "--", "notes.md")
        self.git("commit", "-q", "-m", "notes")
        result = self.make("pull-request")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.git("rev-parse", "origin/task"),
            self.git("rev-parse", "HEAD"),
        )
        self.assertIn("-X POST repos/o/r/pulls", self.gh_log.read_text())

    def test_pull_request_opens_no_pull_request_when_the_close_stops(self):
        """id: R-162"""
        self.commit_task(history("task", review="Not invoked yet."))
        result = self.make("pull-request")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Review still `Not invoked yet.`", result.stderr)
        self.assertFalse(self.gh_log.exists())

    def test_history_check_fails_on_an_open_file_of_the_branch_only(self):
        """id: R-58"""
        self.assertEqual(self.make("history-check").returncode, 0)
        self.commit_task(history("task"))
        result = self.make("history-check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(self.name, result.stderr)
        self.assertNotIn("H-2026-12-01-old", result.stderr)


if __name__ == "__main__":
    unittest.main()
