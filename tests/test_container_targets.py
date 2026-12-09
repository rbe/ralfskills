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

    def test_run_builds_the_image_and_starts_it_in_a_pod_with_only_the_host_port(self):
        """id: R-179"""
        before = "RUN_IMAGE = 1\nPORT = 4173\nHOST_PORT = 8173\nRUN_ARGS = -e A=1\n"
        result = self.make(before, "", "-n", "run")
        self.assertEqual(result.returncode, 0, result.stderr)
        out = result.stdout
        self.assertIn("podman build", out)
        self.assertLess(out.index("podman build"), out.index("podman pod create"))
        self.assertIn('podman pod rm -f "app-pod"', out)
        self.assertIn('podman rm -f "app"', out)
        self.assertIn(
            'podman pod create --name "app-pod" -p "127.0.0.1:8173:4173"', out
        )
        self.assertEqual(out.count(" -p "), 2, "only the pod publishes a port")
        self.assertIn(
            'podman run -d --pod "app-pod" --name "app" -e PORT=4173 -e A=1 "ghcr.io/o/app"',
            out,
        )
        self.assertIn("app at https://127.0.0.1:8173", out)
        self.assertNotIn("podman image exists", out)

    def test_pod_names_a_pod_and_without_members_starts_none(self):
        """id: R-189"""
        result = self.make("RUN_IMAGE = 1\nPOD = mypod\n", "", "-n", "run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('podman pod create --name "mypod"', result.stdout)
        self.assertIn('--pod "mypod" --name "app"', result.stdout)
        self.assertNotIn("podman image exists", result.stdout)

    def test_members_start_in_the_pod_from_their_images(self):
        """id: R-190"""
        before = (
            "RUN_IMAGE = 1\nPOD_MEMBERS_CMD = printf 'db img:1\\n'\n"
            'POD_MEMBER_ARGS = -v "d/$$name:/data:Z"\n'
            "POD_MEMBER_PREPARE = mkdir -p d/$$name\n"
        )
        result = self.make(before, "", "-n", "run")
        self.assertEqual(result.returncode, 0, result.stderr)
        out = result.stdout
        self.assertIn("members=$(printf 'db img:1\\n');", out)
        self.assertIn("while read -r name image", out)
        self.assertIn('podman image exists "$image"', out)
        self.assertIn("pod: $name is not started: image $image is missing", out)
        self.assertIn("mkdir -p d/$name;", out)
        self.assertIn(
            'podman run -d --pod "app-pod" --name "app-pod-$name" -v "d/$name:/data:Z" "$image" >/dev/null || exit 1',
            out,
        )
        self.assertIn("pod: $name started from $image", out)
        self.assertLess(out.index('--name "app"'), out.index("app-pod-$name"))
        self.assertLess(out.index("app-pod-$name"), out.index("app at https"))

    def test_a_missing_member_image_is_a_line_and_a_failing_command_stops_run(self):
        """id: R-190"""
        shim = self.root / "shim"
        shim.mkdir()
        log = self.root / "podman.log"
        (shim / "podman").write_text(
            "#!/bin/sh\n"
            'echo "$*" >> "$PODMAN_LOG"\n'
            'if [ "$1 $2" = "image exists" ]; then [ "$3" = have:1 ]; exit; fi\n',
            encoding="utf-8",
        )
        (shim / "podman").chmod(0o755)
        env = {
            "PATH": f"{shim}:{os.environ['PATH']}",
            "PODMAN_LOG": str(log),
        }
        (self.root / "Makefile").write_text(
            "RUN_IMAGE = 1\nIMAGE_PREPARE = true\n"
            "POD_MEMBERS_CMD = printf 'a gone:1\\nb have:1\\n'\n"
            "POD_MEMBER_ARGS = -e M=$$name\n" + INCLUDE,
            encoding="utf-8",
        )
        base = {k: v for k, v in os.environ.items() if k not in ("MAKEFLAGS", "PORT")}
        base.update(env, TOOLS="host")

        def run(*a):
            return subprocess.run(
                ["make", "--no-print-directory", "NAME=app", "OWNER=o", *a],
                cwd=self.root,
                env=base,
                capture_output=True,
                text=True,
                check=False,
            )

        ok = run("run")
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertIn("pod: a is not started: image gone:1 is missing", ok.stdout)
        self.assertIn("pod: b started from have:1", ok.stdout)
        calls = log.read_text(encoding="utf-8")
        self.assertIn("run -d --pod app-pod --name app-pod-b -e M=b have:1", calls)
        self.assertNotIn("app-pod-a", calls)
        failing = run("run", "POD_MEMBERS_CMD=exit 3")
        self.assertNotEqual(failing.returncode, 0)
        self.assertNotIn("app at https", failing.stdout)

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

    def test_stop_removes_the_pod_and_the_container(self):
        """id: R-179"""
        result = self.make("RUN_IMAGE = 1\n", "", "-n", "stop")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('podman pod rm -f "app-pod"', result.stdout)
        self.assertIn('podman rm -f "app"', result.stdout)
        self.assertIn("Stopped app-pod", result.stdout)

    def test_a_project_that_defines_run_itself_gets_no_second_definition(self):
        """id: R-179"""
        after = "run:\n\t@echo project-run\nstop:\n\t@echo project-stop\n"
        result = self.make("", after, "run", "stop")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.split(), ["project-run", "project-stop"])
        self.assertNotIn("overriding", result.stderr)


if __name__ == "__main__":
    unittest.main()
