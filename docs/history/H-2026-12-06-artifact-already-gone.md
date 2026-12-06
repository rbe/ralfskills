---
id: H-2026-12-06-artifact-already-gone
title: The artifact cleanup goes on when an artifact is already gone
status: started
adrs: [R-96]
skills: [r-develop, r-review, r-record, r-github-pipeline, r-shell]
roadmap: []
proposals: []
---

# The artifact cleanup goes on when an artifact is already gone

## Plan

`r-plan` was not invoked. On 6 December 2026 the adoption report showed two CI runs that failed in `setup`: dashboard at 12:11 UTC and gh-sweep at 16:23 UTC. In both, `cleanup-actions-artifacts` deleted some artifacts and then got `gh: Not Found (HTTP 404)` on the next DELETE. The owner asked for a fix.

## Develop

`cleanup-actions-artifacts` in `sdlc.mk` of `r-github-pipeline` keeps the answer of each DELETE. If the answer holds `HTTP 404`, it prints that the artifact is already gone and goes on. Any other error prints the answer and stops the target, as before. [R-96](../requirements/github-pipeline.md#r-96) states the rule. `tests/test_artifact_cleanup.py` runs the target in host mode against a fake `gh`. Both tests failed on the old `sdlc.mk` and pass on the new one. `apm.yml` has the version 0.24.0 for the next tag, as [R-173](../requirements/collection.md#r-173) says. The orchestrator made the change, because it is 6 lines of Make.

## Review

`make gates` passed in Podman mode in a cloud session on 6 December 2026: editorconfig, format, lint, test with 325 tests, integration, and coverage. The change adds no listener, no secret, and no personal data. It changes only the answer to a failed DELETE, so it deletes no other artifact than before.

## Release

Not invoked yet.
