#!/usr/bin/env python3
"""release-tag of the root Makefile against a temporary repository and remote."""

import unittest

from tests import support


class ReleaseTag(support.CollectionRepository):
    version = "0.24.0"

    def setUp(self):
        super().setUp()
        self.origin = self.root / "origin.git"
        support.git(self.root, "init", "-q", "--bare", "-b", "main", str(self.origin))
        self.git("remote", "add", "origin", str(self.origin))
        self.git("tag", "v0.24.0")
        self.git("tag", "v0.9.0", "HEAD")
        self.git("tag", "not-a-version", "HEAD")

    def release_tag(self, *settings):
        return self.make("release-tag", *settings)

    def remote_tags(self):
        return self.git("tag", "-l", cwd=self.origin).split()

    def test_a_higher_version_creates_an_annotated_tag_and_pushes_it(self):
        """id: R-182"""
        self.write_version("0.25.0")
        self.commit_release("release 0.25.0")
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
        self.commit_release("release 0.10.0")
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
        self.commit_release("older version")
        result = self.release_tag()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("not higher than the newest tag v0.24.0", result.stdout)
        self.assertNotIn("v0.23.0", self.git("tag", "-l").split())
        self.assertEqual(self.remote_tags(), [])

    def test_a_second_run_after_the_tag_creates_nothing_more(self):
        """id: R-182"""
        self.write_version("0.25.0")
        self.commit_release("release 0.25.0")
        self.assertEqual(self.release_tag().returncode, 0)
        again = self.release_tag()
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertIn("exists", again.stdout)
        self.assertEqual(self.remote_tags(), ["v0.25.0"])

    def test_an_apm_yml_without_a_version_stops_the_target(self):
        """id: R-182"""
        (self.repo / "apm.yml").write_text("name: ralfskills\n", encoding="utf-8")
        self.commit_release("no version")
        result = self.release_tag()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no version", result.stderr)


if __name__ == "__main__":
    unittest.main()
