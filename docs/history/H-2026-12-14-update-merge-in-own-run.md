---
id: H-2026-12-14-update-merge-in-own-run
title: An update pull request merges at the end of its own CI run
status: closed
adrs: [R-2026-12-14-2n9]
skills: [r-github-pipeline]
roadmap: []
proposals: []
---

# An update pull request merges at the end of its own CI run

## Plan

`r-plan` was not invoked. On 14 December 2026 the owner asked why the v0.40.0 update pull requests did not merge. GitHub started the scheduled run about 14 hours late, and only that later run merges. The owner chose the merge at the end of the CI run of the update branch.

## Develop

[R-2026-12-14-2n9](../requirements/github-pipeline.md#r-2026-12-14-2n9): the template job `skills-merge` needs `report` and runs `make skills-merge-ci` on a branch `ralfskills-vX.Y.Z`. The target reuses the merge conditions of `skills-update-ci`. `CHECK_SKIP` keeps the running job out of the check count.

## Review

`make gates` passed in Podman in a cloud session on 14 December 2026, with 538 tests. Two counts of `test_project_report.py` changed: 17 `$(GH) api` calls in `sdlc.mk`, and the help group of `skills-merge-ci`.

## Release

The merge of the branch `claude/project-thread-7erj9m` into `main` ships this slice.
