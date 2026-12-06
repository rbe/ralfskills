---
id: H-2026-12-06-merge-order
title: Merge order across repositories
status: closed
adrs: [R-168, R-169, R-170, R-171, R-172]
skills: [r-plan, r-develop, r-review, r-release, r-record, r-python, r-security, r-privacy, r-ux-ui-design, r-api-design, r-observability, r-performance]
roadmap: []
proposals: [P-1]
---

# Merge order across repositories

## Plan

The slice starts from P-1. On 6 December 2026 the owner chose all five recommended answers.

## Develop

`r-review` step 15 writes the block `Merge order`, described in `references/merge-order.md`. `r-develop` and `r-release` have the pin, draft, merge commit, and tag rules. [R-168](../requirements/review.md#r-168) to [R-172](../requirements/review.md#r-172) are in force. Five tests in `test_project_report.py` name them. python: the language skill for the test file.

## Review

`make gates` with the environment variable `TOOLS=host` passed all six gates, and diff coverage is 100%. security, privacy, ux-ui-design, api-design, observability, performance: no code path changes, only skill text. Left alone: `make test TOOLS=host` on the command line fails 12 runner tests, also on `main`.

## Release

The merge of the pull request ships it.
