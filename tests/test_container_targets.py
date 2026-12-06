#!/usr/bin/env python3
"""The HTTP smoke check, run, and stop of container.mk, read from make -n."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

INCLUDE = "include .claude/skills/r-github-pipeline/sdlc.mk\n"


class ContainerTargets(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        shutil.copytree(ROOT / "skills", self.root / ".claude" / "skills")

    def make(self, before, after, *args):
        (self.root / "Makefile").write_text(before + INCLUDE + after, encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if k not in ("MAKEFLAGS", "PORT")}
        env["TOOLS"] = "host"
        return subprocess.run(
            ["make", "--no-print-directory", *args, "NAME=app", "OWNER=o"],
            cwd=self.root,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_a_smoke_path_starts_the_image_and_reads_the_api_and_the_page(self):
        """id: R-178"""
        before = (
            "SMOKE_PATH = /api/health\nSMOKE_NEEDLE = ok\n"
            'SMOKE_PAGE_NEEDLE = id="root"\nPORT = 4173\n'
            "SMOKE_RUN_ARGS = -e ORGME_HTTPS=1\n"
        )
        result = self.make(before, "", "-n", "image-ci")
        self.assertEqual(result.returncode, 0, result.stderr)
        out = result.stdout
        self.assertIn(
            'podman run -d --name "$name" -e PORT=4173 -e ORGME_HTTPS=1 "localhost/app:ci"',
            out,
        )
        self.assertIn("name=app-smoke", out)
        self.assertIn('--network "container:$name"', out)
        self.assertIn("docker.io/curlimages/curl:8.17.0", out)
        self.assertIn('"https://127.0.0.1:4173/api/health"', out)
        self.assertIn("grep -qF 'ok'", out)
        self.assertIn("""grep -qF 'id="root"'""", out)
        self.assertIn('"$i" -lt 30', out)
        self.assertIn('podman rm -f "$name"', out)

    def test_an_empty_page_needle_and_a_late_smoke_path_still_work(self):
        """id: R-178"""
        result = self.make(
            "",
            "SMOKE_PATH = /health\nSMOKE_NEEDLE = up\nCURL_IMAGE = c:1\n",
            "-n",
            "image-ci",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('"https://127.0.0.1:443/health"', result.stdout)
        self.assertIn("grep -qF 'up'", result.stdout)
        self.assertIn(" c:1 ", result.stdout)
        self.assertIn("[ -n '' ]", result.stdout)

    def test_without_a_smoke_path_the_image_runs_with_the_smoke_arguments(self):
        """id: R-178"""
        result = self.make("SMOKE_ARGS = --help\n", "", "-n", "image-ci")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('podman run --rm "localhost/app:ci" --help', result.stdout)
        self.assertNotIn("curl", result.stdout)

    def test_run_builds_the_image_and_starts_it_detached_on_the_host_port(self):
        """id: R-179"""
        before = "RUN_IMAGE = 1\nPORT = 4173\nHOST_PORT = 8173\nRUN_ARGS = -e A=1\n"
        result = self.make(before, "", "-n", "run")
        self.assertEqual(result.returncode, 0, result.stderr)
        out = result.stdout
        self.assertIn("podman build", out)
        self.assertLess(out.index("podman build"), out.index("podman run -d"))
        self.assertIn('podman rm -f "app"', out)
        self.assertIn(
            'podman run -d --name "app" -p "127.0.0.1:8173:4173" -e PORT=4173 -e A=1 "ghcr.io/o/app"',
            out,
        )
        self.assertIn('if [ -n "" ]; then', out)

    def test_run_interactive_runs_in_the_foreground(self):
        """id: R-179"""
        before = "RUN_IMAGE = 1\nRUN_INTERACTIVE = 1\n"
        result = self.make(before, "", "-n", "run", "ARGS=owner/repo")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(
            'podman run --rm -it --name "app" -p "127.0.0.1:8443:443" -e PORT=443  "ghcr.io/o/app" owner/repo',
            result.stdout,
        )
        self.assertIn('if [ -n "1" ]; then', result.stdout)

    def test_run_refuses_a_host_port_of_1024_or_lower_before_it_builds(self):
        """id: R-179"""
        for port in ("80", "1024"):
            with self.subTest(port=port):
                result = self.make("RUN_IMAGE = 1\n", "", "run", f"HOST_PORT={port}")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("must be above 1024", result.stderr)
                self.assertNotIn("podman", result.stdout)
        refused = self.make("RUN_IMAGE = 1\n", "", "run", "HOST_PORT=abc")
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("is not a number", refused.stderr)
        allowed = self.make("RUN_IMAGE = 1\n", "", "-n", "run", "HOST_PORT=1025")
        self.assertEqual(allowed.returncode, 0, allowed.stderr)

    def test_stop_removes_the_container(self):
        """id: R-179"""
        result = self.make("RUN_IMAGE = 1\n", "", "-n", "stop")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('podman rm -f "app"', result.stdout)

    def test_a_project_that_defines_run_itself_gets_no_second_definition(self):
        """id: R-179"""
        after = "run:\n\t@echo project-run\nstop:\n\t@echo project-stop\n"
        result = self.make("", after, "run", "stop")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.split(), ["project-run", "project-stop"])
        self.assertNotIn("overriding", result.stderr)


if __name__ == "__main__":
    unittest.main()
