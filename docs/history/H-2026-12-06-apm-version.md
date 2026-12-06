---
id: H-2026-12-06-apm-version
title: One APM version and a fixed package version
status: started
adrs: [R-173]
skills: [r-develop, r-review, r-record, r-project-setup]
roadmap: []
proposals: []
---

# One APM version and a fixed package version

## Plan

`r-plan` was not invoked. On 6 December 2026 the owner asked why the `version` field of `apm.lock.yaml` changes between `0.0.0` and `unknown` in merge conflicts, and asked for one pinned APM version in all projects.

## Develop

The APM source of 0.36.1, 0.39.0, and 0.39.4 has two paths for a skill bundle without `apm.yml`. A download writes `0.0.0` in `models/validation.py`, and the cache writes `unknown` in `install/sources.py`. A test in a cloud session showed both values with APM 0.36.1 and 0.39.4: a changed `ref` with `apm install` wrote `0.0.0`, and the other commands wrote `unknown`. The APM version does not decide the value. The root `apm.yml` now names `ralfskills` and `version: 0.22.0`. With that file, both APM versions wrote `version: 0.22.0` on every path, the package type stayed `skill_bundle`, and the lock listed the same 372 files. `APM_VERSION` is now 0.39.4, the newest release on PyPI on that day. [R-173](../requirements/collection.md#r-173) states both rules.

## Review

`make gates` passed in Podman mode in a cloud session on 6 December 2026: editorconfig, format, lint, test with 318 tests, integration, and coverage. The change adds no listener, no secret, and no personal data.

## Release

Not invoked yet.
