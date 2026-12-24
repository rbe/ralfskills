#!/usr/bin/env python3
"""The hook variables for extra arguments of the language runners."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests import support

ROOT = Path(__file__).resolve().parents[1]
NODE = ROOT / "skills" / "r-node" / "node.mk"
PYTHON = ROOT / "skills" / "r-project-setup" / "podman-python.mk"
JVM = ROOT / "skills" / "r-jvm" / "jvm.mk"
GO = ROOT / "skills" / "r-go" / "go.mk"
TOOLS_MK = ROOT / "skills" / "r-project-setup" / "tools.mk"
GH_MK = ROOT / "skills" / "r-github-pipeline" / "gh.mk"


def expand(include, variable, *settings, tools=None, before=""):
    """Return the value of a Make variable after the include, from make -n."""
    with tempfile.TemporaryDirectory() as tmp:
        makefile = Path(tmp) / "Makefile"
        makefile.write_text(
            f"{before}include {include}\n$(info $({variable}))\nshow:\n\t@:\n",
            encoding="utf-8",
        )
        env = support.clean_env("TOOLS")
        if tools:
            env["TOOLS"] = tools
        return subprocess.run(
            ["make", "--no-print-directory", "show", *settings],
            cwd=tmp,
            env=env,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.rstrip("\n")


class NodeRunArguments(unittest.TestCase):
    def test_node_run_arguments_come_before_the_image_and_after_the_workdir(self):
        """id: R-186"""
        node = expand(NODE, "NODE", "NODE_RUN_ARGS=-e A=1 -v /x:/y")
        self.assertRegex(node, r"-w /work -e A=1 -v /x:/y \S*node:\S+$")

    def test_node_carries_the_network_arguments(self):
        """id: R-186"""
        node = expand(NODE, "NODE", "PODMAN_NET_ARGS=-v /ca:/ca.crt:ro")
        self.assertIn("-v /ca:/ca.crt:ro", node)
        self.assertLess(node.index("/ca.crt"), node.index(" -w /work"))

    def test_node_workdir_sets_the_folder_in_the_container(self):
        """id: R-186"""
        self.assertIn(" -w /work ", expand(NODE, "NODE"))
        self.assertIn(" -w /work/ui ", expand(NODE, "NODE", "NODE_WORKDIR=/work/ui"))

    def test_node_runs_as_the_host_user_unless_node_user_is_empty(self):
        """id: R-186"""
        self.assertRegex(expand(NODE, "NODE"), r"--user \d+:\d+ ")
        empty = expand(NODE, "NODE", "NODE_USER=", "PYTHON_USERNS=--userns=keep-id")
        self.assertNotIn("--user", empty)
        self.assertNotIn("--userns", empty)

    def test_a_project_can_set_the_hooks_after_the_include(self):
        """id: R-186"""
        with tempfile.TemporaryDirectory() as tmp:
            makefile = Path(tmp) / "Makefile"
            makefile.write_text(
                f"include {NODE}\nNODE_RUN_ARGS = -e LATE=1\nNODE_USER =\n"
                "$(info $(NODE))\nshow:\n\t@:\n",
                encoding="utf-8",
            )
            env = support.clean_env("TOOLS")
            out = subprocess.run(
                ["make", "--no-print-directory", "show"],
                cwd=tmp,
                env=env,
                capture_output=True,
                text=True,
                check=True,
            ).stdout
        self.assertIn("-e LATE=1", out)
        self.assertNotIn("--user", out)

    def test_host_mode_changes_into_the_subfolder_of_node_workdir(self):
        """id: R-186"""
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "ui").mkdir()
            makefile = Path(tmp) / "Makefile"
            makefile.write_text(
                f"include {NODE}\nwhere:\n\t@$(NODE) pwd\n", encoding="utf-8"
            )
            env = dict(os.environ, TOOLS="host")

            def where(*settings):
                return subprocess.run(
                    ["make", "--no-print-directory", "where", *settings],
                    cwd=tmp,
                    env=env,
                    capture_output=True,
                    text=True,
                    check=True,
                ).stdout.strip()

            root = os.path.realpath(tmp)
            self.assertEqual(os.path.realpath(where()), root)
            self.assertEqual(
                os.path.realpath(where("NODE_WORKDIR=/work/ui")), root + "/ui"
            )
        host = expand(NODE, "NODE", tools="host")
        self.assertNotIn("podman", host)


class GithubApiNetwork(unittest.TestCase):
    """The containers that call api.github.com: the GitHub CLI and APM."""

    def runners(self, *settings):
        tools = f"include {TOOLS_MK}\n"
        return [
            expand(GH_MK, "GH", *settings, before=tools),
            expand(TOOLS_MK, "APM", *settings),
        ]

    def test_github_actions_gives_the_network_of_the_host(self):
        """id: R-2026-12-24-uv5"""
        for runner in self.runners("GITHUB_ACTIONS=true"):
            self.assertEqual(runner.count("--network host"), 1)

    def test_another_machine_keeps_the_network_of_the_container(self):
        """id: R-2026-12-24-uv5"""
        for runner in self.runners("GITHUB_ACTIONS="):
            self.assertNotIn("--network", runner)

    def test_a_network_of_the_project_replaces_the_network_of_the_host(self):
        """id: R-2026-12-24-uv5"""
        own = "PODMAN_NET_ARGS=--network=slirp4netns"
        for runner in self.runners("GITHUB_ACTIONS=true", own):
            self.assertNotIn("--network host", runner)
            self.assertEqual(runner.count("--network"), 1)


class PythonRunArguments(unittest.TestCase):
    def test_python_run_arguments_come_before_the_image(self):
        """id: R-186"""
        python = expand(PYTHON, "PYTHON", "PYTHON_RUN_ARGS=-e A=1 -v /x:/y")
        self.assertRegex(python, r"-w /work -e A=1 -v /x:/y \S+ python3$")

    def test_python_run_arguments_default_to_nothing_and_host_mode_ignores_them(
        self,
    ):
        """id: R-186"""
        self.assertNotIn("A=1", expand(PYTHON, "PYTHON"))
        host = expand(PYTHON, "PYTHON", "PYTHON_RUN_ARGS=-e A=1", tools="host")
        self.assertNotIn("A=1", host)

    def test_python_carries_the_network_arguments(self):
        """id: R-186"""
        python = expand(PYTHON, "PYTHON", "PODMAN_NET_ARGS=-v /ca:/ca.crt:ro")
        self.assertIn("-v /ca:/ca.crt:ro", python)
        self.assertLess(python.index("/ca.crt"), python.index(" -w /work"))

    def test_python_run_is_the_runner_without_the_command(self):
        """id: R-186"""
        run = expand(PYTHON, "PYTHON_RUN", "PYTHON_RUN_ARGS=-e A=1")
        self.assertRegex(run, r"-w /work -e A=1 \S+python\S+$")
        self.assertNotRegex(run, r"python3$")
        self.assertRegex(expand(PYTHON, "PYTHON"), r"-w /work +\S+python\S+ python3$")

    def test_host_mode_python_run_runs_the_program_from_path(self):
        """id: R-186"""
        host = expand(PYTHON, "PYTHON_RUN", tools="host")
        self.assertNotIn("podman", host)
        self.assertTrue(host.startswith("env PYTHONDONTWRITEBYTECODE=1"), host)


class GradleRunArguments(unittest.TestCase):
    def test_gradle_run_arguments_end_the_runner_and_keep_the_cache(self):
        """id: R-186"""
        gradle = expand(JVM, "GRADLE_RUN", "GRADLE_RUN_ARGS=--init -e RUN_NUMBER")
        self.assertTrue(gradle.endswith("-w /work --init -e RUN_NUMBER"), gradle)
        self.assertIn(":/gradle:Z", gradle)

    def test_gradle_run_arguments_default_to_nothing_and_host_mode_ignores_them(
        self,
    ):
        """id: R-186"""
        self.assertNotIn("RUN_NUMBER", expand(JVM, "GRADLE_RUN"))
        host = expand(JVM, "GRADLE_RUN", "GRADLE_RUN_ARGS=-e RUN_NUMBER", tools="host")
        self.assertNotIn("RUN_NUMBER", host)


if __name__ == "__main__":
    unittest.main()


class GoRunArguments(unittest.TestCase):
    def test_go_run_carries_the_network_arguments_before_the_image(self):
        """id: R-186"""
        go = expand(GO, "GO_RUN", "PODMAN_NET_ARGS=-v /ca:/ca.crt:ro")
        self.assertRegex(go, r"-w /work -v /ca:/ca\.crt:ro +\S*golang:\S+$")

    def test_go_run_arguments_come_after_the_network_arguments(self):
        """id: R-186"""
        go = expand(
            GO,
            "GO_RUN",
            "PODMAN_NET_ARGS=--network host",
            "GO_RUN_ARGS=-e CGO_ENABLED=0",
        )
        self.assertRegex(go, r"--network host -e CGO_ENABLED=0 \S*golang:\S+$")

    def test_go_carries_the_go_run_arguments(self):
        """id: R-186"""
        self.assertIn(
            "-e CGO_ENABLED=0", expand(GO, "GO", "GO_RUN_ARGS=-e CGO_ENABLED=0")
        )

    def test_host_mode_ignores_the_go_run_arguments(self):
        """id: R-186"""
        go = expand(GO, "GO_RUN", "GO_RUN_ARGS=-e CGO_ENABLED=0", tools="host")
        self.assertEqual(go, "env GOFLAGS=-buildvcs=false")


class ToolRun(unittest.TestCase):
    def test_tool_run_mounts_the_project_and_ends_before_the_image(self):
        """id: R-186"""
        tool = expand(TOOLS_MK, "TOOL_RUN")
        self.assertRegex(tool, r"^podman run --rm --quiet +-v \S+:/work:Z -w /work$")

    def test_tool_run_arguments_come_before_the_project_mount(self):
        """id: R-186"""
        tool = expand(TOOLS_MK, "TOOL_RUN", "TOOL_RUN_ARGS=--network none")
        self.assertRegex(
            tool, r"^podman run --rm --quiet --network none -v \S+:/work:Z -w /work$"
        )

    def test_host_mode_keeps_the_tool_run(self):
        """id: R-186"""
        tool = expand(TOOLS_MK, "TOOL_RUN", tools="host")
        self.assertRegex(tool, r"^podman run --rm --quiet +-v \S+:/work:Z -w /work$")
