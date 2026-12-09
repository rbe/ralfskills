#!/usr/bin/env python3
"""The Gradle tool image of jvm.mk, read from make -n."""

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JVM = ROOT / "skills" / "r-jvm" / "jvm.mk"
CONTAINERFILE = "ARG JDK_IMAGE\nFROM ${JDK_IMAGE}\nRUN true\n"
PROBE = "probe:\n\t$(GRADLE_RUN) $(GRADLE_TOOL_IMAGE) ./gradlew test\n"


class GradleToolImage(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def containerfile(self, relative="gradle/Containerfile", text=CONTAINERFILE):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def make(self, *args, tools=None, before=""):
        (self.root / "Makefile").write_text(
            f"{before}include {JVM}\n{PROBE}", encoding="utf-8"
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

    def probe(self, *args, **kwargs):
        result = self.make("-n", "probe", *args, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_a_project_without_a_containerfile_builds_no_image(self):
        """id: R-192"""
        out = self.probe()
        self.assertNotIn("podman build", out)
        self.assertNotIn("podman image exists", out)
        self.assertIn("docker.io/library/eclipse-temurin:25-jdk ./gradlew test", out)

    def test_a_containerfile_adds_the_build_step_with_a_checksum_tag(self):
        """id: R-192"""
        self.containerfile()
        out = self.probe()
        tag = re.search(r'podman image exists "(localhost/app-gradle:\d+)"', out)
        self.assertIsNotNone(tag, out)
        self.assertIn(f'-t "{tag.group(1)}" -f "gradle/Containerfile" "gradle/"', out)
        self.assertIn(
            "--build-arg JDK_IMAGE=docker.io/library/eclipse-temurin:25-jdk", out
        )
        self.assertLess(out.index("podman build"), out.index("podman run"))
        self.assertIn(f"{tag.group(1)} ./gradlew test", out)

    def test_the_tag_changes_with_the_containerfile_and_with_the_build_arguments(self):
        """id: R-192"""
        self.containerfile()
        first = re.search(r"app-gradle:(\d+)", self.probe()).group(1)
        self.containerfile(text=CONTAINERFILE + "RUN echo changed\n")
        second = re.search(r"app-gradle:(\d+)", self.probe()).group(1)
        third = re.search(
            r"app-gradle:(\d+)", self.probe("JDK_IMAGE=docker.io/library/other:21")
        ).group(1)
        self.assertEqual(len({first, second, third}), 3)

    def test_a_project_can_name_another_containerfile(self):
        """id: R-192"""
        self.containerfile("tools/Gradle.Containerfile")
        out = self.probe("GRADLE_CONTAINERFILE=tools/Gradle.Containerfile")
        self.assertIn('-f "tools/Gradle.Containerfile" "tools/"', out)

    def test_host_mode_runs_no_image_step(self):
        """id: R-192"""
        self.containerfile()
        out = self.probe(tools="host")
        self.assertNotIn("podman", out)
        self.assertIn("./gradlew test", out)

    def test_the_tar_is_loaded_when_it_exists_and_saved_after_a_build(self):
        """id: R-193"""
        self.containerfile()
        out = self.probe("GRADLE_IMAGE_TAR=/cache/tool.tar")
        self.assertIn('[ -f "/cache/tool.tar" ]', out)
        self.assertIn('podman load -i "/cache/tool.tar"', out)
        self.assertIn('podman save -o "/cache/tool.tar" "localhost/app-gradle:', out)
        self.assertLess(out.index("podman load"), out.index("podman build"))
        self.assertLess(out.index("podman build"), out.index("podman save"))

    def test_without_a_tar_the_save_step_is_guarded_by_an_empty_test(self):
        """id: R-193"""
        self.containerfile()
        out = self.probe()
        self.assertIn("podman build", out)
        self.assertIn('then mkdir -p "$(dirname "")" && podman save -o ""', out)
        self.assertIn('if [ -n "" ]', out)

    def test_the_target_gradle_image_runs_the_same_step(self):
        """id: R-192"""
        self.containerfile()
        result = self.make("-n", "gradle-image")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("podman build", result.stdout)
        self.assertNotIn("podman run", result.stdout)

    def test_the_target_gradle_image_does_nothing_without_a_containerfile(self):
        """id: R-192"""
        result = self.make("-n", "gradle-image")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("podman", result.stdout)

    def test_a_project_value_of_the_tool_image_stays(self):
        """id: R-192"""
        self.containerfile()
        out = self.probe(before="GRADLE_TOOL_IMAGE = localhost/mine:1\n")
        self.assertIn("localhost/mine:1 ./gradlew test", out)


if __name__ == "__main__":
    unittest.main()
