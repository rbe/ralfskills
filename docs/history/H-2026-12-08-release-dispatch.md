---
id: H-2026-12-08-release-dispatch
title: A new tag of the collection starts skills-update in the projects
status: started
adrs: [R-188]
skills: [r-develop, r-review, r-record, r-github-pipeline]
roadmap: []
proposals: []
---

# A new tag of the collection starts skills-update in the projects

## Plan

`r-plan` was not invoked. The nightly job `skills-update` of [R-175](../requirements/github-pipeline.md#r-175) has the cron 05:17 UTC. On 7 December 2026 GitHub started it about 12 hours late in the 10 projects. On 8 December 2026 at 06:01 UTC it had not started. On 8 December 2026 the owner asked that this collection starts the update itself. The owner asked whether a skill or a subskill does it. The dispatch belongs to the CI of this collection, as `release-tag` does, so no skill owns it.

## Develop

`Makefile` has the target `release-dispatch`, and the job `release-tag` of `.github/workflows/ci.yml` runs it after `make release-tag`. [R-188](../requirements/collection.md#r-188) states the rule. The variable `GH` and the target `gh-image` moved from `sdlc.mk` to the new file `gh.mk` of `r-github-pipeline`. `sdlc.mk` and the root `Makefile` include `gh.mk`, so the GitHub CLI has one definition. `tests/test_release_dispatch.py` checks the target with a fake `gh`. The README names the two secrets `DISPATCH_REPOS` and `DISPATCH_TOKEN`. `apm.yml` has the version 0.30.0.

## Review

`make gates` passed in Podman mode in a cloud session on 8 December 2026, with 404 tests. The test of [R-99](../requirements/github-pipeline.md#r-99) now reads the GitHub CLI from `gh.mk` and checks that `sdlc.mk` includes it. The tests use a fake `gh`, so no dispatch ran against GitHub. The change handles a token: the target passes it to `gh` by the environment only, and the public log names no repository.

## Release

Not invoked yet.
