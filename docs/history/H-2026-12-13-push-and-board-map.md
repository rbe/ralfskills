---
id: H-2026-12-13-push-and-board-map
title: make pull-request pushes every branch, and the board map shows the close
status: closed
adrs: [R-101, R-162]
skills: [r-develop, r-review, r-record, r-shell, r-python]
roadmap: []
proposals: []
---

# make pull-request pushes every branch, and the board map shows the close

## Plan

`r-plan` was not invoked. The release pull request of v0.37.0 found two defects of ralfskills#108.

## Develop

`make pull-request` pushed the branch only after a close commit, so a branch without a history file got HTTP 422 from GitHub. It now pushes every branch before it opens the pull request. `docs/diagrams/board-map.svg` shows that `r-review` closes the task, as [R-101](../requirements/collection.md#r-101) and [R-162](../requirements/review.md#r-162) require.

## Review

`make gates` passed in Podman in a cloud session on 13 December 2026, with 495 tests. A new test opens a pull request from a branch without a history file.

## Release

The merge of the branch `claude/project-thread-eagw23` into `main` ships this slice.
