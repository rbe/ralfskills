#!/usr/bin/env python3
"""The workflow template of r-github-pipeline: update job, docs, and deps blocks."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "skills" / "r-github-pipeline" / "templates" / "ci.yml"
COLLECTION_CI = ROOT / ".github" / "workflows" / "ci.yml"


def jobs(text):
    """Return the text of each job under `jobs:` by its id."""
    body = text[text.index("\njobs:\n") :]
    found = {}
    for match in re.finditer(r"(?ms)^  ([a-z-]+):\n(.*?)(?=^  [a-z-]+:\n|\Z)", body):
        found[match.group(1)] = match.group(2)
    return found


def if_line(job):
    match = re.search(r"(?m)^    if: (>-\n(?:      .*\n)+|[^\n]*\n)", job)
    return match.group(1) if match else ""


def strip_blocks(text, *names):
    """Return the text without the optional blocks of the given names."""
    for name in names:
        text = re.sub(rf"(?ms)^ *# {name}: keep.*?^ *# End of {name}\.\n", "", text)
    return text


class WorkflowTemplate(unittest.TestCase):
    def setUp(self):
        self.text = TEMPLATE.read_text(encoding="utf-8")
        self.jobs = jobs(self.text)

    def test_the_template_runs_on_a_schedule_and_offers_the_job_skills_update(self):
        """id: R-175"""
        self.assertRegex(self.text, r'(?m)^  schedule:\n    - cron: "17 5 \* \* \*"\n')
        options = self.text[
            self.text.index("        options:") : self.text.index("\nconcurrency:")
        ]
        self.assertIn("          - skills-update\n", options)

    def test_the_update_job_runs_the_target_with_the_permissions_it_needs(self):
        """id: R-175"""
        job = self.jobs["skills-update"]
        self.assertIn(
            "if: github.event_name == 'schedule' || inputs.job == 'skills-update'", job
        )
        for permission in (
            "contents: write",
            "pull-requests: write",
            "actions: write",
            "checks: read",
        ):
            self.assertIn(f"      {permission}\n", job)
        self.assertIn(
            "      - uses: actions/checkout@v7\n        with:\n          fetch-depth: 0\n",
            job,
        )
        self.assertIn("      - run: make skills-update-ci\n", job)
        self.assertIn("SKILLS_AUTO_MERGE: ${{ vars.SKILLS_AUTO_MERGE }}", job)
        self.assertNotIn("needs:", job)

    def test_the_update_job_hands_the_optional_skills_token_to_checkout_and_make(self):
        """id: R-183"""
        job = self.jobs["skills-update"]
        self.assertIn("token: ${{ secrets.SKILLS_TOKEN || github.token }}", job)
        self.assertIn("GH_TOKEN: ${{ secrets.SKILLS_TOKEN || github.token }}", job)
        self.assertIn("SKILLS_TOKEN_SET: ${{ secrets.SKILLS_TOKEN != '' }}", job)
        self.assertIn("CHECKS_TOKEN: ${{ github.token }}", job)

    def test_the_merge_job_runs_after_report_on_an_update_branch_only(self):
        """id: R-2026-12-14-2n9"""
        job = self.jobs["skills-merge"]
        self.assertIn("    needs: report\n", job)
        condition = " ".join(if_line(job).replace(">-", "").split())
        self.assertTrue(condition.startswith("!cancelled() && "), condition)
        self.assertIn("startsWith(github.ref_name, 'ralfskills-v')", condition)
        self.assertIn("needs.report.result == 'success'", condition)
        self.assertIn(
            "(github.event_name == 'push' || inputs.job == 'report')", condition
        )
        for permission in (
            "contents: write",
            "pull-requests: write",
            "actions: write",
            "checks: read",
        ):
            self.assertIn(f"      {permission}\n", job)
        self.assertIn("      - run: make skills-merge-ci\n", job)
        self.assertIn("CHECK_SKIP: skills-merge", job)
        self.assertIn("GH_TOKEN: ${{ secrets.SKILLS_TOKEN || github.token }}", job)
        self.assertIn("SKILLS_AUTO_MERGE: ${{ vars.SKILLS_AUTO_MERGE }}", job)

    def test_the_other_jobs_do_not_run_on_the_schedule_or_for_the_update_job(self):
        """id: R-175"""
        guard = "github.event_name != 'schedule' && inputs.job != 'skills-update'"
        self.assertIn(guard, if_line(self.jobs["setup"]))
        report = if_line(self.jobs["report"])
        self.assertIn("!cancelled()", report)
        self.assertIn(guard, report)
        self.assertNotIn("skills-update", self.jobs["report"].split("    if:")[0])
        for name in ("build", "test", "docs", "publish-container"):
            job = self.jobs[name]
            self.assertRegex(job, r"(?m)^    needs: ", name)
            condition = if_line(job)
            self.assertNotIn("schedule", condition, name)
            self.assertNotIn("always()", condition, name)
            self.assertNotIn("!cancelled()", condition, name)
        # A job after setup runs only on a push or for a named job.
        for name in ("build", "test", "docs"):
            self.assertIn("github.event_name == 'push'", if_line(self.jobs[name]))

    def test_build_uploads_dist_only_for_a_run_that_publishes(self):
        """id: R-94"""
        publish = " ".join(
            if_line(self.jobs["publish-container"]).replace(">-", "").split()
        )
        steps = re.split(r"(?m)^      - ", self.jobs["build"])
        dist = [step for step in steps if "          name: dist\n" in step]
        self.assertEqual(len(dist), 1)
        self.assertIn(
            f"if: >- ({publish}) && hashFiles('build/dist/**') != '' with:",
            " ".join(dist[0].split()),
        )
        self.assertNotIn("build/image", self.text)

    def test_publish_takes_dist_when_the_build_uploaded_it(self):
        """id: R-126"""
        job = " ".join(self.jobs["publish-container"].split())
        self.assertIn(
            "download-artifact@v8 with: pattern: dist merge-multiple: true path: build/dist",
            job,
        )

    def test_the_template_has_no_github_release_job(self):
        """id: R-202"""
        self.assertNotIn("publish-github", self.text)
        self.assertNotIn("publish-github", self.jobs)
        self.assertNotIn("gh release", self.text)

    def test_the_concurrency_group_keeps_the_scheduled_run_apart_from_a_push_run(self):
        """id: R-175"""
        group = re.search(r"(?m)^  group: (.*)$", self.text).group(1)
        self.assertIn("github.event_name == 'schedule'", group)
        self.assertIn("inputs.job == 'skills-update'", group)
        self.assertIn("github.ref", group)

    def test_the_docs_job_stands_in_docs_blocks_beside_build_and_test(self):
        """id: R-176"""
        text = self.text
        self.assertEqual(text.count("# Docs: keep"), text.count("# End of Docs."))
        self.assertGreaterEqual(text.count("# End of Docs."), 4)
        job = self.jobs["docs"]
        self.assertIn("    needs: setup\n", job)
        self.assertIn("      - run: make docs\n", job)
        self.assertIn("path: build/docs\n", job)
        self.assertIn("name: report-docs\n", job)
        self.assertIn('contains(fromJSON(\'["docs","report"]\'), inputs.job)', job)
        self.assertEqual(len(re.findall(r"retention-days: (\d+)", job)), 2)
        self.assertIn("retention-days: 14\n", job)
        plain = strip_blocks(text, "Docs")
        self.assertNotIn("- run: make docs", plain)
        self.assertNotIn("docs", jobs(plain))
        self.assertNotIn("JOB_RESULT_DOCS", plain)
        self.assertNotIn("- docs\n", plain)
        self.assertIn("      - docs\n", text.split("  report:\n")[1])
        self.assertIn("JOB_RESULT_DOCS: ${{ needs.docs.result }}", text)

    def test_the_deps_blocks_pass_the_directory_build_deps_between_the_jobs(self):
        """id: R-177"""
        text = self.text
        self.assertEqual(text.count("# Deps: keep"), text.count("# End of Deps."))
        self.assertEqual(text.count("# End of Deps."), 4)
        self.assertIn("          name: deps\n          path: build/deps/\n", text)
        self.assertNotIn("node_modules.tar", text)
        for name in ("build", "test", "docs"):
            self.assertRegex(
                self.jobs[name],
                r"(?s)# Deps: keep.*actions/download-artifact@v8\n        with:\n"
                r"          name: deps\n          path: build/deps\n.*# End of Deps\.",
            )
        plain = strip_blocks(text, "Deps", "Docs")
        self.assertNotIn("name: deps", plain)
        # NODE_VERSION stays in the Node block.
        self.assertEqual(text.count("# Node: keep"), 1)
        self.assertIn('NODE_VERSION: "24"', text.split("# End of Node.")[0])

    def test_plain_steps_cache_the_tool_image_tar_between_the_jobs(self):
        """id: R-193"""
        env = self.text.split("\njobs:\n")[0]
        self.assertIn(
            "TOOL_IMAGE_TAR: /home/runner/.cache/ralfskills/tool-image.tar", env
        )
        self.assertNotIn("GRADLE_IMAGE_TAR", self.text)
        plain = strip_blocks(self.text, "Node", "Deps", "Docs", "Gradle")
        for name in ("setup", "build", "test"):
            job = jobs(plain)[name]
            self.assertIn("name: Restore the tool image", job, name)
            self.assertIn(
                "run: make tool-image-sum",
                job,
                name,
            )
            self.assertLess(
                job.index("id: tool-image-sum"),
                job.index("name: Restore the tool image"),
                name,
            )
            self.assertIn("actions/cache/restore@v6", job, name)
            self.assertIn("hashFiles('tools/Containerfile') != ''", job, name)
            self.assertIn("path: ${{ env.TOOL_IMAGE_TAR }}", job, name)
            self.assertIn(
                "key: tool-image-${{ runner.os }}-${{ steps.tool-image-sum.outputs.sum }}",
                job,
                name,
            )
        self.assertIn("name: Save the tool image", self.jobs["setup"])
        self.assertIn(
            "steps.tool-image.outputs.cache-hit != 'true'", self.jobs["setup"]
        )
        for name in ("build", "test"):
            self.assertNotIn("actions/cache/save", self.jobs[name])

    def test_the_gradle_blocks_keep_only_the_gradle_dependency_cache(self):
        """id: R-193"""
        for name in ("setup", "build", "test"):
            block = re.search(
                r"(?ms)^ *# Gradle: keep.*?^ *# End of Gradle\.\n", self.jobs[name]
            ).group(0)
            self.assertNotIn("tool image", block, name)
            self.assertIn("name: Restore the Gradle cache", block, name)

    def test_the_test_report_artifact_holds_the_reports_of_every_module(self):
        """id: R-194"""
        upload = self.jobs["test"].split("name: report-test")[1]
        for line in (
            "build/test-results",
            "**/build/test-results",
            "**/build/reports",
            "!apm_modules/**",
            "!node_modules/**",
            "!.claude/**",
        ):
            self.assertIn(f"            {line}\n", upload)

    def test_the_template_with_every_optional_block_deleted_is_the_image_pipeline(self):
        """id: R-177"""
        plain = strip_blocks(self.text, "Node", "Deps", "Docs", "Gradle")
        self.assertNotIn("name: deps", plain)
        self.assertNotIn("- run: make docs", plain)
        self.assertIn("make skills-update-ci", plain)


class CollectionWorkflow(unittest.TestCase):
    def test_the_collection_checks_every_push_and_tags_after_a_merge_to_main(self):
        """id: R-182"""
        text = COLLECTION_CI.read_text(encoding="utf-8")
        found = jobs(text)
        for target in ("editorconfig", "format", "lint", "test"):
            self.assertIn(f"      - run: make {target}\n", found["test"])
        tag = found["release-tag"]
        self.assertIn("    needs: test\n", tag)
        self.assertIn(
            "github.event_name == 'push' && github.ref == 'refs/heads/main'", tag
        )
        self.assertIn("      contents: write\n", tag)
        self.assertIn("fetch-depth: 0", tag)
        self.assertIn("      - run: make release-tag\n", tag)
        self.assertNotIn("contents: write", found["test"])

    def test_the_release_job_writes_the_github_release_after_the_tag(self):
        """id: R-205"""
        tag = jobs(COLLECTION_CI.read_text(encoding="utf-8"))["release-tag"]
        self.assertIn("      pull-requests: read\n", tag)
        self.assertLess(
            tag.index("      - run: make release-tag\n"),
            tag.index("      - run: make release-notes\n"),
        )
        self.assertLess(
            tag.index("      - run: make release-notes\n"),
            tag.index("      - run: make release-dispatch\n"),
        )
        self.assertIn("GH_TOKEN: ${{ github.token }}", tag)


if __name__ == "__main__":
    unittest.main()
