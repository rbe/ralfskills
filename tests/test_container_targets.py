#!/usr/bin/env python3
"""The HTTP smoke check, run, and stop of container.mk, read from make -n."""

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

INCLUDE = "include .claude/skills/r-github-pipeline/sdlc.mk\n"


class ContainerCase(unittest.TestCase):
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


class ContainerTargets(ContainerCase):
    def test_a_smoke_path_starts_the_image_and_reads_the_api_and_the_page(self):
        """id: R-178"""
        before = (
            "SMOKE_PATH = /api/health\nSMOKE_NEEDLE = ok\n"
            'SMOKE_PAGE_NEEDLE = id="root"\nPORT = 4173\n'
            "SMOKE_RUN_ARGS = -e APP_HTTPS=1\n"
        )
        result = self.make(before, "", "-n", "image-ci")
        self.assertEqual(result.returncode, 0, result.stderr)
        out = result.stdout
        self.assertIn(
            'podman run -d --quiet --name "$name" -e PORT=4173 -e APP_HTTPS=1 "localhost/app:local"',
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
        self.assertIn('"https://127.0.0.1:8443/health"', result.stdout)
        self.assertIn("grep -qF 'up'", result.stdout)
        self.assertIn(" c:1 ", result.stdout)
        self.assertIn("[ -n '' ]", result.stdout)

    def test_without_a_smoke_path_the_image_runs_with_the_smoke_arguments(self):
        """id: R-178"""
        result = self.make("SMOKE_ARGS = --help\n", "", "-n", "image-ci")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(
            'podman run --rm --quiet "localhost/app:local" --help', result.stdout
        )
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
            'podman run -d --quiet --pod "app-pod" --name "app" -e PORT=4173 -e A=1 "localhost/app:local"',
            out,
        )
        self.assertIn("app at https://127.0.0.1:8173", out)
        self.assertNotIn("podman image exists", out)

    def test_pod_names_a_pod_and_without_members_starts_none(self):
        """id: R-179"""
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
            'podman run -d --quiet --pod "app-pod" --name "app-pod-$name" -v "d/$name:/data:Z" "$image" >/dev/null || exit 1',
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
            "RUN_IMAGE = 1\nIMAGE_PREPARE = true\nHOST_PORT = 8444\n"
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
        self.assertIn(
            "run -d --quiet --pod app-pod --name app-pod-b -e M=b have:1", calls
        )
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

    def test_run_without_a_host_port_names_the_port_table(self):
        """id: R-115"""
        result = self.make("RUN_IMAGE = 1\n", "", "run")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("set HOST_PORT", result.stderr)
        self.assertIn("references/ports.md", result.stderr)
        self.assertNotIn("podman", result.stdout)

    def test_the_port_inside_defaults_to_8443(self):
        """id: R-115"""
        result = self.make("RUN_IMAGE = 1\nHOST_PORT = 8444\n", "", "-n", "run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('-p "127.0.0.1:8444:8443"', result.stdout)
        self.assertIn("-e PORT=8443", result.stdout)

    def test_the_port_rules_list_no_project_and_the_template_sets_no_host_port(self):
        """id: R-115"""
        pipeline = ROOT / "skills" / "r-github-pipeline"
        rules = (pipeline / "references" / "ports.md").read_text(encoding="utf-8")
        self.assertIn("lists no project and no port of a project", rules)
        self.assertIsNone(re.search(r"(?m)^\|.*\| \d+ \|", rules), rules)
        for port in ("8443", "8444", "8080"):
            self.assertIn(port, rules)
        template = (pipeline / "templates" / "Makefile.image").read_text(
            encoding="utf-8"
        )
        self.assertRegex(template, r"(?m)^HOST_PORT \?=$")
        report = (ROOT / "skills" / "r-adoption-report" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("two projects with one host port", report)

    def test_multiarch_host_installs_qemu_user_binfmt_with_a_fallback(self):
        """id: R-126"""
        result = self.make("", "", "-n", "multiarch-host")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("apt-get install -y qemu-user-binfmt \\", result.stdout)
        self.assertIn(
            "|| sudo DEBIAN_FRONTEND=noninteractive apt-get install -y qemu-user-static binfmt-support",
            result.stdout,
        )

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


class LocalTags(ContainerCase):
    """The local tag of image: local only, never a version or the ghcr name."""

    def test_image_tags_only_the_local_name(self):
        """id: R-198"""
        result = self.make("", "", "-n", "image")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('-t "localhost/app:local" "."', result.stdout)
        self.assertEqual(result.stdout.count('-t "'), 1, result.stdout)
        self.assertNotIn('-t "ghcr.io', result.stdout)
        self.assertNotIn(":ci", result.stdout)

    def test_a_git_tag_adds_no_version_tag_to_the_local_image(self):
        """id: R-198"""
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org"]
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        (self.root / "f").write_text("x", encoding="utf-8")
        subprocess.run(["git", "add", "f"], cwd=self.root, check=True)
        subprocess.run([*git, "commit", "-q", "-m", "m"], cwd=self.root, check=True)
        subprocess.run([*git, "tag", "v4.5.6"], cwd=self.root, check=True)
        result = self.make("", "", "-n", "image")
        self.assertNotIn("4.5.6", result.stdout)
        self.assertNotIn(
            "LOCAL_VERSION",
            (ROOT / "skills" / "r-github-pipeline" / "container.mk").read_text(
                encoding="utf-8"
            ),
        )

    def test_a_project_can_set_the_local_image(self):
        """id: R-198"""
        result = self.make("LOCAL_IMAGE = localhost/mine:dev\n", "", "-n", "image-ci")
        self.assertIn('podman run --rm --quiet "localhost/mine:dev"', result.stdout)
        self.assertIn(
            'podman save -q -o "build/image/app-image.tar" "localhost/mine:dev"',
            result.stdout,
        )

    def test_run_in_the_foreground_runs_the_local_image(self):
        """id: R-198"""
        result = self.make(
            "RUN_IMAGE = 1\nRUN_INTERACTIVE = 1\nHOST_PORT = 8444\n", "", "-n", "run"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(
            '-p "127.0.0.1:8444:8443" -e PORT=8443  "localhost/app:local"',
            result.stdout,
        )
        self.assertNotIn('PORT=8443  "ghcr.io/o/app"', result.stdout)

    def test_an_upper_case_project_name_gives_lower_case_image_tags(self):
        """id: R-198"""
        (self.root / "Makefile").write_text(
            INCLUDE + "show:\n\t@echo $(IMAGE)\n", encoding="utf-8"
        )
        env = {k: v for k, v in os.environ.items() if k not in ("MAKEFLAGS",)}
        env["TOOLS"] = "host"
        run = [
            "make",
            "--no-print-directory",
            "NAME=ExampleApp",
            "OWNER=Rbe",
        ]
        image = subprocess.run(
            [*run, "-n", "image"],
            cwd=self.root,
            env=env,
            capture_output=True,
            text=True,
        )
        self.assertEqual(image.returncode, 0, image.stderr)
        self.assertIn(
            '-t "localhost/exampleapp:local" "."',
            image.stdout,
        )
        shown = subprocess.run(
            [*run, "show"], cwd=self.root, env=env, capture_output=True, text=True
        )
        self.assertEqual(shown.stdout.strip(), "ghcr.io/rbe/exampleapp")

    def test_publish_tags_the_local_image_with_the_registry_name(self):
        """id: R-198"""
        container = (ROOT / "skills" / "r-github-pipeline" / "container.mk").read_text(
            encoding="utf-8"
        )
        self.assertIn('podman tag "$(LOCAL_IMAGE)" "$(IMAGE):$$tag"', container)
        self.assertNotIn("CI_IMAGE", container)


class InstallLauncher(ContainerCase):
    """make install writes an image launcher when INSTALL_LAUNCHER is 1."""

    def install(self, before, *args):
        prefix = self.root / "prefix"
        result = self.make(before, "", "install", f"PREFIX={prefix}", *args)
        return result, prefix / "bin" / "app"

    def test_install_finds_its_template_after_a_later_include(self):
        """id: R-201"""
        after = "include .claude/skills/r-node/node.mk\n"
        result, launcher = self.install_after("INSTALL_LAUNCHER = 1\n", after)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(launcher.read_text(encoding="utf-8").startswith("#!/bin/sh\n"))

    def test_install_fails_and_writes_nothing_when_the_template_is_missing(self):
        """id: R-201"""
        before = "INSTALL_LAUNCHER = 1\nLAUNCHER_TEMPLATE = missing.sh\n"
        result, launcher = self.install(before)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing.sh is missing", result.stderr)
        self.assertFalse(launcher.exists())

    def install_after(self, before, after):
        prefix = self.root / "prefix"
        result = self.make(before, after, "install", f"PREFIX={prefix}")
        return result, prefix / "bin" / "app"

    def test_install_writes_an_executable_launcher_with_the_values_filled_in(self):
        """id: R-201"""
        before = (
            "INSTALL_LAUNCHER = 1\nPORT = 4173\nHOST_PORT = 8173\n"
            'LAUNCH_ARGS = -v "$${XDG_DATA_HOME:-$$HOME/.local/share}/app:/data:Z" -e A=1\n'
        )
        result, launcher = self.install(before)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(launcher.is_file())
        self.assertTrue(os.access(launcher, os.X_OK))
        self.assertEqual(launcher.stat().st_mode & 0o777, 0o755)
        text = launcher.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("#!/bin/sh\n"))
        for placeholder in (
            "@NAME@",
            "@LOCAL_IMAGE@",
            "@IMAGE@",
            "@IMAGE_VAR@",
            "@PORT@",
            "@HOST_PORT@",
            "@LAUNCH_ARGS@",
        ):
            self.assertNotIn(placeholder, text)
        for part in (
            'podman image exists "localhost/app:local"',
            'image="ghcr.io/o/app:latest"',
            '"${APP_IMAGE:-}"',
            '-p "127.0.0.1:8173:4173" -e "PORT=4173"',
            '-v "${XDG_DATA_HOME:-$HOME/.local/share}/app:/data:Z" -e A=1',
        ):
            self.assertIn(part, text)
        syntax = subprocess.run(
            ["sh", "-n", str(launcher)], capture_output=True, text=True
        )
        self.assertEqual(syntax.returncode, 0, syntax.stderr)

    def test_the_image_variable_name_is_the_upper_case_name_with_underscores(self):
        """id: R-201"""
        prefix = self.root / "prefix"
        (self.root / "Makefile").write_text(
            "INSTALL_LAUNCHER = 1\n" + INCLUDE, encoding="utf-8"
        )
        env = {k: v for k, v in os.environ.items() if k not in ("MAKEFLAGS", "PORT")}
        env["TOOLS"] = "host"
        result = subprocess.run(
            [
                "make",
                "--no-print-directory",
                "install",
                "NAME=my-tool",
                "OWNER=o",
                f"PREFIX={prefix}",
            ],
            cwd=self.root,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        text = (prefix / "bin" / "my-tool").read_text(encoding="utf-8")
        self.assertIn('"${MY_TOOL_IMAGE:-}"', text)

    def test_an_empty_host_port_gives_a_launcher_without_a_published_port(self):
        """id: R-201"""
        result, launcher = self.install("INSTALL_LAUNCHER = 1\nHOST_PORT =\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        text = launcher.read_text(encoding="utf-8")
        self.assertIn('if [ -n "" ]; then', text)
        shim = self.root / "shim"
        shim.mkdir()
        log = self.root / "podman.log"
        (shim / "podman").write_text(
            '#!/bin/sh\necho "$*" >> "$PODMAN_LOG"\n'
            'if [ "$1 $2" = "image exists" ]; then exit 1; fi\n',
            encoding="utf-8",
        )
        (shim / "podman").chmod(0o755)
        env = {"PATH": f"{shim}:{os.environ['PATH']}", "PODMAN_LOG": str(log)}
        run = subprocess.run(
            ["sh", str(launcher), "--help"], env=env, capture_output=True, text=True
        )
        self.assertEqual(run.returncode, 0, run.stderr)
        call = log.read_text(encoding="utf-8").splitlines()[-1]
        self.assertTrue(call.startswith("run --rm"), call)
        self.assertNotIn(" -p ", call)
        self.assertTrue(call.endswith("ghcr.io/o/app:latest --help"), call)

    def test_the_launcher_prefers_the_local_image_and_the_environment_variable(self):
        """id: R-201"""
        result, launcher = self.install("INSTALL_LAUNCHER = 1\nHOST_PORT = 8173\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        shim = self.root / "shim"
        shim.mkdir()
        log = self.root / "podman.log"
        (shim / "podman").write_text(
            '#!/bin/sh\necho "$*" >> "$PODMAN_LOG"\n'
            'if [ "$1 $2" = "image exists" ]; then exit 0; fi\n',
            encoding="utf-8",
        )
        (shim / "podman").chmod(0o755)
        env = {"PATH": f"{shim}:{os.environ['PATH']}", "PODMAN_LOG": str(log)}
        subprocess.run(["sh", str(launcher)], env=env, check=True)
        subprocess.run(
            ["sh", str(launcher)], env={**env, "APP_IMAGE": "x/y:1"}, check=True
        )
        runs = [
            line
            for line in log.read_text(encoding="utf-8").splitlines()
            if line.startswith("run")
        ]
        self.assertIn(
            "--name app-launcher -p 127.0.0.1:8173:8443 -e PORT=8443 localhost/app:local",
            runs[0],
        )
        self.assertTrue(runs[1].endswith(" x/y:1"), runs[1])

    def test_the_launcher_exports_the_token_of_the_keyring_by_name(self):
        """id: R-201"""
        before = (
            "INSTALL_LAUNCHER = 1\nHOST_PORT =\n"
            "LAUNCH_PREPARE = $(GH_TOKEN_LAUNCH)\nLAUNCH_ARGS = -e GH_TOKEN\n"
        )
        result, launcher = self.install(before)
        self.assertEqual(result.returncode, 0, result.stderr)
        text = launcher.read_text(encoding="utf-8")
        self.assertNotIn("@LAUNCH_PREPARE@", text)
        self.assertNotIn("secret-value", text)
        shim = self.root / "shim"
        shim.mkdir()
        log = self.root / "podman.log"
        (shim / "podman").write_text(
            '#!/bin/sh\necho "$* token=$GH_TOKEN" >> "$PODMAN_LOG"\n'
            'if [ "$1 $2" = "image exists" ]; then exit 0; fi\n',
            encoding="utf-8",
        )
        (shim / "security").write_text(
            "#!/bin/sh\nprintf 'go-keyring-base64:%s' "
            '"$(printf secret-value | base64)"\n',
            encoding="utf-8",
        )
        for tool in ("podman", "security"):
            (shim / tool).chmod(0o755)
        env = {"PATH": f"{shim}:{os.environ['PATH']}", "PODMAN_LOG": str(log)}
        subprocess.run(["sh", str(launcher)], env=env, check=True)
        subprocess.run(
            ["sh", str(launcher)], env={**env, "GH_TOKEN": "mine"}, check=True
        )
        runs = [
            line
            for line in log.read_text(encoding="utf-8").splitlines()
            if line.startswith("run")
        ]
        self.assertIn("-e GH_TOKEN localhost/app:local token=secret-value", runs[0])
        self.assertTrue(runs[1].endswith("token=mine"), runs[1])

    def test_the_launcher_names_a_missing_podman(self):
        """id: R-201"""
        result, launcher = self.install("INSTALL_LAUNCHER = 1\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        empty = self.root / "empty"
        empty.mkdir()
        run = subprocess.run(
            ["/bin/sh", str(launcher)],
            env={"PATH": str(empty)},
            capture_output=True,
            text=True,
        )
        self.assertEqual(run.returncode, 127)
        self.assertIn("podman is not installed", run.stderr)

    def test_destdir_is_honoured_and_uninstall_removes_the_launcher(self):
        """id: R-201"""
        dest = self.root / "stage"
        result = self.make(
            "INSTALL_LAUNCHER = 1\n",
            "",
            "install",
            "PREFIX=/usr/local",
            f"DESTDIR={dest}",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        launcher = dest / "usr" / "local" / "bin" / "app"
        self.assertTrue(launcher.is_file())
        gone = self.make(
            "INSTALL_LAUNCHER = 1\n",
            "",
            "uninstall",
            "PREFIX=/usr/local",
            f"DESTDIR={dest}",
        )
        self.assertEqual(gone.returncode, 0, gone.stderr)
        self.assertFalse(launcher.exists())

    def test_without_install_launcher_container_mk_defines_no_install_target(self):
        """id: R-201"""
        for target in ("install", "uninstall"):
            result = self.make("", "", "-n", target)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("No rule to make target", result.stderr)

    def test_the_launcher_file_and_container_use_the_lower_case_name(self):
        """id: R-201"""
        prefix = self.root / "prefix"
        (self.root / "Makefile").write_text(
            "INSTALL_LAUNCHER = 1\nHOST_PORT = 8500\n" + INCLUDE, encoding="utf-8"
        )
        env = {k: v for k, v in os.environ.items() if k not in ("MAKEFLAGS", "PORT")}
        env["TOOLS"] = "host"
        result = subprocess.run(
            [
                "make",
                "--no-print-directory",
                "install",
                "NAME=ExampleApp",
                "OWNER=o",
                f"PREFIX={prefix}",
            ],
            cwd=self.root,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((prefix / "bin" / "ExampleApp").exists())
        text = (prefix / "bin" / "exampleapp").read_text(encoding="utf-8")
        self.assertIn('--name "exampleapp-launcher"', text)
        self.assertIn('"${EXAMPLEAPP_IMAGE:-}"', text)

    def test_a_command_line_launcher_runs_without_a_container_name(self):
        """id: R-201"""
        result, launcher = self.install("INSTALL_LAUNCHER = 1\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        last = launcher.read_text(encoding="utf-8").strip().splitlines()[-1]
        self.assertEqual(last, 'exec podman run --rm $tty  "$image" "$@"')

    def test_the_launcher_stops_with_a_message_when_no_image_exists(self):
        """id: R-201"""
        result, launcher = self.install("INSTALL_LAUNCHER = 1\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        shim = self.root / "shim"
        shim.mkdir()
        log = self.root / "podman.log"
        (shim / "podman").write_text(
            '#!/bin/sh\necho "$*" >> "$PODMAN_LOG"\n'
            'case "$1" in image|pull) exit 1 ;; esac\n',
            encoding="utf-8",
        )
        (shim / "podman").chmod(0o755)
        env = {"PATH": f"{shim}:{os.environ['PATH']}", "PODMAN_LOG": str(log)}
        run = subprocess.run(
            ["sh", str(launcher)], env=env, capture_output=True, text=True
        )
        self.assertEqual(run.returncode, 1)
        self.assertIn(
            "app: no image. Run make image in the checkout of app", run.stderr
        )
        calls = log.read_text(encoding="utf-8")
        self.assertIn("pull -q ghcr.io/o/app:latest", calls)
        self.assertNotIn("run ", calls)

    def test_image_ci_runs_the_launcher_check_under_bash_3_2(self):
        """id: R-203"""
        result = self.make("INSTALL_LAUNCHER = 1\n", "", "-n", "image-ci")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("launcher-check", result.stdout)
        check = self.make("INSTALL_LAUNCHER = 1\n", "", "-n", "launcher-check")
        self.assertEqual(check.returncode, 0, check.stderr)
        self.assertIn("docker.io/library/bash:3.2", check.stdout)
        self.assertIn('bash --posix "/check/bin/app" --version', check.stdout)
        without = self.make("", "", "-n", "image-ci")
        self.assertNotIn("launcher-check", without.stdout)

    def test_the_launcher_check_refuses_a_relabelled_mount_of_the_caller_directory(
        self,
    ):
        """id: R-201"""
        before = 'INSTALL_LAUNCHER = 1\nLAUNCH_ARGS = -v "$$PWD:/work:Z" -w /work\n'
        result = self.make(before, "", "launcher-check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("LAUNCH_ARGS mounts $PWD with :Z or :z", result.stderr)
        self.assertIn("--security-opt label=disable", result.stderr)

    def test_a_project_with_its_own_install_does_not_clash(self):
        """id: R-201"""
        after = "install:\n\t@echo own-install\nuninstall:\n\t@echo own-uninstall\n"
        result = self.make("", after, "install", "uninstall")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.split(), ["own-install", "own-uninstall"])
        self.assertNotIn("overriding", result.stderr)


class PodTest(ContainerCase):
    """make integration tests against the pod when POD_TEST_CMD is set."""

    POD_TEST = (
        "POD_TEST_CMD = npm run test:pod\nPOD_TEST_IMAGE = node:24\n"
        "INTEGRATION_CMD = true\n"
    )

    def test_pod_test_starts_the_image_in_a_test_pod_and_runs_the_tests_in_it(self):
        """id: R-191"""
        result = self.make(self.POD_TEST, "", "-n", "pod-test")
        self.assertEqual(result.returncode, 0, result.stderr)
        out = result.stdout
        self.assertIn('podman pod create --name "app-test-pod"', out)
        self.assertNotIn(" -p ", out)
        self.assertIn(
            'podman run -d --quiet --pod "app-test-pod" --name "app-test-pod-app" -e PORT=8443',
            out,
        )
        self.assertIn(
            'podman run --rm --quiet --pod "app-test-pod" -v "'
            + str(self.root)
            + '":/work:Z -w /work'
            " -e APP_URL=https://127.0.0.1:8443",
            out,
        )
        self.assertIn('"node:24" npm run test:pod', out)

    def test_pod_test_removes_the_pod_on_every_exit(self):
        """id: R-191"""
        result = self.make(self.POD_TEST, "", "-n", "pod-test")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(
            """trap 'podman pod rm -f "app-test-pod" >/dev/null 2>&1 || true' EXIT""",
            result.stdout,
        )

    def test_pod_test_starts_the_members_and_waits_for_the_smoke_path(self):
        """id: R-191"""
        before = self.POD_TEST + (
            "POD_MEMBERS_CMD = printf 'db pg:1\\n'\nSMOKE_PATH = /api/health\nSMOKE_NEEDLE = ok\n"
        )
        result = self.make(before, "", "-n", "pod-test")
        self.assertEqual(result.returncode, 0, result.stderr)
        out = result.stdout
        self.assertIn('--pod "app-test-pod" --name "app-test-pod-$name"', out)
        self.assertIn(
            '--pod "app-test-pod" docker.io/curlimages/curl:8.17.0 -fsSk "https://127.0.0.1:8443/api/health"',
            out,
        )
        self.assertLess(out.rindex("api/health"), out.index("APP_URL"))

    def test_integration_runs_the_pod_test_after_the_integration_command(self):
        """id: R-191"""
        result = self.make(self.POD_TEST, "", "-n", "_contract-integration")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("pod-test", result.stdout.splitlines()[-1])

    def test_a_pod_test_alone_is_an_integration_entry(self):
        """id: R-191"""
        before = "POD_TEST_CMD = npm run test:pod\n"
        result = self.make(before, "", "-n", "_contract-integration")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("pod-test", result.stdout)

    def test_host_mode_skips_integration_when_a_pod_test_is_set(self):
        """id: R-191"""
        result = self.make(self.POD_TEST, "", "-p", "-n", "_contract-integration")
        self.assertIn("CONTAINER_GATES = integration", result.stdout)

    def test_without_a_pod_test_integration_runs_only_its_command(self):
        """id: R-191"""
        result = self.make(
            "INTEGRATION_CMD = echo it\n", "", "-n", "_contract-integration"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("pod-test", result.stdout)
        result = self.make(
            "INTEGRATION_CMD = true\n", "", "-p", "-n", "_contract-integration"
        )
        self.assertNotIn("CONTAINER_GATES = integration", result.stdout)

    def test_pod_test_without_a_command_names_the_variable(self):
        """id: R-191"""
        result = self.make("", "", "-n", "pod-test")
        self.assertIn("pod-test: set POD_TEST_CMD before the include.", result.stdout)


class AllTarget(ContainerCase):
    """make all runs clean, setup, build, image, and install in order."""

    def test_all_runs_the_image_and_install_only_when_the_project_has_them(self):
        """id: R-208"""
        cases = [
            ("", "for step in clean setup build; do"),
            ("PUBLISH_IMAGE = 1\n", "for step in clean setup build image; do"),
            (
                "PUBLISH_IMAGE = 1\nINSTALL_LAUNCHER = 1\n",
                "for step in clean setup build image install; do",
            ),
        ]
        for before, loop in cases:
            result = self.make(before, "", "-n", "all")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(loop, result.stdout)

    def test_all_runs_each_step_in_order_and_stops_at_the_first_failure(self):
        """id: R-208"""
        after = (
            "ALL_STEPS = one two three\n"
            "one:\n\t@echo did-one\n"
            "two:\n\t@echo did-two; exit 3\n"
            "three:\n\t@echo did-three\n"
        )
        result = self.make("", after, "all")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("did-one", result.stdout)
        self.assertIn("did-two", result.stdout)
        self.assertNotIn("did-three", result.stdout)
        self.assertLess(result.stdout.index("did-one"), result.stdout.index("did-two"))

    def test_all_is_in_the_delivery_group_of_help_and_not_the_default_goal(self):
        """id: R-208"""
        result = self.make("", "")
        self.assertEqual(result.returncode, 0, result.stderr)
        delivery = result.stdout.split("Delivery", 1)[1].split("\n\n", 1)[0]
        self.assertIn("\n  all  ", delivery)


class ImageFromDist(ContainerCase):
    def prepare(self, before, *args):
        """Runs the image build with a stand-in podman, so IMAGE_PREPARE runs."""
        shim = self.root / "shim"
        shim.mkdir(exist_ok=True)
        (shim / "podman").write_text("#!/bin/sh\n", encoding="utf-8")
        (shim / "podman").chmod(0o755)
        path = os.environ["PATH"]
        os.environ["PATH"] = f"{shim}:{path}"
        self.addCleanup(os.environ.__setitem__, "PATH", path)
        return self.make(before, "", "_container-image", *args)

    def built(self):
        context = self.root / "build" / "image-context"
        return sorted(
            str(f.relative_to(context)) for f in context.rglob("*") if f.is_file()
        )

    def dist(self):
        (self.root / "build" / "dist").mkdir(parents=True)
        (self.root / "build" / "dist" / "app").write_text("a", encoding="utf-8")
        (self.root / "Containerfile").write_text("FROM root\n", encoding="utf-8")

    def test_the_context_holds_the_containerfile_the_ignore_file_and_dist(self):
        """id: R-2026-12-22-s6z"""
        self.dist()
        (self.root / ".containerignore").write_text("x\n", encoding="utf-8")
        old = self.root / "build" / "image-context" / "stale"
        old.parent.mkdir(parents=True)
        old.write_text("x", encoding="utf-8")
        result = self.prepare("IMAGE_FROM_DIST = 1\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.built(), [".containerignore", "Containerfile", "dist/app"]
        )

    def test_another_containerfile_and_extra_commands_fill_the_context(self):
        """id: R-2026-12-22-s6z"""
        self.dist()
        (self.root / "image").mkdir()
        (self.root / "image" / "File").write_text("FROM other\n", encoding="utf-8")
        result = self.prepare(
            "IMAGE_FROM_DIST = 1\nIMAGE_CONTAINERFILE = image/File\n"
            "IMAGE_PREPARE_EXTRA = cp image/File build/image-context/extra\n"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.built(), ["Containerfile", "dist/app", "extra"])
        copy = self.root / "build" / "image-context" / "Containerfile"
        self.assertEqual(copy.read_text(encoding="utf-8"), "FROM other\n")

    def test_a_missing_dist_stops_the_image_with_a_message(self):
        """id: R-2026-12-22-s6z"""
        result = self.prepare("IMAGE_FROM_DIST = 1\n")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("build/dist is missing. Run make build first.", result.stderr)

    def test_the_build_and_the_publish_use_the_context(self):
        """id: R-2026-12-22-s6z"""
        result = self.make("IMAGE_FROM_DIST = 1\nPLATFORMS =\n", "", "-n", "image")
        self.assertIn('-f "build/image-context/Containerfile"', result.stdout)
        self.assertIn('"build/image-context"', result.stdout)
        publish = self.make(
            "IMAGE_FROM_DIST = 1\nPLATFORMS =\n", "", "-n", "_publish-container"
        )
        self.assertRegex(publish.stdout, r"make --no-print-directory image\b")

    def test_a_variable_of_the_project_wins(self):
        """id: R-2026-12-22-s6z"""
        for before, after in (
            ("IMAGE_PREPARE = echo own\n", ""),
            ("", "IMAGE_PREPARE = echo own\n"),
        ):
            with self.subTest(before=before):
                (self.root / "Makefile").unlink(missing_ok=True)
                result = self.make(
                    "IMAGE_FROM_DIST = 1\nCONTAINERFILE = My\n" + before,
                    after,
                    "-n",
                    "image",
                )
                self.assertIn("echo own", result.stdout)
                self.assertNotIn("image-context/dist", result.stdout)
                self.assertIn('-f "My"', result.stdout)

    def test_without_the_switch_the_defaults_stay(self):
        """id: R-2026-12-22-s6z"""
        result = self.make("", "", "-n", "image")
        self.assertIn('-f "Containerfile"', result.stdout)
        self.assertIn('-t "localhost/app:local" "."', result.stdout)
        self.assertNotIn("image-context", result.stdout)


if __name__ == "__main__":
    unittest.main()
