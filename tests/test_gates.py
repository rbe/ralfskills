#!/usr/bin/env python3
"""The gate stamp, the pre-push hook, and the warning-free Make contract."""

import configparser
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests import support

ROOT = Path(__file__).resolve().parents[1]
SETUP = ROOT / "skills" / "r-project-setup"
SCRIPTS = SETUP / "scripts"


def run(args, cwd, check=True):
    """Run one command in a directory with a fixed git identity and home."""
    env = dict(os.environ, HOME=str(cwd))
    env.update(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t")
    env.update(GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    return subprocess.run(
        args, cwd=cwd, env=env, capture_output=True, text=True, check=check
    )


class GateRepository:
    """A temporary git repository with the scripts of r-project-setup."""

    def __init__(self, test):
        self.root = Path(tempfile.mkdtemp())
        test.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        run(["git", "init", "-q"], self.root)
        shutil.copytree(SCRIPTS, self.root / "scripts")
        (self.root / ".gitignore").write_text("build/\n", encoding="utf-8")
        self.edit("work.txt", "one\n")

    def edit(self, name, text):
        (self.root / name).write_text(text, encoding="utf-8")

    def stamp(self):
        return run(["sh", "scripts/gates-stamp.sh", "write"], self.root)

    def commit(self, *paths):
        """Commit the named paths and return the commit id."""
        run(["git", "add", "--", *paths], self.root)
        run(["git", "commit", "-q", "-m", "work"], self.root)
        return run(["git", "rev-parse", "HEAD"], self.root).stdout.strip()

    def push_hook(self, sha=None, remote_ref="refs/heads/topic", env=None):
        """Run the hook as git does: one line for the pushed ref on stdin."""
        sha = sha or run(["git", "rev-parse", "HEAD"], self.root).stdout.strip()
        line = f"refs/heads/topic {sha} {remote_ref} {'0' * 40}\n"
        return subprocess.run(
            ["sh", "scripts/pre-push.sh"],
            cwd=self.root,
            input=line,
            env=dict(os.environ, **(env or {})),
            capture_output=True,
            text=True,
            check=False,
        )

    def commit_all(self):
        return self.commit("work.txt", ".gitignore", "scripts")


class PrePushTest(unittest.TestCase):
    def test_refuses_without_stamp(self):
        """id: R-127"""
        repo = GateRepository(self)
        repo.commit_all()
        result = repo.push_hook()
        self.assertEqual(result.returncode, 1)
        self.assertIn("make gates", result.stderr)

    def test_passes_when_the_pushed_commit_is_the_checked_content(self):
        """id: R-127"""
        repo = GateRepository(self)
        repo.stamp()
        repo.commit_all()
        self.assertEqual(repo.push_hook().returncode, 0)

    def test_refuses_a_commit_of_part_of_the_checked_content(self):
        """id: R-127"""
        repo = GateRepository(self)
        repo.edit("extra.txt", "new\n")
        repo.stamp()
        repo.commit_all()
        result = repo.push_hook()
        self.assertEqual(result.returncode, 1)
        self.assertIn("extra.txt", result.stderr)

    def test_refuses_a_commit_edited_after_the_gates(self):
        """id: R-127"""
        repo = GateRepository(self)
        repo.stamp()
        repo.edit("work.txt", "two\n")
        repo.commit_all()
        result = repo.push_hook()
        self.assertEqual(result.returncode, 1)
        self.assertIn("work.txt", result.stderr)

    def test_an_edit_after_the_commit_does_not_change_the_result(self):
        """id: R-127"""
        repo = GateRepository(self)
        repo.stamp()
        repo.commit_all()
        repo.edit("work.txt", "an edit that is not pushed\n")
        self.assertEqual(repo.push_hook().returncode, 0)

    def test_passes_a_close_commit_that_changes_only_board_files(self):
        """id: R-127"""
        repo = GateRepository(self)
        (repo.root / "docs" / "history").mkdir(parents=True)
        (repo.root / "docs" / "roadmap").mkdir()
        repo.edit("docs/history/H-1.md", "open\n")
        repo.stamp()
        repo.commit_all()
        repo.commit("docs/history/H-1.md")
        repo.edit("docs/history/H-1.md", "closed\n")
        repo.edit("docs/roadmap/W-1.md", "id: W-1\n")
        sha = repo.commit("docs/history/H-1.md", "docs/roadmap/W-1.md")
        self.assertEqual(repo.push_hook(sha).returncode, 0)
        result = repo.push_hook(sha, env={"BOARD_FILES": "docs/proposals/"})
        self.assertEqual(result.returncode, 1)

    def test_a_deleted_ref_and_a_tag_that_is_no_version_pass(self):
        """id: R-127"""
        repo = GateRepository(self)
        repo.commit_all()
        self.assertEqual(repo.push_hook("0" * 40).returncode, 0)
        self.assertEqual(repo.push_hook(remote_ref="refs/tags/note").returncode, 0)

    def test_a_version_tag_runs_check_tag_when_make_has_the_target(self):
        """id: R-120"""
        repo = GateRepository(self)
        repo.commit_all()
        self.assertEqual(repo.push_hook(remote_ref="refs/tags/v1.0.0").returncode, 0)
        repo.edit("Makefile", 'check-tag:\n\t@test "$(TAG)" = v1.0.0\n')
        self.assertEqual(repo.push_hook(remote_ref="refs/tags/v1.0.0").returncode, 0)
        result = repo.push_hook(remote_ref="refs/tags/v2.0.0")
        self.assertEqual(result.returncode, 1)
        self.assertIn("check-tag refused the tag v2.0.0", result.stderr)

    def test_stamp_survives_commit_of_the_same_content(self):
        """id: R-127"""
        repo = GateRepository(self)
        repo.stamp()
        repo.commit_all()
        self.assertEqual(
            run(["sh", "scripts/gates-stamp.sh", "check"], repo.root).returncode, 0
        )

    def test_hash_leaves_the_index_alone(self):
        """id: R-127"""
        repo = GateRepository(self)
        repo.stamp()
        staged = run(["git", "diff", "--cached", "--name-only"], repo.root)
        self.assertEqual(staged.stdout, "")


class GatesTargetTest(unittest.TestCase):
    def test_contract_runs_the_six_gates_in_order_then_stamps(self):
        """id: R-127"""
        text = (SETUP / "contract.mk").read_text(encoding="utf-8")
        recipe = text.split("\ngates: ", 1)[1].split("\n\n", 1)[0]
        lines = [line.strip() for line in recipe.splitlines()[1:]]
        gates = [
            line[len("$(call GATE_RUN,") : -1]
            for line in lines
            if line.startswith("$(call GATE_RUN,")
        ]
        self.assertEqual(
            gates,
            ["editorconfig", "format", "lint", "test", "integration", "coverage"],
        )
        self.assertTrue(lines[-1].endswith("gates-stamp.sh write"))

    def test_host_mode_skips_a_container_gate_and_names_it(self):
        """id: R-127"""
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        shutil.copytree(ROOT / "skills", root / ".claude" / "skills")
        (root / "Makefile").write_text(
            "CONTAINER_GATES = integration\n"
            "INTEGRATION_CMD = @echo integration-ran\n"
            "include .claude/skills/r-project-setup/project.mk\n",
            encoding="utf-8",
        )
        env = support.clean_env("TOOLS")

        def dry_run(*args):
            return support.run_make(root, "-n", "gates", *args, env=env).stdout

        host = dry_run("TOOLS=host")
        self.assertIn('"integration" >> build/gates.skipped', host)
        self.assertIn("skipped with TOOLS=host", host)
        self.assertNotIn("make integration", host)
        self.assertIn("make coverage", host)
        podman = dry_run()
        self.assertNotIn("build/gates.skipped;", podman)
        self.assertIn("make integration", podman)

    def test_setup_installs_the_hook_and_keeps_a_foreign_hook(self):
        """id: R-127"""
        repo = GateRepository(self)
        mk = repo.root / ".claude" / "skills" / "r-project-setup"
        shutil.copytree(SETUP, mk)
        repo.edit("Makefile", "include .claude/skills/r-project-setup/contract.mk\n")
        hook = repo.root / ".git" / "hooks" / "pre-push"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text("#!/bin/sh\necho mine\n", encoding="utf-8")
        run(["make", "git-hooks"], repo.root)
        self.assertEqual(hook.read_text(encoding="utf-8"), "#!/bin/sh\necho mine\n")
        hook.unlink()
        run(
            ["make", "git-hooks", "BOARD_FILES=docs/history/ docs/ROADMAP.md"],
            repo.root,
        )
        text = hook.read_text(encoding="utf-8")
        self.assertIn("r-project-setup pre-push", text)
        self.assertIn('BOARD_FILES="docs/history/ docs/ROADMAP.md"', text)
        sha = repo.commit_all()
        result = subprocess.run(
            ["sh", str(hook)],
            cwd=repo.root,
            input=f"refs/heads/x {sha} refs/heads/x {'0' * 40}\n",
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 1)
        again = run(
            ["make", "git-hooks", "BOARD_FILES=docs/history/ docs/ROADMAP.md"],
            repo.root,
        )
        self.assertNotIn("installed", again.stdout)

    def test_the_gate_targets_install_the_hook(self):
        """id: R-127"""
        text = (SETUP / "contract.mk").read_text(encoding="utf-8")
        for target in ("setup", "gates", "test-changed"):
            self.assertIn(f"\n{target}: git-hooks\n", text)


class HostModeTest(unittest.TestCase):
    def dry_run(self, tools):
        """The commands of the gate targets under make -n, in one mode."""
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        skills = root / ".claude" / "skills"
        for name in ("r-project-setup", "r-node", "r-go", "r-jvm"):
            shutil.copytree(ROOT / "skills" / name, skills / name)
        (root / "Makefile").write_text(
            "TEST_CMD = $(PYTHON) -m unittest\n"
            "FORMAT_CMD = $(RUFF) format --check\nLINT_CMD = $(RUFF) check\n"
            "INTEGRATION_CMD = $(NODE) npm test && $(GO) test ./...\n"
            "BUILD_CMD = $(GRADLE_RUN) $(JDK_IMAGE) ./gradlew assemble\n"
            "COVERAGE_CMD = $(COVERAGE_PYTHON) cover.py && REPORT=x $(DIFF_COVER)\n"
            "include .claude/skills/r-project-setup/project.mk\n"
            "include .claude/skills/r-node/node.mk\n"
            "include .claude/skills/r-go/go.mk\n"
            "include .claude/skills/r-jvm/jvm.mk\n",
            encoding="utf-8",
        )
        env = dict(os.environ, HOME=str(root), TOOLS=tools)
        targets = ["editorconfig", "format", "lint", "test", "integration"]
        result = subprocess.run(
            ["make", "-n", *targets, "build", "coverage"],
            cwd=root,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_host_mode_runs_the_gate_tools_from_path(self):
        """id: R-129"""
        host = self.dry_run("host")
        self.assertNotIn("podman", host)
        for command in (
            "editorconfig-checker",
            "ruff format --check",
            "python3 -m unittest",
            "env npm_config_update_notifier=false npm test",
            "env GOFLAGS=-buildvcs=false go test",
            "reports.gradle\" ' gradle-host docker.io/library/eclipse-temurin",
            "diff-cover",
        ):
            self.assertIn(command, host)
        self.assertIn("podman run", self.dry_run("podman"))

    def test_host_tools_installs_the_pinned_versions(self):
        """id: R-129"""
        text = (SETUP / "tools.mk").read_text(encoding="utf-8")
        recipe = text.split("\nhost-tools: ## ", 1)[1].split("\n\n", 1)[0]
        for pin in (
            '"ruff==$(RUFF_VERSION)"',
            '"coverage==$(COVERAGE_VERSION)"',
            '"diff-cover==$(DIFF_COVER_VERSION)"',
            '"apm-cli==$(APM_VERSION)"',
            "editorconfig-checker@v$(EDITORCONFIG_VERSION)",
        ):
            self.assertIn(pin, recipe)
        self.assertIn("ifeq ($(value TOOLS),host)", text)
        self.assertIn("setup: host-tools", text)


class ShellTemplateTest(unittest.TestCase):
    """The Makefile template of a shell project, in a project that copies it."""

    def project(self):
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        skills = root / ".claude" / "skills"
        for name in ("r-project-setup", "r-shell", "r-project-report"):
            shutil.copytree(ROOT / "skills" / name, skills / name)
        shutil.copy(
            ROOT / "skills" / "r-shell" / "templates" / "Makefile.shell",
            root / "Makefile",
        )
        (root / "sync-tool").write_text("#!/bin/bash\necho hi\n", encoding="utf-8")
        (root / "tests").mkdir()
        (root / "tests" / "sync-tool.bats").write_text("# id: R-1\n", encoding="utf-8")
        return root

    def dry_run(self, root, tools, *targets):
        env = dict(os.environ, HOME=str(root), TOOLS=tools)
        result = subprocess.run(
            [
                "make",
                "--warn-undefined-variables",
                "-n",
                *targets,
                "SHELL_FILES=sync-tool",
            ],
            cwd=root,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("undefined variable", result.stderr)
        return result.stdout

    def test_the_template_runs_each_shell_tool_in_its_image_or_from_path(self):
        """id: R-163"""
        root = self.project()
        targets = ("format", "lint", "build", "test", "integration", "coverage")
        podman = self.dry_run(root, "podman", *targets)
        for part in (
            "docker.io/mvdan/shfmt:v3.10.0 -d sync-tool tests",
            "docker.io/koalaman/shellcheck-alpine:v0.10.0 shellcheck -x sync-tool",
            "--entrypoint bash docker.io/bats/bats:1.11.1",
            "docker.io/bats/bats:1.11.1 -r tests",
            "--mount type=image,source=docker.io/bats/bats:1.11.1,destination=/opt/bats-core",
            "docker.io/kcov/kcov:v42 kcov --include-path=/work",
            "/opt/bats-core/opt/bats/bin/bats",
            "shell_cover_map.py",
        ):
            self.assertIn(part, podman)
        host = self.dry_run(root, "host", "format", "lint", "build", "test", "coverage")
        for part in (
            "shfmt -d sync-tool tests",
            "shellcheck -x sync-tool",
            "bats -r tests",
            "kcov --include-path=" + str(root),
            'bats "$file"',
        ):
            self.assertIn(part, host)
        self.assertNotIn("podman", host)

    def test_the_install_targets_copy_the_scripts_and_remove_them(self):
        """id: R-163"""
        root = self.project()
        prefix = root / "prefix"
        for target in ("install", "uninstall"):
            result = subprocess.run(
                ["make", target, f"PREFIX={prefix}", "SHELL_FILES=sync-tool"],
                cwd=root,
                env=dict(os.environ, HOME=str(root)),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            installed = prefix / "bin" / "sync-tool"
            if target == "install":
                self.assertTrue(os.access(installed, os.X_OK))
                self.assertEqual(
                    installed.read_text(encoding="utf-8"), "#!/bin/bash\necho hi\n"
                )
            else:
                self.assertFalse(installed.exists())

    def test_the_tooling_target_writes_the_files_and_formats_only_existing_scripts(
        self,
    ):
        """id: R-163"""
        root = self.project()
        shutil.rmtree(root / "tests")
        dry = self.dry_run(root, "podman", "shell-tooling")
        self.assertIn("mkdir -p tests", dry)
        self.assertIn("templates/editorconfig .editorconfig", dry)
        self.assertIn("grep -qx 'build/' .gitignore", dry)
        self.assertIn("format-fix", dry)


class UndefinedVariableTest(unittest.TestCase):
    def test_contract_targets_warn_about_no_undefined_variable(self):
        """id: R-71"""
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        skills = root / ".claude" / "skills"
        shutil.copytree(SETUP, skills / "r-project-setup")
        for name in ("r-project-report/report.mk", "r-record/index.mk"):
            target = skills / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / "skills" / name, target)
        (root / "Makefile").write_text(
            "RENDER_DOCS = 1\ninclude .claude/skills/r-project-setup/project.mk\n",
            encoding="utf-8",
        )
        # doctor runs under -n, so a stub podman stands in for the host one.
        path = support.fake_tool(root / "stub", "podman", "#!/bin/sh\nexit 0\n")
        env = dict(os.environ, HOME=str(root), PATH=path)
        result = subprocess.run(
            [
                "make",
                "--warn-undefined-variables",
                "-n",
                "setup",
                "build",
                "test",
                "docs",
                "project-report",
                "gates",
            ],
            cwd=root,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("undefined variable", result.stderr)

    def test_a_project_that_tests_tools_before_the_includes_warns_about_no_undefined_variable(
        self,
    ):
        """id: R-71"""
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        shutil.copytree(ROOT / "skills", root / ".claude" / "skills")
        # The command variables name variables that the later includes define,
        # and the project tests TOOLS before podman-python.mk defines it.
        (root / "Makefile").write_text(
            "TEST_CMD = $(NODE_RUN) $(NODE) test\n"
            "BUILD_CMD = $(GRADLE_RUN) $(MAVEN_MIRROR_ARGS) -v $(GRADLE_CACHE):/g\n"
            "LINT_CMD = $(call SDLC_LOG,lint,true)\n"
            "ifeq ($(value TOOLS),host)\n"
            "NODE_RUN =\n"
            "endif\n"
            "include .claude/skills/r-github-pipeline/sdlc.mk\n"
            "include .claude/skills/r-jvm/jvm.mk\n"
            "include .claude/skills/r-node/node.mk\n",
            encoding="utf-8",
        )
        path = support.fake_tool(root / "stub", "podman", "#!/bin/sh\nexit 0\n")
        env = dict(os.environ, HOME=str(root), PATH=path)
        env.pop("TOOLS", None)
        for tools in ([], ["TOOLS=host"]):
            result = subprocess.run(
                ["make", "--warn-undefined-variables", "-n", "help", *tools],
                cwd=root,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn("undefined variable", result.stderr)


class EditorconfigTemplate(unittest.TestCase):
    TEMPLATE = ROOT / "skills" / "r-project-setup" / "templates" / "editorconfig"

    def test_a_formatter_owns_the_layout_of_go_java_and_python(self):
        """id: R-2026-12-22-8qx"""
        config = configparser.ConfigParser()
        config.read_string("[top]\n" + self.TEMPLATE.read_text(encoding="utf-8"))
        section = config["{*.go,go.mod,go.sum,*.java,*.py}"]
        self.assertEqual(section["indent_style"], "unset")
        self.assertEqual(section["indent_size"], "unset")
        self.assertNotIn("*.py", config.sections())

    def test_this_collection_uses_the_template(self):
        """id: R-2026-12-22-8qx"""
        self.assertEqual(
            (ROOT / ".editorconfig").read_text(encoding="utf-8"),
            self.TEMPLATE.read_text(encoding="utf-8"),
        )


FAKE_DIFF_COVER = """#!/bin/sh
case "$1" in *fail*) exit 7 ;; esac
for arg in "$@"; do
  case "$arg" in markdown:*) out=${arg#markdown:} ;; esac
done
{ echo "args: $*"; cat "$1"; } > "$out"
"""


class SeveralCoverageReports(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        shutil.copytree(SETUP, self.root / ".claude" / "skills" / "r-project-setup")
        tools = self.root / "build" / "host-tools" / "bin"
        tools.mkdir(parents=True)
        support.script(tools / "diff-cover", FAKE_DIFF_COVER)
        # The diff of the change reads each untracked file with its own git.
        self.write(".gitignore", ".claude/\n")
        self.write("server.xml", "<coverage/>\n")
        self.write("ui/lcov.info", "SF:src/a.ts\nSF:ui/src/b.ts\nSF:./src/c.ts\n")
        run(["git", "init", "-q"], self.root)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def coverage(self, reports, *settings, command="$(DIFF_COVER_ALL)", tools="host"):
        self.write(
            "Makefile",
            f"COVERAGE_CMD = {command}\nCOVERAGE_REPORTS = {reports}\n"
            "include .claude/skills/r-project-setup/project.mk\n",
        )
        env = support.clean_env("CI", TOOLS=tools, LOG_QUIET="0", HOME=str(self.root))
        env["PATH"] = f"{self.root / 'shim'}{os.pathsep}{env['PATH']}"
        return support.run_make(self.root, "coverage", *settings, env=env)

    def report(self):
        return (self.root / "build/coverage/diff.md").read_text(encoding="utf-8")

    def test_each_report_has_a_heading_and_lcov_paths_get_their_folder_once(self):
        """id: R-2026-12-22-3zu"""
        result = self.coverage("server.xml ui/lcov.info@ui/")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        out = self.report()
        self.assertIn("# server.xml\n\nargs: server.xml ", out)
        self.assertIn("# ui/lcov.info\n\nargs: build/coverage/lcov-2.info ", out)
        self.assertIn("SF:ui/src/a.ts\nSF:ui/src/b.ts\nSF:ui/src/c.ts\n", out)
        self.assertIn(
            "SF:src/a.ts\n", (self.root / "ui/lcov.info").read_text(encoding="utf-8")
        )

    def test_a_missing_report_and_a_failed_diff_cover_fail_the_target(self):
        """id: R-2026-12-22-3zu"""
        missing = self.coverage("server.xml gone.xml")
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("the report gone.xml is missing", missing.stdout)
        self.assertFalse((self.root / "build/coverage/diff.md").exists())
        self.write("fail.xml", "<coverage/>\n")
        failed = self.coverage("fail.xml server.xml")
        self.assertNotEqual(failed.returncode, 0)
        self.assertFalse((self.root / "build/coverage/diff.md").exists())
        empty = self.coverage("")
        self.assertIn("COVERAGE_REPORTS is empty", empty.stdout)

    def test_a_failed_command_before_the_reports_fails_the_target(self):
        """id: R-2026-12-22-3zu"""
        result = self.coverage("server.xml", command="false && $(DIFF_COVER_ALL)")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.root / "build/coverage/diff.md").exists())

    def test_the_arguments_of_diff_cover_reach_one_report(self):
        """id: R-2026-12-22-3zu"""
        result = self.coverage(
            "",
            "DIFF_COVER_ARGS=--src-roots server/src/main/java",
            command="REPORT=server.xml $(DIFF_COVER)",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(
            "--fail-under=0 --src-roots server/src/main/java\n", self.report()
        )

    def test_the_podman_form_compares_all_reports_in_one_container(self):
        """id: R-2026-12-22-3zu"""
        self.write("other.xml", "<coverage/>\n")
        shim = self.root / "shim"
        calls = self.root / "podman-calls"
        # The stand-in runs the shell text of the container on this machine.
        support.fake_tool(
            shim,
            "podman",
            '#!/bin/sh\n[ "$1" = run ] || exit 0\n'
            f'echo run >> "{calls}"\n'
            'for last in "$@"; do :; done\nexec sh -c "$last"\n',
        )
        support.fake_tool(shim, "pip", "#!/bin/sh\n")
        support.fake_tool(shim, "python3", '#!/bin/sh\nshift 2\nexec diff-cover "$@"\n')
        support.fake_tool(shim, "diff-cover", FAKE_DIFF_COVER)
        result = self.coverage(
            "server.xml other.xml",
            "DIFF_COVER_ARGS=--src-roots server/src/main/java",
            tools="podman",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(calls.read_text(encoding="utf-8"), "run\n")
        out = self.report()
        for name in ("server.xml", "other.xml"):
            self.assertIn(f"# {name}\n\nargs: {name} ", out)
        self.assertEqual(out.count("--src-roots server/src/main/java\n"), 2)


if __name__ == "__main__":
    unittest.main()
