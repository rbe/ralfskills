#!/usr/bin/env python3
"""skills-bump of skills.mk against a local repository with tags and a fake APM."""

import os
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

APM_YML = "\n".join(
    [
        "name: project",
        "version: 1.0.0",
        "dependencies:",
        "  apm:",
        "    - git: other/thing",
        "      ref: v9.9.9",
        "    - git: rbe/ralfskills",
        "      skills:",
        "        - r-plan",
        "        - r-develop",
        "      ref: {ref}",
        "    - git: another/one",
        "      ref: v8.8.8",
        "",
    ]
)

# Records its arguments, as APM would run in Podman.
FAKE_APM = """#!/bin/sh
echo "$@" >> "$APM_LOG"
"""


def git_env():
    env = {k: v for k, v in os.environ.items() if k != "MAKEFLAGS"}
    env.update(
        GIT_CONFIG_GLOBAL="/dev/null",
        GIT_CONFIG_SYSTEM="/dev/null",
        GIT_AUTHOR_NAME="t",
        GIT_AUTHOR_EMAIL="t@example.invalid",
        GIT_COMMITTER_NAME="t",
        GIT_COMMITTER_EMAIL="t@example.invalid",
    )
    return env


class SkillsBump(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.remote = self.root / "remote"
        self.remote.mkdir()
        self.git(self.remote, "init", "-q", "-b", "main")
        self.git(self.remote, "commit", "-q", "--allow-empty", "-m", "first")
        # v0.10.0 is newer than v0.9.0 by version, not by text. The other
        # tags are no release tags.
        for tag in ("v0.1.0", "v0.10.0", "v0.9.0", "v1.0.0-rc.1", "latest"):
            self.git(self.remote, "tag", tag)
        self.project = self.root / "project"
        (self.project / ".claude").mkdir(parents=True)
        shutil.copytree(ROOT / "skills", self.project / ".claude" / "skills")
        apm = self.root / "apm"
        apm.write_text(FAKE_APM, encoding="utf-8")
        apm.chmod(apm.stat().st_mode | stat.S_IEXEC)
        self.apm = apm
        self.apm_log = self.root / "apm.log"

    def git(self, cwd, *args):
        subprocess.run(
            ["git", *args], cwd=cwd, env=git_env(), check=True, capture_output=True
        )

    def bump(self, ref, *settings):
        (self.project / "apm.yml").write_text(APM_YML.format(ref=ref), encoding="utf-8")
        env = git_env()
        env["APM_LOG"] = str(self.apm_log)
        return subprocess.run(
            [
                "make",
                "--no-print-directory",
                "-f",
                ".claude/skills/r-project-setup/skills.mk",
                "skills-bump",
                f"SKILLS_REPO_URL={self.remote}",
                f"APM={self.apm}",
                *settings,
            ],
            cwd=self.project,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def apm_yml(self):
        return (self.project / "apm.yml").read_text(encoding="utf-8")

    def apm_calls(self):
        if not self.apm_log.exists():
            return []
        return self.apm_log.read_text(encoding="utf-8").splitlines()

    def test_the_pin_moves_to_the_highest_version_tag_and_apm_installs_it(self):
        """id: R-180"""
        result = self.bump("v0.1.0")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("v0.1.0", result.stdout)
        self.assertIn("v0.10.0", result.stdout)
        self.assertEqual(self.apm_yml(), APM_YML.format(ref="v0.10.0"))
        self.assertEqual(self.apm_calls(), ["install --force"])

    def test_a_quoted_ref_is_rewritten_and_other_dependencies_stay(self):
        """id: R-180"""
        result = self.bump('"v0.9.0"')
        self.assertEqual(result.returncode, 0, result.stderr)
        text = self.apm_yml()
        self.assertIn("      ref: v0.10.0\n", text)
        self.assertIn("      ref: v9.9.9\n", text)
        self.assertIn("      ref: v8.8.8\n", text)
        self.assertNotIn('"', text)

    def test_a_current_pin_changes_nothing(self):
        """id: R-180"""
        result = self.bump("v0.10.0")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("current", result.stdout)
        self.assertEqual(self.apm_yml(), APM_YML.format(ref="v0.10.0"))
        self.assertEqual(self.apm_calls(), [])

    def test_a_pin_above_the_newest_tag_changes_nothing(self):
        """id: R-180"""
        result = self.bump("v0.11.0")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.apm_yml(), APM_YML.format(ref="v0.11.0"))
        self.assertEqual(self.apm_calls(), [])

    def test_skills_tag_names_the_tag_in_place_of_the_newest(self):
        """id: R-180"""
        result = self.bump("v0.1.0", "SKILLS_TAG=v0.9.0")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.apm_yml(), APM_YML.format(ref="v0.9.0"))
        self.assertEqual(self.apm_calls(), ["install --force"])

    def test_a_ref_that_is_no_version_tag_stops_the_target(self):
        """id: R-180"""
        result = self.bump("main")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("not a vMAJOR.MINOR.PATCH tag", result.stderr)
        self.assertEqual(self.apm_yml(), APM_YML.format(ref="main"))
        self.assertEqual(self.apm_calls(), [])


if __name__ == "__main__":
    unittest.main()
