#!/usr/bin/env python3
"""skills-update-ci and skills-merge-ci of sdlc.mk against a fake GitHub CLI and a local remote."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests import support

ROOT = Path(__file__).resolve().parents[1]

APM_YML = "\n".join(
    [
        "name: project",
        "version: 1.0.0",
        "dependencies:",
        "  apm:",
        "    - git: rbe/ralfskills",
        "      ref: {ref}",
        "      skills:",
        "        - r-plan",
        "",
    ]
)

# The fake gh logs each call. OPEN_PR (number, sha, head branch, tab
# separated) is the open update pull request. CHECKS holds the check runs
# of its head: rows separated by ";", each row name, start time, status,
# and conclusion, separated by ",".
PASSED = ";".join(
    [
        "setup,2026-01-01T00:00:01Z,completed,success",
        "build,2026-01-01T00:00:02Z,completed,success",
        "test,2026-01-01T00:00:02Z,completed,skipped",
    ]
)
FAILED = PASSED.replace(
    "test,2026-01-01T00:00:02Z,completed,skipped",
    "test,2026-01-01T00:00:02Z,completed,failure",
)
RUNNING = PASSED.replace(
    "test,2026-01-01T00:00:02Z,completed,skipped",
    "test,2026-01-01T00:00:02Z,in_progress,",
)
# A re-run: the first build failed, the newer build of the same name passed.
RERUN_PASSED = PASSED + ";build,2026-01-01T00:00:00Z,completed,failure"
RERUN_FAILED = (
    PASSED.replace(
        "build,2026-01-01T00:00:02Z,completed,success",
        "build,2026-01-01T00:00:02Z,completed,failure",
    )
    + ";build,2026-01-01T00:00:00Z,completed,success"
)

FAKE_GH = """#!/bin/sh
printf '%s\\n' "$*" >> "$GH_LOG"
tab=$(printf '\\t')
case "$*" in
    *"/pulls?head="*) printf '%s\\n' "$*" | grep -q "head=o:$GITHUB_REF_NAME&base=main&" || exit 3; if [ -n "$OPEN_PR" ]; then printf '%s\\n' "$OPEN_PR" | tr ',' "$tab"; fi ;;
    *"/pulls?state=open"*) if [ -n "$OPEN_PR" ]; then printf '%s\\n' "$OPEN_PR" | tr ',' "$tab"; fi ;;
    *"/check-runs?"*) printf 'check-runs token=%s\\n' "$GH_TOKEN" >> "$GH_LOG"; if [ -n "$CHECKS" ]; then printf '%s\\n' "$CHECKS" | tr ';' '\\n' | tr ',' "$tab"; fi ;;
    *"-X PUT"*"/merge"*) echo "Pull Request successfully merged" ;;
    *"-X POST"*"/dispatches"*) ;;
    *"-X POST"*"/pulls"*) echo "https://github.invalid/o/r/pull/8" ;;
    *) echo "fake gh: unexpected $*" >&2; exit 2 ;;
esac
"""

git_env = support.git_env
script = support.script


class SkillsUpdateCi(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        # The collection with the tags v0.1.0 and v0.10.0.
        self.skills_repo = self.root / "skills-repo"
        self.skills_repo.mkdir()
        self.git(self.skills_repo, "init", "-q", "-b", "main")
        self.git(self.skills_repo, "commit", "-q", "--allow-empty", "-m", "first")
        for tag in ("v0.1.0", "v0.10.0"):
            self.git(self.skills_repo, "tag", tag)
        # The project, with a bare repository as its remote origin.
        self.origin = self.root / "origin.git"
        subprocess.run(
            ["git", "init", "-q", "--bare", "-b", "main", str(self.origin)],
            env=git_env(),
            check=True,
        )
        self.project = self.root / "project"
        self.project.mkdir()
        shutil.copytree(ROOT / "skills", self.project / ".claude" / "skills")
        (self.project / "Makefile").write_text(
            "include .claude/skills/r-github-pipeline/sdlc.mk\n", encoding="utf-8"
        )
        (self.project / "apm.yml").write_text(
            APM_YML.format(ref="v0.1.0"), encoding="utf-8"
        )
        self.git(self.project, "init", "-q", "-b", "main")
        self.git(self.project, "remote", "add", "origin", str(self.origin))
        self.git(self.project, "add", "--", "Makefile", "apm.yml", ".claude")
        self.git(self.project, "commit", "-q", "-m", "project")
        self.git(self.project, "push", "-q", "origin", "main")
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        script(bin_dir / "gh", FAKE_GH)
        script(self.root / "apm", support.FAKE_APM)
        self.path = f"{bin_dir}{os.pathsep}{os.environ['PATH']}"
        self.gh_log = self.root / "gh.log"
        self.apm_log = self.root / "apm.log"

    def git(self, cwd, *args):
        return subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
            cwd=cwd,
            env=git_env(),
            check=True,
            capture_output=True,
            text=True,
        )

    def update(self, open_pr="", checks="", **env):
        return self.run_target("skills-update-ci", open_pr, checks, **env)

    def merge_ci(self, open_pr="", checks="", **env):
        env.setdefault("GITHUB_REF_NAME", "ralfskills-v0.10.0")
        return self.run_target("skills-merge-ci", open_pr, checks, **env)

    def run_target(self, target, open_pr="", checks="", **env):
        base = git_env()
        base.update(
            PATH=self.path,
            TOOLS="host",
            GH_TOKEN="t",
            GH_LOG=str(self.gh_log),
            APM_LOG=str(self.apm_log),
            APM_INSTALLS="1",
            OPEN_PR=open_pr,
            CHECKS=checks,
            **env,
        )
        return subprocess.run(
            [
                "make",
                "--no-print-directory",
                target,
                "GH_REPO=o/r",
                f"SKILLS_REPO_URL={self.skills_repo}",
                f"APM={self.root / 'apm'}",
            ],
            cwd=self.project,
            env=base,
            capture_output=True,
            text=True,
            check=False,
        )

    def add_workflow(self):
        """Commit a project ci.yml: the template and one project line."""
        template = ROOT / "skills" / "r-github-pipeline" / "templates" / "ci.yml"
        workflow = self.project / ".github" / "workflows" / "ci.yml"
        workflow.parent.mkdir(parents=True)
        workflow.write_text(
            template.read_text(encoding="utf-8") + "# project line\n",
            encoding="utf-8",
        )
        self.git(self.project, "add", "--", ".github")
        self.git(self.project, "commit", "-q", "-m", "workflow")
        self.git(self.project, "push", "-q", "origin", "main")

    def pending_log(self):
        """The log without the jq line, which names the marker itself."""
        lines = self.gh_log.read_text(encoding="utf-8").splitlines()
        return "\n".join(c for c in lines if "--jq [.[]" not in c)

    def branch_files(self):
        return self.git(
            self.origin, "show", "--name-only", "--format=", "ralfskills-v0.10.0"
        ).stdout.split()

    def calls(self):
        if not self.gh_log.exists():
            return []
        return self.gh_log.read_text(encoding="utf-8").splitlines()

    def merged(self):
        return any("-X PUT" in c and "/pulls/7/merge" in c for c in self.calls())

    def dispatches(self):
        return [c for c in self.calls() if "/actions/workflows/ci.yml/dispatches" in c]

    OPEN = "7,sha7,ralfskills-v0.10.0"

    def test_an_open_update_with_passed_checks_merges_and_starts_ci_on_main(self):
        """id: R-175"""
        result = self.update(open_pr=self.OPEN, checks=PASSED)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.merged(), self.calls())
        merge = [c for c in self.calls() if "/merge" in c][0]
        self.assertIn("merge_method=merge", merge)
        self.assertIn("sha=sha7", merge)
        dispatches = self.dispatches()
        self.assertEqual(len(dispatches), 1, dispatches)
        self.assertIn("ref=main", dispatches[0])
        self.assertIn("inputs[job]=report", dispatches[0])
        self.assertFalse(self.apm_log.exists())

    def test_an_open_update_with_a_failed_check_is_not_merged(self):
        """id: R-175"""
        result = self.update(open_pr=self.OPEN, checks=FAILED)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("failed", result.stdout)
        self.assertFalse(self.merged())
        self.assertEqual(self.dispatches(), [])

    def test_only_the_newest_check_run_of_a_name_counts(self):
        """id: R-185"""
        result = self.update(open_pr=self.OPEN, checks=RERUN_PASSED)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.merged(), self.calls())

    def test_checks_token_reads_the_check_runs_in_place_of_gh_token(self):
        """id: R-185"""
        result = self.update(open_pr=self.OPEN, checks=PASSED, CHECKS_TOKEN="ct")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("check-runs token=ct", self.calls())
        self.assertTrue(self.merged(), self.calls())

    def test_without_checks_token_gh_token_reads_the_check_runs(self):
        """id: R-185"""
        result = self.update(open_pr=self.OPEN, checks=PASSED)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("check-runs token=t", self.calls())

    def test_a_newer_failure_wins_over_an_older_success_of_the_same_name(self):
        """id: R-185"""
        result = self.update(open_pr=self.OPEN, checks=RERUN_FAILED)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("1 check(s)", result.stdout)
        self.assertFalse(self.merged())

    def test_an_open_update_with_a_running_check_is_not_merged(self):
        """id: R-175"""
        result = self.update(open_pr=self.OPEN, checks=RUNNING)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.merged())
        self.assertEqual(self.dispatches(), [])

    def test_an_open_update_without_checks_is_not_merged(self):
        """id: R-175"""
        result = self.update(open_pr=self.OPEN, checks="")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.merged())

    def test_skills_auto_merge_false_leaves_the_merge_to_a_human(self):
        """id: R-175"""
        result = self.update(
            open_pr=self.OPEN, checks=PASSED, SKILLS_AUTO_MERGE="false"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("waits for a human", result.stdout)
        self.assertFalse(self.merged())
        self.assertEqual(self.dispatches(), [])

    def test_without_a_pull_request_a_new_tag_gets_a_branch_a_pull_request_and_a_run(
        self,
    ):
        """id: R-175"""
        result = self.update()
        self.assertEqual(result.returncode, 0, result.stderr)
        branches = self.git(self.origin, "branch", "--format=%(refname:short)").stdout
        self.assertIn("ralfskills-v0.10.0", branches)
        subject = self.git(
            self.origin, "log", "-1", "--format=%s%n%an", "ralfskills-v0.10.0"
        )
        self.assertEqual(
            subject.stdout.splitlines(),
            ["Update RalfSkills to v0.10.0", "github-actions[bot]"],
        )
        files = self.git(
            self.origin, "show", "--name-only", "--format=", "ralfskills-v0.10.0"
        ).stdout.split()
        self.assertIn("apm.yml", files)
        self.assertIn("apm.lock.yaml", files)
        self.assertIn(".claude/skills/r-plan/NEW", files)
        pulls = [
            c
            for c in self.calls()
            if "-X POST" in c and c.endswith(("--jq .html_url",))
        ]
        self.assertEqual(len(pulls), 1, self.calls())
        self.assertIn("title=Update RalfSkills to v0.10.0", pulls[0])
        self.assertIn("head=ralfskills-v0.10.0", pulls[0])
        self.assertIn("base=main", pulls[0])
        dispatches = self.dispatches()
        self.assertEqual(len(dispatches), 1, dispatches)
        self.assertIn("ref=ralfskills-v0.10.0", dispatches[0])
        self.assertIn("inputs[job]=report", dispatches[0])
        self.assertFalse(self.merged())

    def test_a_changed_template_without_the_token_leaves_the_workflow_to_a_human(self):
        """id: R-183"""
        self.add_workflow()
        base = self.git(self.project, "rev-parse", "HEAD").stdout.strip()
        result = self.update(APM_EDIT_TEMPLATE="1")
        self.assertEqual(result.returncode, 0, result.stderr)
        files = self.branch_files()
        self.assertIn("apm.yml", files)
        self.assertNotIn(".github/workflows/ci.yml", files)
        log = self.pending_log()
        self.assertIn("workflow-sync: pending", log)
        self.assertIn(f"WORKFLOW_BASE={base}", log)
        self.assertEqual(len(self.dispatches()), 1, self.calls())
        workflow = (self.project / ".github/workflows/ci.yml").read_text("utf-8")
        self.assertTrue(workflow.startswith("# One pipeline for any language"))

    def test_a_changed_template_with_the_token_commits_the_workflow_and_starts_no_dispatch(
        self,
    ):
        """id: R-183"""
        self.add_workflow()
        result = self.update(APM_EDIT_TEMPLATE="1", SKILLS_TOKEN_SET="true")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(".github/workflows/ci.yml", self.branch_files())
        workflow = self.git(
            self.origin, "show", "ralfskills-v0.10.0:.github/workflows/ci.yml"
        ).stdout
        self.assertTrue(workflow.startswith("# One pipeline, changed by the new tag."))
        self.assertTrue(workflow.endswith("# project line\n"))
        self.assertEqual(self.dispatches(), [], self.calls())
        self.assertNotIn("workflow-sync: pending", self.pending_log())

    def test_a_conflicting_template_change_leaves_a_pending_pull_request_even_with_the_token(
        self,
    ):
        """id: R-183"""
        self.add_workflow()
        workflow = self.project / ".github/workflows/ci.yml"
        text = workflow.read_text(encoding="utf-8").splitlines(keepends=True)
        text[0] = "# A project first line.\n"
        workflow.write_text("".join(text), encoding="utf-8")
        self.git(self.project, "commit", "-q", "-am", "own first line")
        self.git(self.project, "push", "-q", "origin", "main")
        result = self.update(APM_EDIT_TEMPLATE="1", SKILLS_TOKEN_SET="true")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(".github/workflows/ci.yml", self.branch_files())
        log = self.pending_log()
        self.assertIn("workflow-sync: pending", log)
        self.assertIn("merges it by hand", log)

    def test_an_unchanged_template_changes_no_workflow_and_starts_the_run(self):
        """id: R-183"""
        self.add_workflow()
        result = self.update()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(".github/workflows/ci.yml", self.branch_files())
        self.assertNotIn("workflow-sync: pending", self.pending_log())
        self.assertEqual(len(self.dispatches()), 1, self.calls())

    def test_an_open_update_that_needs_workflow_sync_is_not_merged(self):
        """id: R-183"""
        result = self.update(open_pr=self.OPEN + ",true", checks=PASSED)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("make workflow-sync", result.stdout)
        self.assertFalse(self.merged())
        self.assertEqual(self.dispatches(), [])

    def test_an_open_update_merged_with_the_token_starts_no_dispatch(self):
        """id: R-183"""
        result = self.update(
            open_pr=self.OPEN + ",false", checks=PASSED, SKILLS_TOKEN_SET="true"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.merged(), self.calls())
        self.assertEqual(self.dispatches(), [])

    def test_without_a_pull_request_and_a_newer_tag_nothing_happens(self):
        """id: R-175"""
        (self.project / "apm.yml").write_text(
            APM_YML.format(ref="v0.10.0"), encoding="utf-8"
        )
        self.git(self.project, "commit", "-q", "-am", "pin")
        result = self.update()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.git(self.origin, "branch", "--format=%(refname:short)").stdout.split(),
            ["main"],
        )
        self.assertFalse(any("-X POST" in c for c in self.calls()), self.calls())

    def test_a_branch_other_than_the_default_branch_changes_nothing(self):
        """id: R-175"""
        self.git(self.project, "checkout", "-q", "-b", "feature")
        result = self.update(open_pr=self.OPEN, checks=PASSED)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("default branch", result.stdout)
        self.assertEqual(self.calls(), [])

    # The check runs of the head while the job skills-merge runs.
    MERGE_RUNNING = (
        PASSED
        + ";report,2026-01-01T00:00:03Z,completed,success;skills-merge,2026-01-01T00:00:04Z,in_progress,"
    )

    def test_the_ci_run_of_an_update_branch_merges_its_own_pull_request(self):
        """id: R-2026-12-14-2n9"""
        result = self.merge_ci(
            open_pr=self.OPEN, checks=self.MERGE_RUNNING, CHECK_SKIP="skills-merge"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.merged(), self.calls())
        dispatches = self.dispatches()
        self.assertEqual(len(dispatches), 1, dispatches)
        self.assertIn("ref=main", dispatches[0])

    def test_without_check_skip_the_running_merge_job_blocks_the_merge(self):
        """id: R-2026-12-14-2n9"""
        result = self.merge_ci(open_pr=self.OPEN, checks=self.MERGE_RUNNING)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("still run", result.stdout)
        self.assertFalse(self.merged())

    def test_the_ci_run_of_an_update_branch_with_a_failed_check_does_not_merge(self):
        """id: R-2026-12-14-2n9"""
        result = self.merge_ci(
            open_pr=self.OPEN,
            checks=FAILED + ";skills-merge,2026-01-01T00:00:04Z,in_progress,",
            CHECK_SKIP="skills-merge",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.merged())

    def test_the_merge_job_keeps_skills_auto_merge_and_workflow_sync_pending(self):
        """id: R-2026-12-14-2n9"""
        result = self.merge_ci(
            open_pr=self.OPEN, checks=PASSED, SKILLS_AUTO_MERGE="false"
        )
        self.assertIn("waits for a human", result.stdout)
        result = self.merge_ci(open_pr=self.OPEN + ",true", checks=PASSED)
        self.assertIn("make workflow-sync", result.stdout)
        self.assertFalse(self.merged())

    def test_the_merge_job_on_another_branch_changes_nothing(self):
        """id: R-2026-12-14-2n9"""
        result = self.merge_ci(
            open_pr=self.OPEN, checks=PASSED, GITHUB_REF_NAME="feature"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("no RalfSkills update branch", result.stdout)
        self.assertEqual(self.calls(), [])

    def test_the_merge_job_without_an_open_pull_request_merges_nothing(self):
        """id: R-2026-12-14-2n9"""
        result = self.merge_ci(checks=PASSED)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("no open pull request", result.stdout)
        self.assertFalse(self.merged())


if __name__ == "__main__":
    unittest.main()
