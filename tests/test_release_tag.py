#!/usr/bin/env python3
"""release-tag of the root Makefile against a temporary repository and remote."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def git_env():
    env = {k: v for k, v in os.environ.items() if k != "MAKEFLAGS"}
    env.update(
        GIT_CONFIG_GLOBAL="/dev/null",
        GIT_CONFIG_SYSTEM="/dev/null",
        GIT_AUTHOR_NAME="owner",
        GIT_AUTHOR_EMAIL="owner@example.invalid",
        GIT_COMMITTER_NAME="owner",
        GIT_COMMITTER_EMAIL="owner@example.invalid",
    )
    return env


class ReleaseTag(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.origin = self.root / "origin.git"
        subprocess.run(
            ["git", "init", "-q", "--bare", "-b", "main", str(self.origin)],
            env=git_env(),
            check=True,
        )
        self.repo = self.root / "repo"
        self.repo.mkdir()
        shutil.copytree(ROOT / "skills", self.repo / "skills")
        shutil.copy(ROOT / "Makefile", self.repo / "Makefile")
        self.git("init", "-q", "-b", "main")
        self.git("remote", "add", "origin", str(self.origin))
        self.write_version("0.24.0")
        self.commit("release 0.24.0")
        self.git("tag", "v0.24.0")
        self.git("tag", "v0.9.0", "HEAD")
        self.git("tag", "not-a-version", "HEAD")

    def git(self, *args, cwd=None):
        return subprocess.run(
            ["git", *args],
            cwd=cwd or self.repo,
            env=git_env(),
            check=True,
            capture_output=True,
            text=True,
        ).stdout

    def write_version(self, version):
        (self.repo / "apm.yml").write_text(
            f"name: ralfskills\nversion: {version}\n", encoding="utf-8"
        )

    def commit(self, message):
        self.git("add", "--", "apm.yml", "Makefile", "skills")
        self.git("commit", "-q", "-m", message)

    def release_tag(self, *settings):
        return subprocess.run(
            ["make", "--no-print-directory", "release-tag", *settings],
            cwd=self.repo,
            env=git_env(),
            capture_output=True,
            text=True,
            check=False,
        )

    def remote_tags(self):
        return self.git("tag", "-l", cwd=self.origin).split()

    def test_a_higher_version_creates_an_annotated_tag_and_pushes_it(self):
        """id: R-182"""
        self.write_version("0.25.0")
        self.commit("release 0.25.0")
        result = self.release_tag()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("v0.25.0", result.stdout)
        self.assertEqual(self.git("cat-file", "-t", "v0.25.0").strip(), "tag")
        self.assertEqual(
            self.git("tag", "-n1", "v0.25.0").split(None, 1)[1].strip(),
            "RalfSkills v0.25.0",
        )
        self.assertEqual(
            self.git("rev-parse", "v0.25.0^{commit}").strip(),
            self.git("rev-parse", "HEAD").strip(),
        )
        self.assertIn("v0.25.0", self.remote_tags())

    def test_a_ten_is_higher_than_a_nine(self):
        """id: R-182"""
        self.git("tag", "-d", "v0.24.0")
        self.write_version("0.10.0")
        self.commit("release 0.10.0")
        result = self.release_tag()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("v0.10.0", self.remote_tags())

    def test_the_version_of_the_newest_tag_creates_nothing(self):
        """id: R-182"""
        result = self.release_tag()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("exists", result.stdout)
        self.assertEqual(self.remote_tags(), [])

    def test_a_lower_version_creates_nothing_and_says_why(self):
        """id: R-182"""
        self.write_version("0.23.0")
        self.commit("older version")
        result = self.release_tag()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("not higher than the newest tag v0.24.0", result.stdout)
        self.assertNotIn("v0.23.0", self.git("tag", "-l").split())
        self.assertEqual(self.remote_tags(), [])

    def test_a_second_run_after_the_tag_creates_nothing_more(self):
        """id: R-182"""
        self.write_version("0.25.0")
        self.commit("release 0.25.0")
        self.assertEqual(self.release_tag().returncode, 0)
        again = self.release_tag()
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertIn("exists", again.stdout)
        self.assertEqual(self.remote_tags(), ["v0.25.0"])

    def test_an_apm_yml_without_a_version_stops_the_target(self):
        """id: R-182"""
        (self.repo / "apm.yml").write_text("name: ralfskills\n", encoding="utf-8")
        self.commit("no version")
        result = self.release_tag()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no version", result.stderr)


if __name__ == "__main__":
    unittest.main()
