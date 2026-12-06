#!/usr/bin/env python3
"""cleanup-actions-artifacts of sdlc.mk against a fake GitHub CLI."""

import os
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# The fake gh lists three artifacts of the finished run 7. The DELETE of
# artifact 2 answers like GitHub for an artifact that is already gone.
# The DELETE of artifact 3 answers with the status in DELETE_3.
FAKE_GH = """#!/bin/sh
case "$*" in
    *"actions/artifacts?per_page"*) printf '1\\treport-setup\\t10\\t7\\n2\\treport-test\\t20\\t7\\n3\\treport-docs\\t30\\t7\\n' ;;
    *"actions/runs/7"*) echo completed ;;
    *"-X DELETE"*"/artifacts/2") echo 'gh: Not Found (HTTP 404)' >&2; exit 1 ;;
    *"-X DELETE"*"/artifacts/3")
        if [ -n "$DELETE_3" ]; then echo "gh: Server Error (HTTP $DELETE_3)" >&2; exit 1; fi ;;
    *"-X DELETE"*) ;;
    *) echo "fake gh: unexpected $*" >&2; exit 2 ;;
esac
"""


class ArtifactCleanup(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        shutil.copytree(ROOT / "skills", self.root / ".claude" / "skills")
        (self.root / "Makefile").write_text(
            "include .claude/skills/r-github-pipeline/sdlc.mk\n", encoding="utf-8"
        )
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        gh = bin_dir / "gh"
        gh.write_text(FAKE_GH, encoding="utf-8")
        gh.chmod(gh.stat().st_mode | stat.S_IEXEC)
        self.path = f"{bin_dir}{os.pathsep}{os.environ['PATH']}"

    def cleanup(self, **env):
        base = {k: v for k, v in os.environ.items() if k != "MAKEFLAGS"}
        base.update(PATH=self.path, TOOLS="host", GITHUB_RUN_ID="9", **env)
        return subprocess.run(
            [
                "make",
                "--no-print-directory",
                "cleanup-actions-artifacts",
                "PACKAGE=o/r",
            ],
            cwd=self.root,
            env=base,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_an_artifact_that_is_already_gone_does_not_stop_the_cleanup(self):
        """id: R-96"""
        result = self.cleanup()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("deleted artifact 1 report-setup", result.stdout)
        self.assertIn("artifact 2 report-test is already gone", result.stdout)
        self.assertIn("deleted artifact 3 report-docs", result.stdout)

    def test_another_delete_error_stops_the_cleanup(self):
        """id: R-96"""
        result = self.cleanup(DELETE_3="500")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("HTTP 500", result.stderr)
        self.assertNotIn("deleted artifact 3", result.stdout)


if __name__ == "__main__":
    unittest.main()
