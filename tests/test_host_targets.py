#!/usr/bin/env python3
"""HOST_TARGETS of the Make contract: what make lint checks before LINT_CMD."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

MAKEFILE = """LINT_CMD = echo linted
{settings}
include .claude/skills/r-project-setup/project.mk

{targets}
"""

MODEL = "model: ## Host: Run the local model\n\t@:\n"


class HostTargets(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        shutil.copytree(ROOT / "skills", self.root / ".claude" / "skills")

    def lint(self, settings="", targets=MODEL, workflow=None):
        (self.root / "Makefile").write_text(
            MAKEFILE.format(settings=settings, targets=targets), encoding="utf-8"
        )
        if workflow is not None:
            folder = self.root / ".github" / "workflows"
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "ci.yml").write_text(workflow, encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if k not in ("MAKEFLAGS", "CI")}
        env.update(TOOLS="host", LOG_QUIET="0")
        return subprocess.run(
            ["make", "--no-print-directory", "lint", "NAME=app"],
            cwd=self.root,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def failures(self, result):
        return [
            line
            for line in (result.stdout + result.stderr).splitlines()
            if line.startswith("lint: ")
        ]

    def test_without_host_targets_a_host_help_text_and_ci_are_not_checked(self):
        """id: R-2026-12-22-63v"""
        for settings in ("", "HOST_TARGETS ="):
            with self.subTest(settings=settings):
                result = self.lint(settings, workflow="- run: make model\n")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("linted", result.stdout)
                self.assertNotIn("host-targets", result.stdout)

    def test_a_named_target_with_its_help_text_passes(self):
        """id: R-2026-12-22-63v"""
        workflow = "- name: make model\n  run: make lint # make model\n"
        result = self.lint("HOST_TARGETS = model", workflow=workflow)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.failures(result), [])
        self.assertIn("linted", result.stdout)

    def test_a_missing_target_and_a_missing_help_text_fail_before_the_linter(self):
        """id: R-2026-12-22-63v"""
        targets = MODEL + "plain: ## Run it\n\t@:\n"
        result = self.lint("HOST_TARGETS = model gone plain", targets)
        self.assertNotEqual(result.returncode, 0)
        out = self.failures(result)
        self.assertEqual(len(out), 2, out)
        self.assertIn("names gone, but no makefile has that target", out[0])
        self.assertIn("help text of plain does not start", out[1])
        self.assertNotIn("\nlinted", result.stdout)

    def test_a_host_help_text_that_is_not_named_fails(self):
        """id: R-2026-12-22-63v"""
        targets = MODEL + "keys: ## Host: Read the Keychain\n\t@:\n"
        result = self.lint("HOST_TARGETS = model", targets)
        self.assertNotEqual(result.returncode, 0)
        out = self.failures(result)
        self.assertEqual(len(out), 1, out)
        self.assertIn("help text of keys starts with", out[0])

    def test_a_ci_job_that_runs_a_host_target_fails(self):
        """id: R-2026-12-22-63v"""
        for step in (
            "- run: make model\n",
            "  run: |\n    make -s A=1 build model\n",
            '- run: true && make "model"\n',
            "  run: |\n    make -s \\\n      model\n",
        ):
            with self.subTest(step=step):
                result = self.lint("HOST_TARGETS = model", workflow=step)
                self.assertNotEqual(result.returncode, 0)
                out = self.failures(result)
                self.assertEqual(len(out), 1, out)
                self.assertIn(".github/workflows/ci.yml runs make model", out[0])

    def test_a_workflow_with_the_ending_yaml_is_read_too(self):
        """id: R-2026-12-22-63v"""
        folder = self.root / ".github" / "workflows"
        folder.mkdir(parents=True)
        (folder / "night.yaml").write_text("- run: make model\n", encoding="utf-8")
        result = self.lint("HOST_TARGETS = model")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(
            ".github/workflows/night.yaml runs make model", self.failures(result)[0]
        )


if __name__ == "__main__":
    unittest.main()
