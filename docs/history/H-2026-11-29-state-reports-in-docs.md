---
id: H-2026-11-29-state-reports-in-docs
title: State reports are saved in docs/reports
status: closed
adrs: [R-74]
skills: [r-record, r-develop, r-review]
roadmap: []
proposals: []
---

# State reports are saved in docs/reports

## Plan

`r-plan` was not invoked. On 29 November 2026, the owner asked that `r-system-state-report` save its report to `docs/reports/`. The owner also asked how this fits with `make links` and the step that wrote each id as a link by hand.

Step 5 saved the report as `reports/state-YYYY-MM-DD.md`. `links.py` of `r-record` reads only the Markdown files under `docs/`, so `make links` did not reach the report. The step therefore told the agent to write each link by hand. That contradicted `r-record`, which says to write an id as plain text and run `make links`.

## Develop

Step 5 of `r-system-state-report` now saves the report as `docs/reports/state-YYYY-MM-DD.md`, writes each id as plain text, and runs `make links`. Step 1 reads the last report in `docs/reports/`. [R-74](../requirements/system-state-report.md#r-74) now names `docs/reports/` as the place of the report. No script changed, because `links.py` and `ids.py` already read every Markdown file under `docs/`.

## Review

`make gates` passed in the cloud session, with Podman installed there.

## Release

Ships with the merge of the pull request by the owner and a tag.
