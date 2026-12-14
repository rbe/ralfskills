#!/usr/bin/env python3
"""The tool image of tool-image.mk, its use by the contract and by jvm.mk."""

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "skills" / "r-project-setup" / "project.mk"
JVM = ROOT / "skills" / "r-jvm" / "jvm.mk"
CONTAINERFILE = "ARG JDK_IMAGE\nFROM ${JDK_IMAGE}\nRUN true\n"
PROBE = "probe:\n\t$(NODE_LIKE) $(TOOL_IMAGE) npm test\n"
GRADLE_PROBE = "gprobe:\n\t$(GRADLE_RUN) $(GRADLE_TOOL_IMAGE) ./gradlew test\n"


class ToolImage(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def containerfile(self, relative="tools/Containerfile", text=CONTAINERFILE):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def make(self, *args, tools=None, before="", jvm=False, after=""):
        include = f"include {PROJECT}\n" + (f"include {JVM}\n" if jvm else "")
        body = "NODE_LIKE = podman run --rm\nSETUP_CMD = true\n"
        (self.root / "Makefile").write_text(
            f"{before}{body}{include}{PROBE}{GRADLE_PROBE}{after}", encoding="utf-8"
        )
        env = {k: v for k, v in os.environ.items() if k not in ("TOOLS", "MAKEFLAGS")}
        if tools:
            env["TOOLS"] = tools
        return subprocess.run(
            ["make", "--no-print-directory", "NAME=app", *args],
            cwd=self.root,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def dry(self, *args, **kwargs):
        result = self.make("-n", *args, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_a_project_without_a_containerfile_has_no_tool_image_and_builds_nothing(
        self,
    ):
        """id: R-199"""
        out = self.dry("probe")
        self.assertNotIn("podman build", out)
        self.assertNotIn("podman image exists", out)
        result = self.make("-n", "tool-image")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("podman", result.stdout)

    def test_a_containerfile_in_tools_gives_a_checksum_tag_for_any_runner(self):
        """id: R-199"""
        self.containerfile()
        out = self.dry("probe")
        tag = re.search(r"podman run --rm (localhost/app-tools:\d+) npm test", out)
        self.assertIsNotNone(tag, out)
        result = self.make("-n", "tool-image")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f'podman image exists "{tag.group(1)}"', result.stdout)
        self.assertIn(
            f'-t "{tag.group(1)}" -f "tools/Containerfile" "tools/"', result.stdout
        )
        self.assertNotIn("podman run", result.stdout)

    def test_the_tag_changes_with_the_containerfile_and_with_the_build_arguments(self):
        """id: R-199"""
        self.containerfile()
        first = re.search(r"app-tools:(\d+)", self.dry("probe")).group(1)
        self.containerfile(text=CONTAINERFILE + "RUN echo changed\n")
        second = re.search(r"app-tools:(\d+)", self.dry("probe")).group(1)
        third = re.search(
            r"app-tools:(\d+)",
            self.dry("probe", "TOOL_IMAGE_BUILD_ARGS=--build-arg X=1"),
        ).group(1)
        self.assertEqual(len({first, second, third}), 3)

    def test_an_upper_case_project_name_gives_a_lower_case_tool_image_tag(self):
        """id: R-199"""
        self.containerfile()
        out = self.dry("probe", "NAME=EmailToDisk")
        self.assertRegex(
            out, r"podman run --rm localhost/emailtodisk-tools:\d+ npm test"
        )
        self.assertNotIn("EmailToDisk-tools", out)

    def test_a_project_can_name_another_containerfile_and_another_image(self):
        """id: R-199"""
        self.containerfile("ci/Tool.Containerfile")
        out = self.make("-n", "tool-image", "TOOL_CONTAINERFILE=ci/Tool.Containerfile")
        self.assertIn('-f "ci/Tool.Containerfile" "ci/"', out.stdout)
        self.containerfile()
        mine = self.dry("probe", before="TOOL_IMAGE = localhost/mine:1\n")
        self.assertIn("podman run --rm localhost/mine:1 npm test", mine)

    def test_inputs_count_in_the_checksum_and_the_context_can_be_the_root(self):
        """id: R-199"""
        self.containerfile()
        (self.root / "uv.lock").write_text("a\n", encoding="utf-8")
        before = "TOOL_IMAGE_INPUTS = uv.lock\nTOOL_IMAGE_CONTEXT = .\n"
        first = self.make("-s", "tool-image-sum", before=before)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertRegex(first.stdout, r"^\d+\n$")
        self.assertIn(
            f"app-tools:{first.stdout.strip()}", self.dry("probe", before=before)
        )
        (self.root / "uv.lock").write_text("b\n", encoding="utf-8")
        second = self.make("-s", "tool-image-sum", before=before)
        self.assertNotEqual(first.stdout, second.stdout)
        output = self.root / "github-output"
        os.environ["GITHUB_OUTPUT"] = str(output)
        try:
            self.make("-s", "tool-image-sum", before=before)
        finally:
            os.environ.pop("GITHUB_OUTPUT")
        self.assertEqual(
            output.read_text(encoding="utf-8"), f"sum={second.stdout.strip()}\n"
        )
        out = self.make("-n", "tool-image", before=before).stdout
        self.assertIn('-f "tools/Containerfile" "."', out)

    def test_tool_image_sum_prints_nothing_without_a_containerfile(self):
        """id: R-199"""
        result = self.make("-s", "tool-image-sum")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_each_contract_target_ensures_the_tool_image_before_its_command(self):
        """id: R-199"""
        self.containerfile()
        before = "".join(
            f"{name} = echo run-{name}\n"
            for name in (
                "BUILD_CMD",
                "TEST_CMD",
                "FORMAT_CMD",
                "FORMAT_FIX_CMD",
                "LINT_CMD",
                "INTEGRATION_CMD",
                "COVERAGE_CMD",
            )
        )
        for target in (
            "setup",
            "build",
            "test",
            "format",
            "format-fix",
            "lint",
            "integration",
            "coverage",
        ):
            with self.subTest(target=target):
                out = self.make("-n", target, "-o", "doctor", before=before)
                self.assertEqual(out.returncode, 0, out.stderr)
                self.assertIn("podman build", out.stdout)
                self.assertLess(
                    out.stdout.index("podman build"),
                    out.stdout.rindex("true" if target == "setup" else "echo run-"),
                )

    def test_test_changed_ensures_the_tool_image_first(self):
        """id: R-199"""
        self.containerfile()
        out = self.make(
            "-n", "test-changed", before="TEST_CHANGED_CMD = echo changed\n"
        )
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("podman build", out.stdout)
        self.assertLess(
            out.stdout.index("podman build"), out.stdout.index("echo changed")
        )

    def test_without_a_containerfile_a_contract_target_runs_no_image_step(self):
        """id: R-199"""
        out = self.make("-n", "build", before="BUILD_CMD = echo built\n")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertNotIn("podman", out.stdout)
        self.assertIn("echo built", out.stdout)

    def test_host_mode_runs_no_image_step(self):
        """id: R-199"""
        self.containerfile()
        out = self.dry("probe", tools="host")
        self.assertNotIn("podman build", out)
        result = self.make("-n", "tool-image", tools="host")
        self.assertNotIn("podman", result.stdout)

    def test_the_tar_is_loaded_when_it_exists_and_saved_after_a_build(self):
        """id: R-199"""
        self.containerfile()
        out = self.make("-n", "tool-image", "TOOL_IMAGE_TAR=/cache/tool.tar").stdout
        self.assertIn('[ -f "/cache/tool.tar" ]', out)
        self.assertIn('podman load -q -i "/cache/tool.tar"', out)
        self.assertIn('podman save -q -o "/cache/tool.tar" "localhost/app-tools:', out)
        self.assertLess(out.index("podman load"), out.index("podman build"))
        self.assertLess(out.index("podman build"), out.index("podman save"))

    def test_without_a_tar_the_save_step_is_guarded_by_an_empty_test(self):
        """id: R-199"""
        self.containerfile()
        out = self.make("-n", "tool-image").stdout
        self.assertIn("podman build", out)
        self.assertIn('if [ -n "" ]', out)

    def test_the_old_gradle_image_target_is_gone(self):
        """id: R-192"""
        self.containerfile()
        result = self.make("-n", "gradle-image", jvm=True)
        self.assertNotEqual(result.returncode, 0)

    def test_jvm_mk_uses_the_tool_image_and_passes_the_jdk_image_as_build_argument(
        self,
    ):
        """id: R-192"""
        self.containerfile()
        out = self.dry("gprobe", jvm=True)
        tag = re.search(r'podman image exists "(localhost/app-tools:\d+)"', out)
        self.assertIsNotNone(tag, out)
        self.assertIn(
            "--build-arg JDK_IMAGE=docker.io/library/eclipse-temurin:25-jdk", out
        )
        self.assertLess(out.index("podman build"), out.index("podman run"))
        self.assertIn(f"{tag.group(1)} ./gradlew test", out)

    def test_a_failed_tool_image_build_stops_the_recipe(self):
        """id: R-199"""
        self.containerfile()
        fake = self.root / "fakebin"
        fake.mkdir()
        (fake / "podman").write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        (fake / "podman").chmod(0o755)
        after = "chain:\n\t@set -e; $(TOOL_IMAGE_ENSURE) && echo ran; echo after\n"
        env_path = f"{fake}:{os.environ['PATH']}"
        result = self.make("chain", f"PATH={env_path}", after=after)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("after", result.stdout)

    def fake_podman(self, build_status):
        fake = self.root / "fakebin"
        fake.mkdir(exist_ok=True)
        script = (
            '#!/bin/sh\ncase "$1" in\n'
            "  image) exit 1 ;;\n"
            f"  build) i=1; while [ $i -le 50 ]; do echo step $i; i=$((i+1)); done; exit {build_status} ;;\n"
            "esac\n"
        )
        (fake / "podman").write_text(script, encoding="utf-8")
        (fake / "podman").chmod(0o755)
        return f"PATH={fake}:{os.environ['PATH']}"

    def test_a_version_line_of_an_input_does_not_change_the_checksum(self):
        """id: R-2026-12-14-2n4"""
        self.containerfile()
        before = "TOOL_IMAGE_INPUTS = pyproject.toml uv.lock\nTOOL_IMAGE_CONTEXT = .\n"
        lock = 'version = "{0}"\nsdist = {{ url = "https://x/dep-{1}.tar.gz" }}\n'

        def sums(project, dep, *args):
            (self.root / "pyproject.toml").write_text(
                f'[project]\nversion = "{project}"\n', encoding="utf-8"
            )
            (self.root / "uv.lock").write_text(
                lock.format(project, dep), encoding="utf-8"
            )
            result = self.make("-s", "tool-image-sum", *args, before=before)
            self.assertEqual(result.returncode, 0, result.stderr)
            return result.stdout

        first = sums("0.3.1", "1.0")
        self.assertEqual(first, sums("0.4.0", "1.0"))
        self.assertNotEqual(first, sums("0.4.0", "2.0"))
        self.assertNotEqual(
            sums("0.3.1", "1.0", "TOOL_IMAGE_SUM_IGNORE="),
            sums("0.4.0", "1.0", "TOOL_IMAGE_SUM_IGNORE="),
        )

    def prune_podman(self):
        fake = self.root / "fakebin"
        fake.mkdir(exist_ok=True)
        log = self.root / "podman.log"
        script = (
            '#!/bin/sh\necho "$*" >> ' + str(log) + '\ncase "$1" in\n'
            "  image) exit 1 ;;\n"
            "  images) printf '%s\\n' localhost/app-tools:111 \"$TAG\" localhost/app-tools:222 ;;\n"
            '  rmi) [ "$2" != localhost/app-tools:222 ] ;;\n'
            "esac\n"
        )
        (fake / "podman").write_text(script, encoding="utf-8")
        (fake / "podman").chmod(0o755)
        return f"PATH={fake}:{os.environ['PATH']}", log

    def test_a_build_removes_the_other_tags_of_the_tool_image(self):
        """id: R-2026-12-14-2n4"""
        self.containerfile()
        tag = re.search(r"localhost/app-tools:\d+", self.dry("probe")).group(0)
        path, log = self.prune_podman()
        os.environ["TAG"] = tag
        try:
            result = self.make("tool-image", path, "LOG_QUIET=0")
        finally:
            os.environ.pop("TAG")
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = log.read_text(encoding="utf-8")
        self.assertIn("images --filter reference=localhost/app-tools", calls)
        self.assertIn("rmi localhost/app-tools:111", calls)
        self.assertIn("rmi localhost/app-tools:222", calls)
        self.assertNotIn(f"rmi {tag}", calls)
        self.assertIn("tool-image: removed localhost/app-tools:111.", result.stdout)
        self.assertIn(
            "tool-image: localhost/app-tools:222 stays, podman rmi failed.",
            result.stderr,
        )

    def test_tool_image_prune_runs_by_hand_and_not_in_host_mode(self):
        """id: R-2026-12-14-2n4"""
        self.containerfile()
        out = self.dry("tool-image-prune")
        self.assertIn('podman images --filter reference="localhost/app-tools"', out)
        self.assertNotIn("podman build", out)
        self.assertNotIn("podman", self.dry("tool-image-prune", tools="host"))
        (self.root / "tools" / "Containerfile").unlink()
        self.assertNotIn("podman", self.dry("tool-image-prune"))

    def test_a_quiet_tool_image_build_writes_its_output_to_a_log_file(self):
        """id: R-2026-12-13-apt"""
        self.containerfile()
        path = self.fake_podman(0)
        result = self.make("tool-image", path, "LOG_QUIET=1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("step 1", result.stdout + result.stderr)
        self.assertIn("ready. Log: build/logs/tool-image.log", result.stdout)
        log = (self.root / "build" / "logs" / "tool-image.log").read_text()
        self.assertIn("step 50", log)

    def test_a_failed_quiet_tool_image_build_prints_the_tail_of_its_log(self):
        """id: R-2026-12-13-apt"""
        self.containerfile()
        path = self.fake_podman(1)
        result = self.make("tool-image", path, "LOG_QUIET=1", "LOG_TAIL=5")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("step 50", result.stderr)
        self.assertNotIn("step 45\n", result.stderr)
        self.assertIn("failed. Log: build/logs/tool-image.log", result.stderr)

    def test_in_ci_the_tool_image_build_prints_all_its_output(self):
        """id: R-2026-12-13-apt"""
        self.containerfile()
        path = self.fake_podman(0)
        result = self.make("tool-image", path, "LOG_QUIET=0")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("step 1", result.stdout)
        self.assertFalse((self.root / "build" / "logs" / "tool-image.log").exists())

    def test_gradle_podman_adds_the_host_network_only_once(self):
        """id: R-116"""
        before = "pprobe:\n\t$(GRADLE_PODMAN) test\n"
        plain = self.make("-n", "pprobe", jvm=True, after=before)
        self.assertEqual(plain.returncode, 0, plain.stderr)
        self.assertEqual(plain.stdout.count("--network host"), 1, plain.stdout)
        netted = self.make(
            "-n", "pprobe", "PODMAN_NET_ARGS=--network host", jvm=True, after=before
        )
        self.assertEqual(netted.returncode, 0, netted.stderr)
        self.assertEqual(netted.stdout.count("--network host"), 1, netted.stdout)

    def test_jvm_mk_without_a_containerfile_uses_the_jdk_image(self):
        """id: R-192"""
        out = self.dry("gprobe", jvm=True)
        self.assertNotIn("podman build", out)
        self.assertIn("docker.io/library/eclipse-temurin:25-jdk ./gradlew test", out)

    def test_a_project_value_of_the_gradle_tool_image_stays(self):
        """id: R-192"""
        self.containerfile()
        out = self.dry(
            "gprobe", jvm=True, before="GRADLE_TOOL_IMAGE = localhost/mine:1\n"
        )
        self.assertIn("localhost/mine:1 ./gradlew test", out)

    def test_jvm_host_mode_runs_no_image_step(self):
        """id: R-192"""
        self.containerfile()
        out = self.dry("gprobe", jvm=True, tools="host")
        self.assertNotIn("podman", out)
        self.assertIn("./gradlew test", out)


class PodmanSocketArguments(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def make(self, text, *args, tools=None):
        (self.root / "Makefile").write_text(
            f"include {PROJECT}\n{text}", encoding="utf-8"
        )
        env = {k: v for k, v in os.environ.items() if k not in ("TOOLS", "MAKEFLAGS")}
        if tools:
            env["TOOLS"] = tools
        return subprocess.run(
            ["make", "--no-print-directory", "-n", *args],
            cwd=self.root,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_any_runner_adds_the_socket_through_its_run_arguments(self):
        """id: R-200"""
        for variable in (
            "NODE_RUN_ARGS",
            "PYTHON_RUN_ARGS",
            "GO_RUN_ARGS",
            "TOOL_RUN_ARGS",
        ):
            with self.subTest(variable=variable):
                result = self.make(
                    f"{variable} = $(PODMAN_SOCKET_ARGS)\nshow:\n\t@echo '$({variable})'\n",
                    "show",
                    "PODMAN_SOCKET=/s/p.sock",
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                for part in (
                    '-v "/s/p.sock":/run/podman/podman.sock',
                    "-e CONTAINER_HOST=unix:///run/podman/podman.sock",
                    "-e DOCKER_HOST=unix:///run/podman/podman.sock",
                ):
                    self.assertIn(part, result.stdout)

    def test_the_socket_arguments_are_empty_in_host_mode(self):
        """id: R-200"""
        result = self.make(
            "show:\n\t@echo '[$(PODMAN_SOCKET_ARGS)]'\n", "show", tools="host"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("[]", result.stdout)

    def test_the_podman_socket_target_comes_from_the_shared_tools_file(self):
        """id: R-200"""
        result = self.make("", "podman-socket")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("podman-socket", result.stdout)


if __name__ == "__main__":
    unittest.main()
