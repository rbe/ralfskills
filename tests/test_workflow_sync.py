#!/usr/bin/env python3
"""workflow-sync and the SDLC_CI default of sdlc.mk against a temporary project."""

import shutil
import tempfile
import unittest
from pathlib import Path

from tests import support

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = Path(".claude/skills/r-github-pipeline/templates")
FIRST = "# One pipeline for any language. Delivery is the container image.\n"


class Project(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        shutil.copytree(ROOT / "skills", self.root / ".claude" / "skills")
        self.write("Makefile", "include .claude/skills/r-github-pipeline/sdlc.mk\n")
        self.git("init", "-q", "-b", "main")

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def read(self, name):
        return (self.root / name).read_text(encoding="utf-8")

    def git(self, *args):
        return support.git(self.root, *args, author="t")

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "state")

    def make(self, *args):
        env = support.git_env(TOOLS="host")
        return support.run_make(self.root, *args, env=env)


class WorkflowSync(Project):
    CI = ".github/workflows/ci.yml"
    CLIENT = ".github/workflows/publish-client.yml"

    def test_the_project_file_becomes_a_copy_of_the_template(self):
        """id: R-183"""
        self.write(self.CI, "# An older workflow.\n")
        result = self.make("workflow-sync")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"{self.CI} is now a copy of its template.", result.stdout)
        self.assertEqual(self.read(self.CI), self.read(str(TEMPLATES / "ci.yml")))

    def test_an_equal_file_stays_and_the_target_says_so(self):
        """id: R-183"""
        self.write(self.CI, self.read(str(TEMPLATES / "ci.yml")))
        result = self.make("workflow-sync")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"{self.CI} is equal to its template.", result.stdout)

    def test_a_file_that_the_project_does_not_have_stays_absent(self):
        """id: R-183"""
        result = self.make("workflow-sync")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / self.CI).exists())
        self.assertFalse((self.root / self.CLIENT).exists())


class PipelineReport(Project):
    # The text of toJSON(needs) in a GitHub run.
    NEEDS = """{
  "setup": {
    "result": "success",
    "outputs": {
      "board-only": "false"
    }
  },
  "publish-container": {
    "outputs": {},
    "result": "skipped"
  }
}"""

    def rows(self):
        text = self.read("build/report/index.md")
        return text.split("| Job | Result |")[1].split("\n\n")[0].splitlines()[2:]

    def test_the_report_lists_the_result_of_each_job_of_needs(self):
        """id: R-196"""
        env = support.git_env(TOOLS="host", NEEDS=self.NEEDS)
        result = support.run_make(self.root, "report", env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.rows(), ["| setup | success |", "| publish-container | skipped |"]
        )

    def test_a_report_without_needs_says_that_no_result_is_recorded(self):
        """id: R-196"""
        self.assertEqual(self.make("report").returncode, 0)
        self.assertEqual(self.rows(), ["| all | not recorded |"])

    def test_make_ci_hands_its_results_to_the_report(self):
        """id: R-98"""
        self.write(
            "Makefile",
            "SDLC_CI = one two report\n"
            "include .claude/skills/r-github-pipeline/sdlc.mk\n"
            "one two:\n\t@true\n",
        )
        result = self.make("ci")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.rows(), ["| one | success |", "| two | success |"])


class DefaultOfSdlcCi(Project):
    def targets(self, render_docs, extra=""):
        self.write(
            "Makefile",
            f"RENDER_DOCS = {render_docs}\n{extra}"
            "include .claude/skills/r-github-pipeline/sdlc.mk\n"
            "show:\n\t@echo '$(SDLC_CI)'\n",
        )
        result = self.make("show")
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.split()

    def test_the_default_holds_docs_when_render_docs_is_one(self):
        """id: R-98"""
        self.assertEqual(
            self.targets("1"),
            "setup build editorconfig format lint test integration coverage "
            "docs report".split(),
        )

    def test_the_default_leaves_docs_out_when_render_docs_is_not_one(self):
        """id: R-98"""
        for value in ("", "0"):
            self.assertEqual(
                self.targets(value),
                "setup build editorconfig format lint test integration coverage "
                "report".split(),
            )

    def test_a_project_value_of_sdlc_ci_is_kept(self):
        """id: R-98"""
        self.assertEqual(self.targets("", "SDLC_CI = setup docs\n"), ["setup", "docs"])


if __name__ == "__main__":
    unittest.main()
