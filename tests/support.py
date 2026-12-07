"""Helpers that the tests of the makefiles share."""

import os
import stat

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


def git_env(author=None, **extra):
    """The environment without MAKEFLAGS and without the git config of the host.

    With author set, git commits and tags with that name and an address of
    example.invalid.
    """
    env = {k: v for k, v in os.environ.items() if k != "MAKEFLAGS"}
    env.update(GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null")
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


def script(path, text):
    """Writes an executable script."""
    path.write_text(text, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)
