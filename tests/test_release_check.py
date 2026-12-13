#!/usr/bin/env python3
"""release-check of the root Makefile against a temporary repository."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests import support

ROOT = Path(__file__).resolve().parents[1]


def git_env():
    return support.git_env("owner")


class ReleaseCheck(unittest.TestCase):
    def setUp(self):
        self.repo = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.repo, ignore_errors=True)
        shutil.copytree(ROOT / "skills", self.repo / "skills")
        shutil.copy(ROOT / "Makefile", self.repo / "Makefile")
        self.git("init", "-q", "-b", "main")
        self.write("apm.yml", "name: ralfskills\nversion: 0.36.0\n")
        self.commit("apm.yml", "Makefile", "skills")
        self.git("checkout", "-q", "-b", "change")

    def git(self, *args):
        return subprocess.run(
            ["git", *args],
            cwd=self.repo,
            env=git_env(),
            check=True,
            capture_output=True,
            text=True,
        ).stdout

    def write(self, name, text):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, *paths):
        self.git("add", "--", *paths)
        self.git("commit", "-q", "-m", "change")

    def release_check(self):
        return subprocess.run(
            ["make", "--no-print-directory", "release-check"],
            cwd=self.repo,
            env=git_env(),
            capture_output=True,
            text=True,
            check=False,
        )

    def test_a_change_that_keeps_the_version_passes(self):
        """id: R-205"""
        self.write("skills/r-plan/NOTE.md", "A change.\n")
        self.commit("skills/r-plan/NOTE.md")
        result = self.release_check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("unchanged", result.stdout)

    def test_a_release_pull_request_with_only_the_version_passes(self):
        """id: R-205"""
        self.write("apm.yml", "name: ralfskills\nversion: 0.37.0\n")
        self.commit("apm.yml")
        result = self.release_check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("from 0.36.0 to 0.37.0", result.stdout)

    def test_a_release_pull_request_with_a_note_file_fails(self):
        """id: R-205"""
        self.write("apm.yml", "name: ralfskills\nversion: 0.37.0\n")
        self.write("docs/releases/v0.37.0.md", "# v0.37.0\n")
        self.commit("apm.yml", "docs/releases")
        result = self.release_check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("docs/releases/v0.37.0.md", result.stderr)

    def test_a_change_that_also_raises_the_version_fails_and_names_the_file(self):
        """id: R-205"""
        self.write("apm.yml", "name: ralfskills\nversion: 0.37.0\n")
        self.write("skills/r-plan/NOTE.md", "A change.\n")
        self.commit("apm.yml", "skills/r-plan/NOTE.md")
        result = self.release_check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("skills/r-plan/NOTE.md", result.stderr)
        self.assertIn("R-205", result.stderr)

    def test_the_default_branch_after_the_merge_passes(self):
        """id: R-205"""
        self.write("apm.yml", "name: ralfskills\nversion: 0.37.0\n")
        self.commit("apm.yml")
        self.git("checkout", "-q", "main")
        self.git("merge", "-q", "--no-edit", "change")
        result = self.release_check()
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
