---
id: H-2026-12-13-reports-in-build
title: Reports in build, release notes in GitHub Releases
status: started
adrs: [R-2026-12-13-dn7, R-2026-12-13-93f, R-205, R-74, R-60]
skills: [r-adoption-report, r-token-cost-report, r-system-state-report, r-project-setup]
roadmap: []
proposals: []
---

# Reports in build, release notes in GitHub Releases

## Plan

`r-plan` was not invoked. On 13 December 2026 the owner chose a skill for the adoption report and one for the token cost report, each writing into `build/`, and the GitHub Release as the place of the release note. On a decision card the owner chose that the state report also goes into `build/`. The owner deletes `docs/releases/` and `docs/reports/` himself.

## Develop

[R-2026-12-13-dn7](../requirements/adoption-report.md#r-2026-12-13-dn7): `r-adoption-report` writes `build/reports/adoption-YYYY-MM-DD.md` on request.

[R-2026-12-13-93f](../requirements/token-cost-report.md#r-2026-12-13-93f): `r-token-cost-report` writes `build/reports/token-cost-YYYY-MM-DD.md` on request.

[R-205](../requirements/collection.md#r-205): the release pull request changes only `version`, and its description is the release note. `make release-notes` creates the GitHub Release of the new tag from that description, and the CI job `release-tag` runs it. `make release-check` now also refuses a note file.

[R-74](../requirements/system-state-report.md#r-74): `r-system-state-report` writes `build/reports/state-YYYY-MM-DD.md`.

R-204 is deleted with its unit test. [R-60](../requirements/project-setup.md#r-60), `CLAUDE.md`, the entry file template, the README, the glossary, and the skill dependency diagram name the two new skills.

## Review

`make gates` passed in Podman in a cloud session on 13 December 2026: `make editorconfig`, `make format`, `make lint`, `make test` with 531 tests, `make integration`, and `make coverage`. `make release-check` passed. `make release-notes` ran only against a fake GitHub CLI in `tests/test_release_notes.py`, not against GitHub. This change leaves `version` at 0.39.0 and leaves `docs/releases/` and `docs/reports/` in place.

## Release

Not invoked yet.
