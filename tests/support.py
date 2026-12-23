"""Helpers that the tests of the makefiles share."""

import os
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Records its arguments, as APM would run in Podman. With APM_INSTALLS set,
# it also writes a skill file and the lock file, as an install does. With
# APM_EDIT_TEMPLATE set, it changes the first line of the CI template, as a
# new tag with another template does.
FAKE_APM = """#!/bin/sh
echo "$@" >> "$APM_LOG"
if [ -n "$APM_INSTALLS" ]; then
    mkdir -p .claude/skills/r-plan
    echo installed > .claude/skills/r-plan/NEW
    echo locked > apm.lock.yaml
fi
if [ -n "$APM_EDIT_TEMPLATE" ]; then
    sed -i.bak '1s/.*/# One pipeline, changed by the new tag./' \\
        .claude/skills/r-github-pipeline/templates/ci.yml
    rm -f .claude/skills/r-github-pipeline/templates/ci.yml.bak
fi
"""


def clean_env(*drop, **extra):
    """The environment without MAKEFLAGS and the names in drop, plus extra.

    RALFSKILLS_LOG goes too. In host mode, make test sets it for the tests,
    and a target that a test runs would then write no log of its own.
    """
    drop = ("MAKEFLAGS", "RALFSKILLS_LOG", *drop)
    env = {k: v for k, v in os.environ.items() if k not in drop}
    env.update(extra)
    return env


def git_env(author=None, **extra):
    """The environment without MAKEFLAGS and without the git config of the host.

    With author set, git commits and tags with that name and an address of
    example.invalid.
    """
    env = clean_env(GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null")
    if author:
        email = f"{author}@example.invalid"
        env.update(
            GIT_AUTHOR_NAME=author,
            GIT_AUTHOR_EMAIL=email,
            GIT_COMMITTER_NAME=author,
            GIT_COMMITTER_EMAIL=email,
        )
    env.update(extra)
    return env


def git(cwd, *args, author=None):
    """Runs git in cwd with git_env and returns stdout. A failed git raises."""
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        env=git_env(author),
        check=True,
        capture_output=True,
        text=True,
    ).stdout


def run_make(cwd, *args, env):
    """Runs make in cwd and returns the result, whatever the exit status."""
    return subprocess.run(
        ["make", "--no-print-directory", *args],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def script(path, text):
    """Writes an executable script."""
    path.write_text(text, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)


def fake_tool(folder, name, text):
    """Writes a stand-in tool and returns a PATH that finds it first."""
    folder.mkdir(parents=True, exist_ok=True)
    script(folder / name, text)
    return f"{folder}{os.pathsep}{os.environ['PATH']}"


class CollectionRepository(unittest.TestCase):
    """A temporary git repository with the skills, the Makefile, and apm.yml."""

    version = "0.0.0"

    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        shutil.copytree(ROOT / "skills", self.repo / "skills")
        shutil.copy(ROOT / "Makefile", self.repo / "Makefile")
        self.write_version(self.version)
        self.git("init", "-q", "-b", "main")
        self.commit_release(f"release {self.version}")

    def git(self, *args, cwd=None):
        return git(cwd or self.repo, *args, author="owner")

    def write_version(self, version):
        (self.repo / "apm.yml").write_text(
            f"name: ralfskills\nversion: {version}\n", encoding="utf-8"
        )

    def commit_release(self, message):
        self.git("add", "--", "apm.yml", "Makefile", "skills")
        self.git("commit", "-q", "-m", message)

    def make(self, *args, **env):
        return run_make(self.repo, *args, env=git_env("owner", **env))
