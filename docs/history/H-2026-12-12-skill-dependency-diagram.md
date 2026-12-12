---
id: H-2026-12-12-skill-dependency-diagram
title: The README shows which skill uses which skill
status: closed
adrs: [R-101]
skills: [r-develop, r-review, r-record]
roadmap: []
proposals: []
---

# The README shows which skill uses which skill

## Plan

`r-plan` was not invoked. On 12 December 2026 the owner asked for a diagram of the dependencies between the skills.

## Develop

`docs/diagrams/skill-dependencies.svg` shows which skill reads, invokes, or includes files of which skill, from the skill files at v0.34.0. The README has the section "Which skill uses which skill". [R-101](../requirements/collection.md#r-101) names three diagrams, and its test checks the third.

## Review

`make gates` passed in Podman mode in a cloud session on 12 December 2026, with 465 tests. No skill file changed, so `apm.yml` kept its version.

## Release

The owner merged ralfskills#93 on 12 December 2026. The task was closed after the merge in a second pull request, because the close step was missed before the merge.
