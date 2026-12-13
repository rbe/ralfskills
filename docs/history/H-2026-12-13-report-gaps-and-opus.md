---
id: H-2026-12-13-report-gaps-and-opus
title: Gap lists in a separate file, test names once, Opus as orchestrator
status: started
adrs: [R-3, R-109, R-207]
skills: [r-project-report, r-review, r-system-state-report, r-project-setup, r-record, r-python]
roadmap: []
proposals: []
---

# Gap lists in a separate file, test names once, Opus as orchestrator

## Plan

`r-plan` was not invoked. On 13 December 2026 the owner accepted the proposals P1, P2, P3, and P5 of the token cost report of 12 December 2026. P3 changes the Makefile of odisee26 and has its own pull request there.

## Develop

`make project-report` also writes `build/project-gaps.md` with only the three gap lists (P1). The two reviews give the number of tests for each id, and only the map names the tests (P2). [R-207](../requirements/project-report.md#r-207) states both. The Agents section of `rules.md` names Opus as the strong model, and Fable only when the owner asks for Fable (P5). [R-109](../requirements/project-setup.md#r-109) states it.

The report of emailtodisk falls from 384,506 to 134,970 tokens. Its gaps file has 145 tokens. The report of this collection stays at 31,296 tokens, and its gaps file has 1,101 tokens. The Claude tokenizer measured these numbers in a cloud session.

## Review

`make gates` passed in Podman in a cloud session on 13 December 2026, with 497 tests. The diff coverage is 93 %.
