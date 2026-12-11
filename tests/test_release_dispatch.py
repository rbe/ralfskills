#!/usr/bin/env python3
"""release-dispatch of the root Makefile against a fake GitHub CLI."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests import support

ROOT = Path(__file__).resolve().parents[1]

# The fake gh logs each call. The repository o/legacy has the default
# branch master, every other one main. Any call on o/broken fails.
FAKE_GH = """#!/bin/sh
printf '%s\\n' "$*" >> "$GH_LOG"
case "$*" in
    *"repos/o/broken"*) echo "fake gh: HTTP 404" >&2; exit 1 ;;
    *"-X POST"*"/actions/workflows/ci.yml/dispatches"*) ;;
    *"repos/o/legacy --jq .default_branch"*) echo master ;;
    *"--jq .default_branch"*) echo main ;;
    *) echo "fake gh: unexpected $*" >&2; exit 2 ;;
esac
"""


class ReleaseDispatch(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        shutil.copytree(ROOT / "skills", self.repo / "skills")
        shutil.copy(ROOT / "Makefile", self.repo / "Makefile")
        (self.repo / "apm.yml").write_text(
            "name: ralfskills\nversion: 0.30.0\n", encoding="utf-8"
        )
        self.git("init", "-q", "-b", "main")
        self.git("add", "--", "apm.yml", "Makefile", "skills")
        self.git("commit", "-q", "-m", "release 0.30.0")
        self.bin = self.root / "bin"
        self.bin.mkdir()
        support.script(self.bin / "gh", FAKE_GH)
        self.log = self.root / "gh.log"

    def git(self, *args):
        return subprocess.run(
            ["git", *args],
            cwd=self.repo,
            env=support.git_env("owner"),
            check=True,
            capture_output=True,
            text=True,
        ).stdout

    def dispatch(self, repos="o/one o/legacy", token="secret"):
        env = support.git_env(
            "owner",
            PATH=f"{self.bin}{os.pathsep}{os.environ['PATH']}",
            GH_LOG=str(self.log),
            DISPATCH_REPOS=repos,
            GH_TOKEN=token,
        )
        return subprocess.run(
            ["make", "--no-print-directory", "release-dispatch", "TOOLS=host"],
            cwd=self.repo,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def calls(self):
        if not self.log.exists():
            return []
        return self.log.read_text(encoding="utf-8").splitlines()

    def test_a_tag_on_head_starts_skills_update_on_each_default_branch(self):
        """id: R-188"""
        self.git("tag", "-a", "v0.30.0", "-m", "RalfSkills v0.30.0")
        result = self.dispatch()
        self.assertEqual(result.returncode, 0, result.stderr)
        posts = [c for c in self.calls() if c.startswith("api -X POST")]
        self.assertEqual(
            posts,
            [
                "api -X POST repos/o/one/actions/workflows/ci.yml/dispatches"
                " -f ref=main -f inputs[job]=skills-update",
                "api -X POST repos/o/legacy/actions/workflows/ci.yml/dispatches"
                " -f ref=master -f inputs[job]=skills-update",
            ],
        )
        self.assertIn(
            "started skills-update in 2 repositories for v0.30.0", result.stdout
        )

    def test_lines_with_carriage_returns_name_each_repository(self):
        """id: R-188"""
        self.git("tag", "-a", "v0.30.0", "-m", "RalfSkills v0.30.0")
        result = self.dispatch(repos="o/one\r\no/legacy")
        self.assertEqual(result.returncode, 0, result.stderr)
        posts = [c for c in self.calls() if c.startswith("api -X POST")]
        self.assertEqual(len(posts), 2)
        self.assertIn("repos/o/one/actions", posts[0])
        self.assertIn("ref=master", posts[1])

    def test_the_output_names_no_repository(self):
        """id: R-188"""
        self.git("tag", "-a", "v0.30.0", "-m", "RalfSkills v0.30.0")
        result = self.dispatch()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("o/one", result.stdout + result.stderr)
        self.assertNotIn("o/legacy", result.stdout + result.stderr)
        self.assertIn("repository 2 of 2", result.stdout)

    def test_head_without_the_tag_starts_nothing(self):
        """id: R-188"""
        self.git("tag", "-a", "v0.29.0", "-m", "RalfSkills v0.29.0")
        result = self.dispatch()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("HEAD does not carry v0.30.0", result.stdout)
        self.assertEqual(self.calls(), [])

    def test_no_repositories_or_no_token_starts_nothing_and_says_so(self):
        """id: R-188"""
        self.git("tag", "-a", "v0.30.0", "-m", "RalfSkills v0.30.0")
        result = self.dispatch(repos="")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("DISPATCH_REPOS is empty", result.stdout)
        result = self.dispatch(token="")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("GH_TOKEN is empty", result.stdout)
        self.assertEqual(self.calls(), [])

    def test_a_failed_dispatch_fails_after_every_repository_was_tried(self):
        """id: R-188"""
        self.git("tag", "-a", "v0.30.0", "-m", "RalfSkills v0.30.0")
        result = self.dispatch(repos="o/broken o/one")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("repository 1 of 2: the dispatch failed", result.stderr)
        self.assertIn("1 of 2 dispatches failed for v0.30.0", result.stderr)
        posts = [c for c in self.calls() if c.startswith("api -X POST")]
        self.assertEqual(len(posts), 1)
        self.assertIn("repos/o/one/", posts[0])


if __name__ == "__main__":
    unittest.main()
