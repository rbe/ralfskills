---
id: H-2026-12-13-automatic-close
title: make pull-request closes the task on the branch
status: closed
adrs: [R-57, R-58, R-99, R-162]
skills: [r-develop, r-review, r-record, r-shell, r-python]
roadmap: []
proposals: []
---

# make pull-request closes the task on the branch

## Plan

`r-plan` was not invoked. On 13 December 2026 the owner agreed that the close of a task happens automatically on the branch of its pull request. On 12 December 2026 three tasks closed in a second pull request after the merge.

## Develop

`make history-close` of `r-record` closes the history files of the branch. `make pull-request` moved to `gh.mk`, runs it, commits, and pushes before it opens the pull request. [R-57](../requirements/release.md#r-57), [R-58](../requirements/record.md#r-58), [R-99](../requirements/github-pipeline.md#r-99), and [R-162](../requirements/review.md#r-162) state it.

## Review

`make gates` passed in Podman in a cloud session on 13 December 2026, with 494 tests. The diff coverage is 93 %. The command-line part of `history.py` runs only in the Make tests, which coverage does not count.

## Release

The merge of the branch `claude/project-thread-0oxrsg` into `main` ships this slice.
