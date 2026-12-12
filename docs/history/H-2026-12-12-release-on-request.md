---
id: H-2026-12-12-release-on-request
title: The collection raises its version only in a release pull request on request
status: closed
adrs: [R-173, R-182, R-204, R-205]
skills: [r-develop, r-review, r-record]
roadmap: []
proposals: []
---

# The collection raises its version only in a release pull request on request

## Plan

`r-plan` was not invoked. On 12 December 2026 the owner agreed that a pull request of a change does not raise `version` in `apm.yml`. Only when the owner asks for a release does an agent open one release pull request.

## Develop

[R-205](../requirements/collection.md#r-205) states the rule. [R-173](../requirements/collection.md#r-173), [R-182](../requirements/collection.md#r-182), and [R-204](../requirements/collection.md#r-204) now point to it. Before, [R-173](../requirements/collection.md#r-173) said that "the release pull request that a tag follows" sets `version`, and agents read every pull request as such a pull request. The root `Makefile` has the new target `release-check`, and `.github/workflows/ci.yml` runs it on every push. `tests/test_release_check.py` runs the target against a temporary repository. The README, `docs/releases/README.md`, `apm.yml`, and the glossary name the release pull request. This pull request leaves `version` at 0.36.0.

## Review

`make gates` passed in Podman in a cloud session on 12 December 2026, with 476 tests. The four tests of `tests/test_release_check.py` passed. `make release-check` on this branch printed that version 0.36.0 is unchanged.

## Release

The owner merged ralfskills#104 on 12 December 2026. `apm.yml` kept 0.36.0, so no tag was created. The task was closed after the merge in a second pull request.
