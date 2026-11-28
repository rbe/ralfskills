---
id: H-2026-11-28-close-in-the-pull-request
title: r-review opens the pull request, and r-release closes the task in it
status: closed
adrs: []
skills: [r-record, r-develop, r-review, r-release]
roadmap: []
proposals: []
---

# r-review opens the pull request, and r-release closes the task in it

## Plan

`r-plan` was not invoked. The owner chose on 28 November 2026 that `r-review` opens the pull request and `r-release` closes the task after the owner's test. Before, `r-release` pushed first and closed later, so the owner often merged first and the close needed a second pull request, as in finanzdesk #88 and #89.

## Develop

`r-review` has new steps 13 to 15: commit, push, `make pull-request`, `make ci-status WAIT=1`, and a message to the owner ([R-162](../requirements/review.md#r-162)). `r-release` no longer pushes the change. It stops when the branch is already merged, asks whether the owner's test passed, and closes on the same branch before the merge ([R-57](../requirements/release.md#r-57)). The board map diagram shows the new order.

## Review

`TOOLS=host make gates` ran in the cloud session. The pull request states the result.

## Release

Ships with the merge of the pull request by the owner and the next tag.
