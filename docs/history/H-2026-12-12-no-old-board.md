---
id: H-2026-12-12-no-old-board
title: The collection drops the old board and merges repeated rows
status: closed
adrs: [R-3, R-4, R-24, R-30, R-56, R-58, R-61, R-71, R-75, R-76, R-77, R-94, R-98, R-168, R-178, R-179, R-180, R-194]
skills: [r-develop, r-review, r-record]
roadmap: []
proposals: []
---

# The collection drops the old board and merges repeated rows

## Plan

`r-plan` was not invoked. On 12 December 2026 the owner said that no project has an old board, that the collection needs no backward compatibility, and asked to cut obsolete or repeated rows.

## Develop

The skill `r-migrate-docs`, `old-board.mk`, `make old-board`, and `make old-board-delete` are deleted. The general rules no longer run `make old-board` before the first skill. `r-onboard` lost its old-board and `AGENTS.md` steps.

Deleted rows: R-5, R-21, and R-29 of the old board, R-147 to R-149, and R-131 to R-142, which repeated the checks of their subskill. Merged rows: R-10, R-31, R-32, R-33, R-102, and R-103 into [R-30](../requirements/plan.md#r-30); R-105 into [R-4](../requirements/record.md#r-4); R-152 into [R-56](../requirements/record.md#r-56); R-106 into [R-58](../requirements/record.md#r-58); R-55 into [R-61](../requirements/record.md#r-61); R-23 into [R-71](../requirements/project-setup.md#r-71); R-40 and R-43 into [R-75](../requirements/project-setup.md#r-75); R-51 into [R-76](../requirements/project-setup.md#r-76); R-86 into [R-77](../requirements/board-merge-report.md#r-77); R-121 into [R-94](../requirements/github-pipeline.md#r-94); R-184 into [R-98](../requirements/github-pipeline.md#r-98); R-171 and R-172 into [R-168](../requirements/review.md#r-168); R-119 into [R-178](../requirements/github-pipeline.md#r-178); R-189 into [R-179](../requirements/github-pipeline.md#r-179); R-92 into [R-180](../requirements/project-setup.md#r-180); R-156 and R-157 into [R-194](../requirements/jvm.md#r-194); R-25 into [R-24](../requirements/record.md#r-24); R-64 into [R-3](../requirements/project-report.md#r-3). Sentences about finished moves left [R-19](../requirements/collection.md#r-19), [R-128](../requirements/jvm.md#r-128), [R-192](../requirements/jvm.md#r-192), [R-200](../requirements/project-setup.md#r-200), and [R-202](../requirements/github-pipeline.md#r-202). Each test of a merged row names the row that holds it now.

## Review

`make gates` passed with `TOOLS=host` in a cloud session on 12 December 2026, with 471 tests. Podman did not run.

## Release

The owner merged ralfskills#97 on 12 December 2026. `apm.yml` kept 0.35.1, so no tag was created. The task was closed after the merge in a second pull request. The projects drop `r-migrate-docs` before the next tag.
