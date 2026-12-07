#!/usr/bin/env python3
"""gh-token and GH_TOKEN_FROM_KEYRING of sdlc.mk against a fake keyring tool."""

import base64
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.support import script

ROOT = Path(__file__).resolve().parents[1]

# The fake security of macOS prints the content of KEYRING for the service
# gh:github.com, and fails like security for an unknown item.
FAKE_SECURITY = """#!/bin/sh
echo "$@" >> "$KEYRING_LOG"
if [ "$1 $2 $3" = "find-generic-password -s gh:github.com" ] && [ -n "$KEYRING" ]; then
    printf '%s\\n' "$KEYRING"; exit 0
fi
echo 'security: SecKeychainSearchCopyNext: The specified item could not be found in the keychain.' >&2
exit 44
"""

# The fake secret-tool of Linux prints KEYRING for the service gh:github.com.
FAKE_SECRET_TOOL = """#!/bin/sh
echo "$@" >> "$KEYRING_LOG"
if [ "$1 $2 $3" = "lookup service gh:github.com" ] && [ -n "$KEYRING" ]; then
    printf '%s' "$KEYRING"; exit 0
fi
exit 1
"""

MAKEFILE = """include .claude/skills/r-project-setup/tools.mk
include .claude/skills/r-github-pipeline/sdlc.mk

show-token:
\t@$(GH_TOKEN_FROM_KEYRING); printf 'token=%s\\n' "$$GH_TOKEN"
"""


class KeyringToken(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        shutil.copytree(ROOT / "skills", self.root / ".claude" / "skills")
        (self.root / "Makefile").write_text(MAKEFILE, encoding="utf-8")
        self.bin = self.root / "fakebin"
        self.bin.mkdir()
        self.log = self.root / "keyring.log"

    def tool(self, name, text):
        script(self.bin / name, text)

    def make(self, target, keyring="", **extra):
        env = {
            k: v for k, v in os.environ.items() if k not in ("MAKEFLAGS", "GH_TOKEN")
        }
        # Only the fake tools and the base tools: a real security or
        # secret-tool of the host must not answer.
        path = [str(self.bin)]
        for name in (
            "make",
            "sh",
            "base64",
            "printf",
            "sed",
            "awk",
            "git",
            "cat",
            "uname",
        ):
            found = shutil.which(name)
            if found and str(Path(found).parent) not in path:
                path.append(str(Path(found).parent))
        env.update(
            PATH=os.pathsep.join(path),
            KEYRING=keyring,
            KEYRING_LOG=str(self.log),
            **extra,
        )
        return subprocess.run(
            ["make", "--no-print-directory", target],
            cwd=self.root,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_reads_a_plain_token_from_the_macos_keychain(self):
        """id: R-187"""
        self.tool("security", FAKE_SECURITY)
        result = self.make("gh-token", keyring="gho_plain")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "gho_plain\n")

    def test_decodes_a_go_keyring_token(self):
        """id: R-187"""
        self.tool("security", FAKE_SECURITY)
        encoded = base64.b64encode(b"gho_encoded").decode()
        result = self.make("gh-token", keyring=f"go-keyring-base64:{encoded}")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "gho_encoded\n")

    def test_reads_the_secret_service_on_linux(self):
        """id: R-187"""
        self.tool("secret-tool", FAKE_SECRET_TOOL)
        result = self.make("gh-token", keyring="gho_linux")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "gho_linux\n")

    def test_fails_and_names_gh_login_without_a_token(self):
        """id: R-187"""
        self.tool("security", FAKE_SECURITY)
        result = self.make("gh-token")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("make gh-login", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_fails_without_a_keyring_tool(self):
        """id: R-187"""
        result = self.make("gh-token", keyring="gho_plain")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no keyring tool", result.stderr)

    def test_exports_the_keyring_token_as_gh_token(self):
        """id: R-187"""
        self.tool("security", FAKE_SECURITY)
        result = self.make("show-token", keyring="gho_plain")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "token=gho_plain\n")

    def test_keeps_a_gh_token_of_the_environment(self):
        """id: R-187"""
        self.tool("security", FAKE_SECURITY)
        result = self.make("show-token", keyring="gho_plain", GH_TOKEN="gho_env")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "token=gho_env\n")
        self.assertFalse(self.log.exists())

    def test_stops_the_recipe_without_a_token(self):
        """id: R-187"""
        self.tool("security", FAKE_SECURITY)
        result = self.make("show-token")
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("token=", result.stdout)


if __name__ == "__main__":
    unittest.main()
