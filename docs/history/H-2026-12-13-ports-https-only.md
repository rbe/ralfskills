---
id: H-2026-12-13-ports-https-only
title: The port table says https for every project with a server
status: started
adrs: []
skills: [r-github-pipeline, r-record]
roadmap: []
proposals: []
---

# The port table says https for every project with a server

## Plan

`r-plan` was not invoked. On 2026-12-13 the owner set the rule "https only" for every project. emailtodisk, erechnung, odisee26, and reelbox now serve https.

## Develop

`references/ports.md` names https for emailtodisk, erechnung, and reelbox. It, `SKILL.md`, and the comment of `PORT` in `container.mk` no longer name port 8080 for http. The same holds for README, `references/makefile.md`, and the row [R-115](../requirements/github-pipeline.md#r-115).

## Review

`make gates` passed with `TOOLS=host` in the cloud session. `test_project_report.py` checks the new sentence of `SKILL.md`.

## Release

The merge of the branch `claude/project-thread-liuxgr` into `main` ships this slice.
