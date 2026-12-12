#!/usr/bin/env python3
"""test-changed: the runner of test-changed.mk and the default of node.mk."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests import support

ROOT = Path(__file__).resolve().parents[1]

# Records its arguments, as node and npm would run in Podman.
FAKE_NODE = """#!/bin/sh
echo "$@" >> "$NODE_LOG"
"""


def git_env():
    # LOG_QUIET=0 shows the output of test-changed, as CI does (R-205).
    return support.git_env("t", TOOLS="host", LOG_QUIET="0")


class Project(unittest.TestCase):
    """A git project with the skills, a fake node, and three source files."""

    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.project = self.root / "project"
        self.project.mkdir()
        shutil.copytree(ROOT / "skills", self.project / ".claude" / "skills")
        node = self.root / "node"
        support.script(node, FAKE_NODE)
        self.node = node
        self.node_log = self.root / "node.log"
        (self.project / "src").mkdir()
        for name in ("src/a.ts", "src/b.mjs", "src/gone.ts"):
            (self.project / name).write_text("x\n", encoding="utf-8")
        self.git("init", "-q", "-b", "main")
        self.git("add", "--", "src", ".claude")
        self.git("commit", "-q", "-m", "base")

    def git(self, *args):
        subprocess.run(
            ["git", *args],
            cwd=self.project,
            env=git_env(),
            check=True,
            capture_output=True,
        )

    def run_make(self, makefile, *settings):
        (self.project / "Makefile").write_text(makefile, encoding="utf-8")
        return subprocess.run(
            [
                "make",
                "--no-print-directory",
                "test-changed",
                f"NODE={self.node}",
                *settings,
            ],
            cwd=self.project,
            env=git_env(),
            capture_output=True,
            text=True,
            check=False,
        )

    def node_calls(self):
        if not self.node_log.exists():
            return []
        return self.node_log.read_text(encoding="utf-8").splitlines()

    def change_files(self):
        (self.project / "src/a.ts").write_text("changed\n", encoding="utf-8")
        (self.project / "src/new.js").write_text("new\n", encoding="utf-8")
        (self.project / "README.md").write_text("doc\n", encoding="utf-8")
        (self.project / "src/gone.ts").unlink()


class TestChangedDefault(Project):
    def run_default(self, first, second):
        makefile = (
            f"include .claude/skills/r-project-setup/{first}\n"
            f"include .claude/skills/r-{second}\n"
        )
        return self.run_make(makefile, f"NODE_LOG={self.node_log}")

    def test_vitest_related_runs_over_the_changed_files_that_exist(self):
        """id: R-181"""
        self.change_files()
        for order in (
            ("project.mk", "node/node.mk"),
            ("../r-github-pipeline/sdlc.mk", "node/node.mk"),
        ):
            with self.subTest(order=order):
                self.node_log.unlink(missing_ok=True)
                result = self.run_default(*order)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(
                    self.node_calls(),
                    ["npm exec -- vitest related --run src/a.ts src/new.js"],
                )

    def test_a_note_replaces_the_run_when_no_source_file_changed(self):
        """id: R-181"""
        (self.project / "README.md").write_text("doc\n", encoding="utf-8")
        result = self.run_default("project.mk", "node/node.mk")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("no changed source file", result.stdout)
        self.assertEqual(self.node_calls(), [])

    def test_a_command_of_the_project_replaces_the_default(self):
        """id: R-181"""
        self.change_files()
        makefile = (
            "TEST_CHANGED_CMD = echo project-command\n"
            "include .claude/skills/r-project-setup/project.mk\n"
            "include .claude/skills/r-node/node.mk\n"
        )
        result = self.run_make(makefile, f"NODE_LOG={self.node_log}")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("project-command", result.stdout)
        self.assertEqual(self.node_calls(), [])

    def test_a_project_without_node_has_no_default(self):
        """id: R-181"""
        result = self.run_make("include .claude/skills/r-project-setup/project.mk\n")
        self.assertNotEqual(result.returncode, 0)
        # With LOG_QUIET=0 the log tee sends stderr to stdout.
        self.assertIn("test-changed: stub", result.stdout + result.stderr)


# Stands in for changed_tests.py --print: prints SELECTED, one test a
# line, or fails when SELECT_FAILS is set.
FAKE_SELECTION = """#!/bin/sh
if [ -n "$SELECT_FAILS" ]; then echo "no coverage map" >&2; exit 3; fi
for name in $SELECTED; do printf '%s\\n' "$name"; done
"""


class TestChangedRunner(Project):
    def setUp(self):
        super().setUp()
        self.python = self.root / "python"
        support.script(self.python, FAKE_SELECTION)

    def run_runner(self, *settings, includes=("r-project-setup/project.mk",)):
        makefile = "".join(f"include .claude/skills/{name}\n" for name in includes)
        return self.run_make(
            makefile,
            f"NODE_LOG={self.node_log}",
            f"PYTHON={self.python}",
            f"TEST_CHANGED_RUNNER={self.node} run",
            *settings,
        )

    def test_the_runner_gets_each_selected_test_after_the_argument(self):
        """id: R-2"""
        result = self.run_runner(
            "SELECTED=t/a.bats t/b.bats", "TEST_CHANGED_ARG=--tests"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("test-changed: t/a.bats t/b.bats", result.stdout)
        self.assertEqual(self.node_calls(), ["run --tests t/a.bats --tests t/b.bats"])

    def test_a_note_replaces_the_run_when_no_test_covers_the_diff(self):
        """id: R-2"""
        result = self.run_runner("SELECTED=")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("no test covers the changed files", result.stdout)
        self.assertEqual(self.node_calls(), [])

    def test_a_failed_selection_fails_the_target_and_runs_no_test(self):
        """id: R-2"""
        result = self.run_runner("SELECTED=t/a.bats", "SELECT_FAILS=1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no coverage map", result.stdout + result.stderr)
        self.assertEqual(self.node_calls(), [])

    def test_a_runner_of_a_node_project_replaces_the_vitest_default(self):
        """id: R-181"""
        self.change_files()
        result = self.run_runner(
            "SELECTED=test/a.test.js",
            includes=("r-project-setup/project.mk", "r-node/node.mk"),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.node_calls(), ["run test/a.test.js"])


if __name__ == "__main__":
    unittest.main()
