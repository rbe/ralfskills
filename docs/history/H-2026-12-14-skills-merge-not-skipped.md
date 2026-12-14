---
id: H-2026-12-14-skills-merge-not-skipped
title: The job skills-merge runs after a skipped publish job
status: closed
adrs: [R-2026-12-14-2n9]
skills: [r-github-pipeline]
roadmap: []
proposals: []
---

# The job skills-merge runs after a skipped publish job

## Plan

`r-plan` was not invoked. In the v0.41.0 rollout, GitHub skipped `skills-merge` in all 7 update pull requests, although `report` passed.

## Develop

[R-2026-12-14-2n9](../requirements/github-pipeline.md#r-2026-12-14-2n9): without a status function, GitHub adds `success()` to the `if:` of a job. `success()` is false when an earlier job, such as `publish-container`, was skipped. The `if:` of `skills-merge` now starts with `!cancelled()`, as `report` does.

## Review

`make gates` passed in Podman in a cloud session on 14 December 2026.

## Release

The merge of the branch `claude/project-thread-7erj9m` into `main` ships this slice.
