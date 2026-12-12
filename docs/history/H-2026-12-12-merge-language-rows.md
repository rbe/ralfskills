---
id: H-2026-12-12-merge-language-rows
title: The collection merges runner, language, coverage, and test rows
status: open
adrs: [R-1, R-36, R-47, R-155, R-169, R-186]
skills: [r-develop, r-review, r-record]
roadmap: []
proposals: []
---

# The collection merges runner, language, coverage, and test rows

## Plan

`r-plan` was not invoked. On 12 December 2026 the owner chose findings 1 to 7 of the requirement review that followed ralfskills#97.

## Develop

Merged rows: R-165, R-166, R-167, and R-174 into [R-186](../requirements/project-setup.md#r-186); R-37, R-38, R-39, and R-68 into [R-36](../requirements/collection.md#r-36), which moved to `collection.md`; R-164 and R-181 into [R-155](../requirements/project-report.md#r-155), which moved to `project-report.md`; R-63 into [R-1](../requirements/record.md#r-1); R-146 into [R-169](../requirements/develop.md#r-169); R-144 and R-145 into [R-47](../requirements/develop.md#r-47). `docs/requirements/python.md` had no row left and is deleted. One sentence that repeats a general rule or another row left [R-3](../requirements/project-report.md#r-3), [R-8](../requirements/develop.md#r-8), [R-28](../requirements/record.md#r-28), [R-30](../requirements/plan.md#r-30), [R-46](../requirements/github-pipeline.md#r-46), [R-48](../requirements/review.md#r-48), [R-49](../requirements/plan.md#r-49), [R-74](../requirements/system-state-report.md#r-74), [R-95](../requirements/github-pipeline.md#r-95), [R-107](../requirements/skills-review.md#r-107), [R-162](../requirements/review.md#r-162), and [R-183](../requirements/github-pipeline.md#r-183). The requirement files hold 137 rows instead of 151. Each test of a merged row names the row that holds it now.

## Review

`make gates` passed with `TOOLS=host` in a cloud session on 12 December 2026, with 472 tests. Podman did not run.

## Release
