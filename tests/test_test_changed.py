#!/usr/bin/env python3
"""The default of test-changed in node.mk, whatever the include order."""

import os
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Records its arguments, as node and npm would run in Podman.
FAKE_NODE = """#!/bin/sh
echo "$@" >> "$NODE_LOG"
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
        TOOLS="host",
    )
    return env


class TestChangedDefault(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.project = self.root / "project"
        self.project.mkdir()
        shutil.copytree(ROOT / "skills", self.project / ".claude" / "skills")
        node = self.root / "node"
        node.write_text(FAKE_NODE, encoding="utf-8")
        node.chmod(node.stat().st_mode | stat.S_IEXEC)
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
        self.assertIn("test-changed: stub", result.stderr)


if __name__ == "__main__":
    unittest.main()
