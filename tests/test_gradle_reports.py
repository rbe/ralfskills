#!/usr/bin/env python3
"""The report init script of r-jvm: how jvm.mk passes it, and the coverage command."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JVM = ROOT / "skills" / "r-jvm" / "jvm.mk"
SCRIPT = ROOT / "skills" / "r-jvm" / "reports.gradle"
TEMPLATE = ROOT / "skills" / "r-jvm" / "templates" / "Makefile.gradle"


def make_info(makefile_text, variable, tools=None, *settings):
    """Return $(variable) after the Makefile text, with its tools in a copy of skills."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        shutil.copytree(ROOT / "skills", root / ".claude" / "skills")
        (root / "Makefile").write_text(
            f"{makefile_text}\n$(info $({variable}))\nprobe:\n\t@:\n", encoding="utf-8"
        )
        env = {k: v for k, v in os.environ.items() if k not in ("TOOLS", "MAKEFLAGS")}
        if tools:
            env["TOOLS"] = tools
        return subprocess.run(
            ["make", "--no-print-directory", "probe", "NAME=app", *settings],
            cwd=root,
            env=env,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.rstrip("\n")


class GradleReports(unittest.TestCase):
    def test_gradle_run_mounts_the_report_script_into_the_init_folder(self):
        """id: R-194"""
        out = make_info(f"include {JVM}\n", "GRADLE_RUN")
        self.assertIn(
            f'-v "{JVM.parent}/reports.gradle":/gradle/init.d/r-reports.gradle:ro', out
        )
        self.assertIn("-e GRADLE_USER_HOME=/gradle", out)

    def test_host_mode_passes_the_report_script_as_an_init_script(self):
        """id: R-194"""
        out = make_info(f"include {JVM}\n", "GRADLE_RUN", tools="host")
        self.assertIn(f'--init-script "{JVM.parent}/reports.gradle"', out)
        self.assertNotIn("podman", out)

    def test_the_script_registers_both_report_tasks_for_every_project(self):
        """id: R-194"""
        text = SCRIPT.read_text(encoding="utf-8")
        for needle in (
            "'jacocoRepoReport'",
            "'testRepoReport'",
            "reports/jacoco/repo/jacocoRepoReport.xml",
            "reports/tests/repo",
            "root.allprojects",
            "findByName('jacocoRepoReport') == null",
            "findByName('testRepoReport') == null",
            "jacocoAnt",
        ):
            self.assertIn(needle, text)

    def test_the_test_report_reads_only_the_task_test_of_each_project(self):
        """id: R-194"""
        text = SCRIPT.read_text(encoding="utf-8")
        self.assertIn("tasks.named('test')", text)
        # configureEach inside a register action fails at configuration, and
        # withType(Test) would add container tests to the coverage run.
        self.assertNotIn("configureEach", text)
        self.assertNotIn("withType(org.gradle.api.tasks.testing.Test)", text)

    def test_the_coverage_command_reads_every_module_through_the_repo_report(self):
        """id: R-194"""
        command = make_info(
            TEMPLATE.read_text(encoding="utf-8"), "COVERAGE_CMD", tools="host"
        )
        self.assertIn("test jacocoRepoReport testRepoReport", command)
        self.assertIn("'*/build/jacoco/test.exec'", command)
        self.assertIn("-path ./apm_modules", command)
        self.assertIn("jacoco_cover_map.py $files", command)
        self.assertIn(
            'jacoco_repo_paths.py "$report" "$repo"', command.replace("$$", "$")
        )
        self.assertIn('jacoco_summary.py "$repo"', command.replace("$$", "$"))
        self.assertNotIn("jacocoTestReport", command)

    def test_only_the_test_changed_property_lets_an_unmatched_module_pass(self):
        """id: R-2026-12-22-xtn"""
        text = SCRIPT.read_text(encoding="utf-8")
        head = (
            "if (gradle.startParameter.projectProperties.containsKey('testChanged')) {"
        )
        self.assertEqual(text.count("failOnNoMatchingTests = false"), 1)
        block = text.split(head)[1].split("\n}\n")[0]
        self.assertIn("it.filter.failOnNoMatchingTests = false", block)
        self.assertIn("instanceof org.gradle.api.tasks.testing.Test", block)

    def test_the_test_changed_runner_of_the_template_passes_the_property(self):
        """id: R-2026-12-22-xtn"""
        runner = make_info(
            TEMPLATE.read_text(encoding="utf-8"), "TEST_CHANGED_RUNNER", tools="host"
        )
        self.assertTrue(runner.endswith(" -PtestChanged test"), runner)

    def test_jvm_mk_gives_both_gradle_commands_on_the_tool_image(self):
        """id: R-192"""
        jvm = (ROOT / "skills" / "r-jvm" / "jvm.mk").read_text(encoding="utf-8")
        self.assertIn(
            "GRADLE ?= $(GRADLE_RUN) $(GRADLE_TOOL_IMAGE) $(GRADLE_WRAPPER)", jvm
        )
        self.assertIn("$(GRADLE_TOOL_IMAGE) $(GRADLE_WRAPPER)\n", jvm)
        text = TEMPLATE.read_text(encoding="utf-8")
        self.assertNotRegex(text, r"(?m)^GRADLE(_PODMAN)? = ")


if __name__ == "__main__":
    unittest.main()
