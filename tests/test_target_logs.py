#!/usr/bin/env python3
"""The output of a contract target goes to build/logs/<target>.log."""

import shutil
import tempfile
import unittest
from pathlib import Path

from tests import support

ROOT = Path(__file__).resolve().parents[1]


class TargetLogTest(unittest.TestCase):
    def project(self, lines, include="r-project-setup/project.mk"):
        """A temporary project whose Makefile has the given lines before the include."""
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        shutil.copytree(ROOT / "skills", root / ".claude" / "skills")
        (root / "Makefile").write_text(
            "".join(line + "\n" for line in lines)
            + f"include .claude/skills/{include}\n",
            encoding="utf-8",
        )
        return root

    def make(self, root, *args, ci=False):
        env = support.clean_env("CI", "LOG_QUIET", "RALFSKILLS_LOG")
        if ci:
            env["CI"] = "true"
        return support.run_make(root, *args, env=env)

    def test_a_passing_target_prints_one_line_and_keeps_its_output_in_the_log(self):
        """id: R-206"""
        root = self.project(["LINT_CMD = @printf 'first\\nsecond\\nthird\\n'"])
        result = self.make(root, "lint")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(result.stdout.splitlines()), 1, result.stdout)
        self.assertIn("lint: passed in", result.stdout)
        self.assertIn("build/logs/lint.log (3 lines)", result.stdout)
        log = (root / "build" / "logs" / "lint.log").read_text(encoding="utf-8")
        self.assertEqual(log, "first\nsecond\nthird\n")

    def test_a_failing_target_prints_the_last_lines_of_its_log(self):
        """id: R-206"""
        root = self.project(
            [
                "LINT_CMD = @i=1; while [ $$i -le 60 ]; do echo row$$i; i=$$((i+1)); done; exit 3"
            ]
        )
        result = self.make(root, "lint")
        self.assertNotEqual(result.returncode, 0)
        # The 40 lines are row22 to row60 and the error line of the inner make.
        self.assertNotIn("row1\n", result.stdout + result.stderr)
        self.assertNotIn("row21\n", result.stderr)
        self.assertIn("row22\n", result.stderr)
        self.assertIn("row60\n", result.stderr)
        self.assertIn("lint: failed with exit", result.stderr)
        log = (root / "build" / "logs" / "lint.log").read_text(encoding="utf-8")
        self.assertIn("row1\n", log)
        self.assertIn("row60\n", log)

    def test_log_tail_sets_the_number_of_lines_of_a_failure(self):
        """id: R-206"""
        root = self.project(["LINT_CMD = @echo early; echo late; exit 1"])
        # The last line of the log is the error line of the inner make.
        result = self.make(root, "lint", "LOG_TAIL=2")
        self.assertNotIn("early", result.stderr)
        self.assertIn("late", result.stderr)

    def test_ci_prints_all_output_and_writes_the_log(self):
        """id: R-206"""
        root = self.project(["LINT_CMD = @printf 'first\\nsecond\\n'"])
        result = self.make(root, "lint", ci=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("first\nsecond\n", result.stdout)
        self.assertNotIn("passed in", result.stdout)
        log = (root / "build" / "logs" / "lint.log").read_text(encoding="utf-8")
        self.assertEqual(log, "first\nsecond\n")

    def test_a_target_writes_its_status_above_the_facts_of_its_command(self):
        """id: R-206"""
        fact = "@echo '\\# Lint' > build/summaries/lint.md; echo 3 files >> build/summaries/lint.md"
        for ci in (False, True):
            root = self.project([f"LINT_CMD = {fact}"])
            result = self.make(root, "lint", ci=ci)
            self.assertEqual(result.returncode, 0, result.stderr)
            text = (root / "build/summaries/lint.md").read_text(encoding="utf-8")
            self.assertRegex(
                text,
                r"\A# lint\n\nStatus: passed after \d+ s\. "
                r"Log: build/logs/lint\.log \(\d+ lines\)\.\n3 files\n\Z",
            )

    def test_a_failed_target_writes_a_failed_summary_and_no_old_facts(self):
        """id: R-206"""
        root = self.project(["LINT_CMD = @exit 4"])
        summary = root / "build/summaries/lint.md"
        summary.parent.mkdir(parents=True)
        summary.write_text("old fact\n", encoding="utf-8")
        self.make(root, "lint", ci=True)
        text = summary.read_text(encoding="utf-8")
        self.assertIn("Status: failed with exit 2", text)
        self.assertNotIn("old fact", text)

    def test_an_empty_command_names_the_variable_to_set(self):
        """id: R-71"""
        root = self.project([])
        support.git(root, "init", "-q")
        for target in ("setup", "build", "test", "format", "lint", "coverage"):
            variable = target.upper() + "_CMD"
            result = self.make(root, f"_contract-{target}")
            self.assertNotEqual(result.returncode, 0, target)
            self.assertIn(f"{target}: stub. Set {variable} before", result.stderr)
        result = self.make(root, "integration")
        self.assertIn("integration: stub. Set INTEGRATION_CMD before", result.stderr)

    def test_a_failing_target_in_ci_keeps_its_exit_code(self):
        """id: R-206"""
        root = self.project(["LINT_CMD = @echo broken; exit 4"])
        result = self.make(root, "lint", ci=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("broken", result.stdout)

    def test_a_dry_run_does_not_run_the_recipe(self):
        """id: R-206"""
        root = self.project(["LINT_CMD = touch ran.txt"])
        self.make(root, "-n", "lint")
        self.assertFalse((root / "ran.txt").exists())
        self.assertFalse((root / "build" / "logs" / "lint.log").exists())

    def test_sdlc_log_inside_a_logged_target_writes_to_the_log_of_that_target(self):
        """id: R-206"""
        root = self.project(
            [
                "LINT_CMD = @$(call SDLC_LOG,lint,_project-lint)",
                "_project-lint:",
                "\t@echo inner-output",
            ],
            include="r-github-pipeline/sdlc.mk",
        )
        result = self.make(root, "lint")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(result.stdout.splitlines()), 1, result.stdout)
        log = (root / "build" / "logs" / "lint.log").read_text(encoding="utf-8")
        self.assertEqual(log.count("inner-output"), 1, log)

    def test_every_agent_target_runs_its_recipe_through_log_run(self):
        """id: R-206"""
        setup = ROOT / "skills" / "r-project-setup"
        text = (setup / "contract.mk").read_text(encoding="utf-8")
        text += (setup / "test-changed.mk").read_text(encoding="utf-8")
        for target in (
            "setup",
            "build",
            "test",
            "editorconfig",
            "format",
            "format-fix",
            "lint",
            "integration",
            "coverage",
            "test-changed",
        ):
            self.assertIn(f"$(call LOG_RUN,{target},_contract-{target})", text)
            self.assertIn(f"\n_contract-{target}:\n", text)


if __name__ == "__main__":
    unittest.main()
