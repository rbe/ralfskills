---
id: H-2026-12-13-reports-in-build
title: Reports in build, release notes in GitHub Releases
status: closed
adrs: [R-2026-12-13-dn7, R-2026-12-13-93f, R-205, R-74, R-60]
skills: [r-adoption-report, r-token-cost-report, r-system-state-report, r-project-setup]
roadmap: []
proposals: []
---

# Reports in build, release notes in GitHub Releases

## Plan

`r-plan` was not invoked. On 13 December 2026 the owner chose one skill for each report, reports in `build/`, and release notes in the GitHub Release.

## Develop

[R-2026-12-13-dn7](../requirements/adoption-report.md#r-2026-12-13-dn7) and [R-2026-12-13-93f](../requirements/token-cost-report.md#r-2026-12-13-93f): `r-adoption-report` and `r-token-cost-report` write into `build/reports/` on request. [R-74](../requirements/system-state-report.md#r-74): the state report goes there too. [R-205](../requirements/collection.md#r-205): `make release-notes` creates the GitHub Release from the description of the release pull request. R-204 is deleted.

## Review

`make gates` passed in Podman: 531 tests. `make release-notes` ran only against a fake GitHub CLI.

## Release

The merge of the branch `claude/project-thread-e71y7d` into `main` ships this slice.
