#!/usr/bin/env python3
"""The TypeScript typecheck that make lint of a Node project runs."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NODE_MK = ROOT / "skills" / "r-node" / "node.mk"
TEMPLATE = ROOT / "skills" / "r-node" / "templates" / "Makefile.node"

# Stands in for $(NODE): records the npm arguments and fails for the
# tsconfig file named in FAIL_ON.
FAKE_NODE = """#!/bin/sh
echo "$@" >> "$NODE_LOG"
case "$*" in *"-p $FAIL_ON") exit 1 ;; esac
exit 0
"""


class TypecheckInLint(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name)
        fake = self.project / "fake-node"
        fake.write_text(FAKE_NODE, encoding="utf-8")
        fake.chmod(0o755)
        self.log = self.project / "node.log"

    def tearDown(self):
        self.tmp.cleanup()

    def run_typecheck(self, after="", fail_on="none"):
        (self.project / "Makefile").write_text(
            f"NODE = ./fake-node\ninclude {NODE_MK}\n{after}"
            "check:\n\t@$(NODE_TYPECHECK)\n",
            encoding="utf-8",
        )
        env = {k: v for k, v in os.environ.items() if k not in ("TOOLS", "MAKEFLAGS")}
        env.update(NODE_LOG=str(self.log), FAIL_ON=fail_on)
        return subprocess.run(
            ["make", "--no-print-directory", "check"],
            cwd=self.project,
            env=env,
            capture_output=True,
            text=True,
        )

    def calls(self):
        if not self.log.exists():
            return []
        return self.log.read_text(encoding="utf-8").splitlines()

    def test_lint_checks_tsconfig_json_when_it_exists(self):
        """id: R-197"""
        (self.project / "tsconfig.json").write_text("{}\n", encoding="utf-8")
        result = self.run_typecheck()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.calls(), ["npm exec --no -- tsc --noEmit -p tsconfig.json"]
        )

    def test_lint_runs_no_typecheck_without_typescript(self):
        """id: R-197"""
        result = self.run_typecheck()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), [])

    def test_a_project_lists_its_tsconfig_files_after_the_include(self):
        """id: R-197"""
        (self.project / "tsconfig.json").write_text("{}\n", encoding="utf-8")
        result = self.run_typecheck(
            "TYPECHECK_PROJECTS = tsconfig.client.json tsconfig.server.json\n"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.calls(),
            [
                "npm exec --no -- tsc --noEmit -p tsconfig.client.json",
                "npm exec --no -- tsc --noEmit -p tsconfig.server.json",
            ],
        )

    def test_a_type_error_fails_the_check(self):
        """id: R-197"""
        result = self.run_typecheck(
            "TYPECHECK_PROJECTS = a.json b.json\n", fail_on="a.json"
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.calls(), ["npm exec --no -- tsc --noEmit -p a.json"])

    def test_the_template_runs_the_typecheck_in_lint_and_not_in_test(self):
        """id: R-197"""
        commands = {}
        for line in TEMPLATE.read_text(encoding="utf-8").splitlines():
            if " = " in line and not line.startswith("#"):
                name, value = line.split(" = ", 1)
                commands[name] = value
        self.assertTrue(commands["LINT_CMD"].endswith("&& $(NODE_TYPECHECK)"))
        self.assertNotIn("TYPECHECK", commands["TEST_CMD"])


if __name__ == "__main__":
    unittest.main()
