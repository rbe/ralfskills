---
id: H-2026-12-12-skill-dependency-diagram
title: The README shows which skill uses which skill
status: started
adrs: [R-101]
skills: [r-develop, r-review, r-record]
roadmap: []
proposals: []
---

# The README shows which skill uses which skill

## Plan

`r-plan` was not invoked. On 12 December 2026 the owner asked for a diagram of the dependencies between the skills, first in the artifact "ralfskills Map", then in this repository.

## Develop

`docs/diagrams/skill-dependencies.svg` shows each skill and the skills that it needs. A solid arrow is a step that reads or invokes a skill. A dashed arrow is a makefile include or a script that a recipe runs. The arrows come from the skill files on `main` at v0.34.0 (commit 52e00ee). The README has the new section "Which skill uses which skill". [R-101](../requirements/collection.md#r-101) now names three diagrams, and its test checks the third section.

## Review

`make gates` passed in Podman mode in a cloud session on 12 December 2026: editorconfig, format, lint, test with 465 tests, integration, and coverage. The change adds no listener, no secret, no personal data, and no command. It changes no skill file, so `apm.yml` keeps its version.

## Release

Not invoked yet.
