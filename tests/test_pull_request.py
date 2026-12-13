#!/usr/bin/env python3
"""pull-request of gh.mk and history-close of index.mk against a fake GitHub CLI and a local remote."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests import support

ROOT = Path(__file__).resolve().parents[1]

# The fake gh logs each call. It finds no open pull request and opens one.
FAKE_GH = """#!/bin/sh
printf '%s\\n' "$*" >> "$GH_LOG"
case "$*" in
    *"-X POST"*"/pulls"*) echo "https://github.invalid/o/r/pull/9" ;;
    *"/pulls?head="*) ;;
    *) echo "fake gh: unexpected $*" >&2; exit 2 ;;
esac
"""


def history(slug, status="started", review="The gates passed."):
    return (
        "---\n"
        f"id: H-2026-12-13-{slug}\n"
        f"title: {slug}\n"
        f"status: {status}\n"
        "adrs: []\n"
        "skills: [r-review]\n"
        "roadmap: [W-3]\n"
        "proposals: []\n"
        "---\n\n"
        f"# {slug}\n\n"
        "## Plan\n\nNot invoked.\n\n"
        "## Develop\n\nThe target closes.\n\n"
        f"## Review\n\n{review}\n\n"
        "## Release\n\nNot invoked yet.\n"
    )


class PullRequestCloses(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.origin = self.root / "origin.git"
        subprocess.run(
            ["git", "init", "-q", "--bare", "-b", "main", str(self.origin)],
            env=support.git_env(),
            check=True,
        )
        self.project = self.root / "project"
        self.project.mkdir()
        shutil.copytree(ROOT / "skills", self.project / ".claude" / "skills")
        self.write("Makefile", "include .claude/skills/r-github-pipeline/sdlc.mk\n")
        self.write(".gitignore", "build/\n")
        self.write(
            "docs/ROADMAP.md", "| Id | Title |\n| --- | --- |\n| W-3 | The close |\n"
        )
        # A history file that is open on main is not a file of the branch.
        self.write("docs/history/H-2026-12-01-old.md", history("old"))
        self.git("init", "-q", "-b", "main")
        self.git("remote", "add", "origin", str(self.origin))
        self.git("add", "--", "Makefile", ".gitignore", "docs", ".claude")
        self.git("commit", "-q", "-m", "project")
        self.git("push", "-q", "origin", "main")
        self.git("checkout", "-q", "-b", "task")
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        support.script(bin_dir / "gh", FAKE_GH)
        self.path = f"{bin_dir}{os.pathsep}{os.environ['PATH']}"
        self.gh_log = self.root / "gh.log"
        self.name = "docs/history/H-2026-12-13-task.md"

    def write(self, relative, text):
        path = self.project / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def git(self, *args):
        return subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
            cwd=self.project,
            env=support.git_env(),
            check=True,
            capture_output=True,
            text=True,
        )

    def make(self, *targets):
        env = support.git_env(author="t")
        env.update(
            PATH=self.path,
            TOOLS="host",
            GH_TOKEN="t",
            GH_REPO="o/r",
            GH_LOG=str(self.gh_log),
        )
        return subprocess.run(
            ["make", "--no-print-directory", *targets],
            cwd=self.project,
            env=env,
            capture_output=True,
            text=True,
        )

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
        pushed = self.git("show", "origin/task:" + self.name).stdout
        self.assertIn("status: closed", pushed)
        self.assertIn(
            "The merge of the branch `task` into `main` ships this slice.", pushed
        )
        self.assertNotIn("W-3", self.git("show", "origin/task:docs/ROADMAP.md").stdout)
        self.assertEqual(
            self.git("log", "-1", "--format=%s", "origin/task").stdout.strip(),
            "Close the task of H-2026-12-13-task",
        )
        self.assertIn(
            "status: started",
            (self.project / "docs/history/H-2026-12-01-old.md").read_text(),
        )
        self.assertIn("-X POST repos/o/r/pulls", self.gh_log.read_text())

    def test_pull_request_pushes_a_branch_without_a_history_file(self):
        """id: R-162"""
        self.write("notes.md", "A change without a task.\n")
        self.git("add", "--", "notes.md")
        self.git("commit", "-q", "-m", "notes")
        result = self.make("pull-request")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.git("rev-parse", "origin/task").stdout,
            self.git("rev-parse", "HEAD").stdout,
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
