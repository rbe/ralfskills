#!/usr/bin/env python3
"""workflow-sync and the SDLC_CI default of sdlc.mk against a temporary project."""

import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests import support

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = Path(".claude/skills/r-github-pipeline/templates")
FIRST = "# One pipeline for any language. Delivery is the container image.\n"


git_env = support.git_env


def without_block(text, name):
    return re.sub(rf"(?ms)^ *# {name}: keep.*?^ *# End of {name}\.\n", "", text)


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
        return subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
            cwd=self.root,
            env=git_env(),
            check=True,
            capture_output=True,
            text=True,
        )

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "state")

    def make(self, *args):
        env = git_env()
        env["TOOLS"] = "host"
        return subprocess.run(
            ["make", "--no-print-directory", *args],
            cwd=self.root,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )


class WorkflowSync(Project):
    def project_ci(self):
        """The template without the Node block, plus one project line."""
        template = (ROOT / "skills/r-github-pipeline/templates/ci.yml").read_text(
            encoding="utf-8"
        )
        return without_block(template, "Node") + "# project line\n"

    def change_template(self):
        self.write(
            str(TEMPLATES / "ci.yml"),
            self.read(str(TEMPLATES / "ci.yml")).replace(
                FIRST, "# One pipeline, changed by the new tag.\n", 1
            ),
        )

    def test_a_clean_merge_applies_the_template_change_to_the_project_file(self):
        """id: R-183"""
        self.write(".github/workflows/ci.yml", self.project_ci())
        self.commit()
        self.change_template()
        result = self.make("workflow-sync")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(
            "workflow-sync: .github/workflows/ci.yml follows the template change.",
            result.stdout,
        )
        text = self.read(".github/workflows/ci.yml")
        self.assertTrue(text.startswith("# One pipeline, changed by the new tag.\n"))
        self.assertTrue(text.endswith("# project line\n"))
        self.assertNotIn("# Node: keep", text)

    def test_a_change_inside_a_block_the_project_deleted_merges_cleanly(self):
        """id: R-196"""
        template = (ROOT / "skills/r-github-pipeline/templates/ci.yml").read_text(
            encoding="utf-8"
        )
        own = (
            without_block(without_block(template, "Node"), "Gradle")
            + "# project line\n"
        )
        self.write(".github/workflows/ci.yml", own)
        self.commit()
        marker = "# Gradle: keep for a Gradle project.\n"
        self.assertIn(marker, template)
        self.write(
            str(TEMPLATES / "ci.yml"),
            template.replace(marker, marker + "      # a new Gradle line\n").replace(
                FIRST, "# One pipeline, changed by the new tag.\n", 1
            ),
        )
        result = self.make("workflow-sync")
        self.assertEqual(result.returncode, 0, result.stderr)
        text = self.read(".github/workflows/ci.yml")
        self.assertTrue(text.startswith("# One pipeline, changed by the new tag.\n"))
        self.assertNotIn("a new Gradle line", text)
        self.assertNotIn("# Gradle: keep", text)
        self.assertTrue(text.endswith("# project line\n"))

    def test_a_kept_block_still_receives_the_change(self):
        """id: R-196"""
        template = (ROOT / "skills/r-github-pipeline/templates/ci.yml").read_text(
            encoding="utf-8"
        )
        self.write(".github/workflows/ci.yml", self.project_ci())
        self.commit()
        marker = "# Gradle: keep for a Gradle project.\n"
        self.write(
            str(TEMPLATES / "ci.yml"),
            template.replace(marker, marker + "      # a new Gradle line\n", 1),
        )
        result = self.make("workflow-sync")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("a new Gradle line", self.read(".github/workflows/ci.yml"))

    def test_a_conflicting_change_leaves_the_file_unchanged_and_fails(self):
        """id: R-183"""
        own = self.project_ci().replace(FIRST, "# A project first line.\n", 1)
        self.write(".github/workflows/ci.yml", own)
        self.commit()
        self.change_template()
        result = self.make("workflow-sync")
        # The recipe exits 1, and make reports a failed recipe as 2.
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("Error 1", result.stderr)
        self.assertIn(
            "workflow-sync: .github/workflows/ci.yml conflicts with the template "
            "change. Merge it by hand.",
            result.stderr,
        )
        self.assertEqual(self.read(".github/workflows/ci.yml"), own)

    def test_a_missing_publish_client_file_is_skipped(self):
        """id: R-183"""
        self.write(".github/workflows/ci.yml", self.project_ci())
        self.commit()
        self.change_template()
        result = self.make("workflow-sync")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("publish-client", result.stdout + result.stderr)
        self.assertFalse((self.root / ".github/workflows/publish-client.yml").exists())

    def test_an_unchanged_template_leaves_the_file_and_says_so(self):
        """id: R-183"""
        self.write(".github/workflows/ci.yml", self.project_ci())
        self.commit()
        result = self.make("workflow-sync")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("is unchanged", result.stdout)
        self.assertEqual(self.read(".github/workflows/ci.yml"), self.project_ci())

    def test_workflow_base_names_the_commit_of_the_old_template(self):
        """id: R-183"""
        self.write(".github/workflows/ci.yml", self.project_ci())
        self.commit()
        old = self.git("rev-parse", "HEAD").stdout.strip()
        self.change_template()
        self.commit()
        result = self.make("workflow-sync", f"WORKFLOW_BASE={old}")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(
            self.read(".github/workflows/ci.yml").startswith(
                "# One pipeline, changed by the new tag.\n"
            )
        )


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
        """id: R-184"""
        self.assertEqual(
            self.targets("1"),
            "setup build editorconfig format lint test integration coverage "
            "docs report".split(),
        )

    def test_the_default_leaves_docs_out_when_render_docs_is_not_one(self):
        """id: R-184"""
        for value in ("", "0"):
            self.assertEqual(
                self.targets(value),
                "setup build editorconfig format lint test integration coverage "
                "report".split(),
            )

    def test_a_project_value_of_sdlc_ci_is_kept(self):
        """id: R-184"""
        self.assertEqual(self.targets("", "SDLC_CI = setup docs\n"), ["setup", "docs"])


if __name__ == "__main__":
    unittest.main()
