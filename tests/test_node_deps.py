#!/usr/bin/env python3
"""NODE_INSTALL, NODE_DEPS, and NODE_SETUP of node.mk."""

import os
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path

from tests.support import script

ROOT = Path(__file__).resolve().parents[1]
SETUP_DIR = ROOT / "skills" / "r-project-setup"
NODE_MK = ROOT / "skills" / "r-node" / "node.mk"
TEMPLATE = ROOT / "skills" / "r-node" / "templates" / "Makefile.node"

# Records the arguments of each run, one line for each. npm ci creates
# node_modules in the folder of -w below the mounted project.
FAKE_PODMAN = """#!/bin/sh
[ "$1" = run ] || exit 0
printf '%s ' "$@" | tr '\\n' ' ' >> "$CALL_LOG"
echo >> "$CALL_LOG"
sub=""
previous=""
for argument in "$@"; do
    if [ "$previous" = -w ]; then sub="${argument#/work}"; fi
    previous="$argument"
done
case "$*" in
*"npm ci"*) [ -z "$FAIL_CI" ] || exit 1; mkdir -p ".$sub/node_modules/dep" ;;
*"npm audit"*) [ -z "$FAIL_AUDIT" ] || exit 1 ;;
esac
exit 0
"""

# npm of host mode.
FAKE_NPM = """#!/bin/sh
echo "host npm $* in $(pwd)" >> "$CALL_LOG"
[ "$1" != ci ] || mkdir -p node_modules/dep
"""


class NodeDependencies(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name).resolve()
        tools = self.project / "fake-bin"
        tools.mkdir()
        script(tools / "podman", FAKE_PODMAN)
        script(tools / "npm", FAKE_NPM)
        self.log = self.project / "calls.log"
        drop = ("TOOLS", "MAKEFLAGS", "CI", "DEPS_TOKEN", "DEPS_REPOS", "NODE_IMAGE")
        self.env = {k: v for k, v in os.environ.items() if k not in drop}
        self.env["PATH"] = f"{tools}{os.pathsep}{self.env['PATH']}"
        self.env["CALL_LOG"] = str(self.log)

    def tearDown(self):
        self.tmp.cleanup()

    def run_make(self, *args, **env):
        return subprocess.run(
            ["make", "--no-print-directory", *args],
            cwd=self.project,
            env={**self.env, **env},
            capture_output=True,
            text=True,
        )

    def make(self, goal, before="", after="", args=(), **env):
        (self.project / "Makefile").write_text(
            f"{before}include {SETUP_DIR / 'deps-token.mk'}\n"
            f"include {NODE_MK}\n{after}"
            "install:\n\t@$(NODE_INSTALL)\n"
            "deps:\n\t@$(NODE_DEPS)\n"
            "prepare:\n\t@$(NODE_SETUP)\n",
            encoding="utf-8",
        )
        return self.run_make(goal, *args, **env)

    def calls(self):
        if not self.log.exists():
            return []
        return self.log.read_text(encoding="utf-8").splitlines()

    def package(self, folder=".", modules=False):
        root = self.project / folder
        root.mkdir(exist_ok=True)
        (root / "package-lock.json").write_text("{}\n", encoding="utf-8")
        if modules:
            (root / "node_modules").mkdir()

    def test_without_private_repositories_npm_ci_runs_in_the_node_image(self):
        """id: R-2026-12-22-r3u"""
        result = self.make("install")
        self.assertEqual(result.returncode, 0, result.stderr)
        (call,) = self.calls()
        self.assertIn("docker.io/library/node:24-bookworm-slim npm ci", call)
        self.assertNotIn("DEPS_TOKEN", call)
        self.assertNotIn("insteadOf", call)

    def test_private_repositories_run_npm_ci_in_the_full_image_with_the_token(self):
        """id: R-2026-12-22-r3u R-161"""
        for place in ("before", "after"):
            self.log.unlink(missing_ok=True)
            result = self.make("install", **{place: "DEPS_REPOS = o/one o/two\n"})
            self.assertEqual(result.returncode, 0, result.stderr)
            (call,) = self.calls()
            self.assertIn("-e DEPS_TOKEN docker.io/library/node:24-bookworm sh", call)
            self.assertIn("insteadOf", call)
            self.assertIn("npm ci", call)
            self.assertNotIn("bookworm-slim", call)

    def test_the_project_chooses_the_image_of_the_private_install(self):
        """id: R-2026-12-22-r3u"""
        before = "DEPS_REPOS = o/one\nNODE_DEPS_IMAGE = own/node:1\n"
        result = self.make("install", before=before)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("own/node:1 sh -c", self.calls()[0])

    def test_host_mode_runs_npm_from_path_in_the_package_folder(self):
        """id: R-2026-12-22-r3u"""
        self.package("ui")
        before = "DEPS_REPOS = o/one\nNODE_WORKDIR = /work/ui\n"
        result = self.make("deps", before=before, args=("TOOLS=host",))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), [f"host npm ci in {self.project / 'ui'}"])

    def test_deps_does_nothing_without_a_lock_file_or_with_node_modules(self):
        """id: R-2026-12-22-r3u"""
        result = self.make("deps")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.package(modules=True)
        result = self.make("deps")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), [])

    def test_deps_installs_without_node_modules_and_without_an_archive(self):
        """id: R-2026-12-22-r3u"""
        self.package("ui")
        result = self.make("deps", before="NODE_WORKDIR = /work/ui\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("-w /work/ui", self.calls()[0])
        self.assertTrue((self.project / "ui" / "node_modules").is_dir())

    def test_deps_unpacks_the_archive_of_setup_into_the_package_folder(self):
        """id: R-2026-12-22-r3u"""
        self.package("ui")
        packed = self.project / "packed" / "node_modules"
        (packed / "dep").mkdir(parents=True)
        (self.project / "build" / "deps").mkdir(parents=True)
        with tarfile.open(self.project / "build/deps/node_modules.tar", "w") as tar:
            tar.add(packed, arcname="node_modules")
        result = self.make("deps", before="NODE_WORKDIR = /work/ui\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.project / "ui" / "node_modules" / "dep").is_dir())
        self.assertEqual(self.calls(), [])

    def test_setup_in_ci_packs_node_modules_and_writes_the_summary(self):
        """id: R-2026-12-22-r3u"""
        self.package("ui")
        result = self.make("prepare", before="NODE_WORKDIR = /work/ui\n", CI="true")
        self.assertEqual(result.returncode, 0, result.stderr)
        with tarfile.open(self.project / "build/deps/node_modules.tar") as tar:
            self.assertIn("node_modules/dep", tar.getnames())
        summary = (self.project / "build/summaries/setup.md").read_text("utf-8")
        self.assertEqual(summary, "# setup\n\nNode 24. Dependencies packed.\n")
        self.assertIn("npm audit --audit-level=high", self.calls()[1])

    def test_setup_outside_ci_packs_nothing(self):
        """id: R-2026-12-22-r3u"""
        result = self.make("prepare")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.project / "build").exists())

    def test_an_audit_finding_only_warns(self):
        """id: R-2026-12-22-r3u"""
        result = self.make("prepare", CI="true", FAIL_AUDIT="1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("advisories; continuing", result.stdout)
        self.assertTrue((self.project / "build/deps/node_modules.tar").is_file())

    def test_a_failed_install_fails_setup_and_packs_nothing(self):
        """id: R-2026-12-22-r3u"""
        result = self.make("prepare", CI="true", FAIL_CI="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.project / "build").exists())
        self.assertEqual(len(self.calls()), 1)

    def test_a_project_value_before_or_after_the_include_wins(self):
        """id: R-2026-12-22-r3u"""
        values = (
            "NODE_INSTALL = echo own-install\n"
            "NODE_DEPS = echo own-deps\n"
            "NODE_SETUP = echo own-setup\n"
        )
        goals = (
            ("install", "own-install"),
            ("deps", "own-deps"),
            ("prepare", "own-setup"),
        )
        for place in ("before", "after"):
            for goal, word in goals:
                result = self.make(goal, **{place: values})
                self.assertEqual(result.stdout.strip(), word, f"{place} {goal}")
        self.assertEqual(self.calls(), [])

    def test_the_node_block_of_the_image_template_keeps_the_install_of_node_mk(self):
        """id: R-2026-12-22-r3u"""
        image = ROOT / "skills/r-github-pipeline/templates/Makefile.image"
        text = image.read_text(encoding="utf-8")
        self.assertNotRegex(text, r"(?m)^NODE_DEPS\b")
        self.assertNotIn("node_modules.tar", text)

    def test_make_setup_of_the_template_checks_the_token_and_then_installs(self):
        """id: R-2026-12-22-r3u R-161"""
        text = TEMPLATE.read_text(encoding="utf-8")
        self.assertIn("\nSETUP_CMD = $(NODE_SETUP)\n", text)
        self.assertNotRegex(text, r"(?m)^NODE_DEPS \??=")
        text = text.replace(".claude/skills/", f"{ROOT}/skills/")
        (self.project / "Makefile").write_text(
            "DEPS_REPOS = o/one\n" + text, encoding="utf-8"
        )
        result = self.run_make("setup", CI="true", DEPS_TOKEN="")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.calls(), [])
        result = self.run_make("setup", CI="true", DEPS_TOKEN="x")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("node:24-bookworm sh -c", self.calls()[0])
        self.assertTrue((self.project / "build/deps/node_modules.tar").is_file())


if __name__ == "__main__":
    unittest.main()
