---
id: H-2026-12-06-check-tag-optional
title: check-tag is a target of r-github-pipeline for check-docs
status: started
adrs: [R-111]
skills: [r-develop, r-review, r-record, r-project-setup]
roadmap: []
proposals: []
---

# check-tag is a target of r-github-pipeline for check-docs

## Plan

`r-plan` was not invoked. On 6 December 2026 `make test` of cloudsync failed on v0.21.0. `check_docs.py` reported that `r-review/references/merge-order.md` names `make check-tag`, which no makefile of cloudsync defines. cloudsync does not install `r-github-pipeline`, and `sdlc.mk` of that skill defines `check-tag`.

## Develop

`OPTIONAL_SKILL_TARGETS` in `check_docs.py` lists `check-tag` under `r-github-pipeline`. A project without that skill no longer fails on the target. `test_check_docs.py` has a test for it, and the test fails without the change.

## Review

`make gates` passed in Podman mode in a cloud session on 6 December 2026. The change adds no listener, no secret, and no personal data.

## Release

Not invoked yet.
