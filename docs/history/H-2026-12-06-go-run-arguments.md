---
id: H-2026-12-06-go-run-arguments
title: The Go runner carries the network arguments
status: started
adrs: [R-174]
skills: [r-develop, r-review, r-record, r-go]
roadmap: []
proposals: []
---

# The Go runner carries the network arguments

## Plan

`r-plan` was not invoked. On 6 December 2026 the owner asked to fix the adoption report findings. `GO_RUN` in `go.mk` did not carry `PODMAN_NET_ARGS`. gh-sweep copied the whole `podman run` line to add `CGO_ENABLED=0`, so its Go commands also did not carry it.

## Develop

`go.mk` has the hook variable `GO_RUN_ARGS`. `$(GO_RUN)` carries `$(PODMAN_NET_ARGS)` and then `GO_RUN_ARGS`, before the image, as `$(NODE)` does. The `run` target of `templates/Makefile.golang` uses the same arguments. [R-174](../requirements/go.md#r-174) states the rule. `tests/test_run_arguments.py` checks the expanded variables with Make. `references/tooling.md` of `r-go` names the variable. `apm.yml` has the version 0.23.0 for the next tag, as [R-173](../requirements/collection.md#r-173) says. The orchestrator made the change, because it is 12 lines.

## Review

`make gates` passed in Podman mode in a cloud session on 6 December 2026: editorconfig, format, lint, test with 323 tests, integration, and coverage. The change adds no listener, no secret, and no personal data.

## Release

Not invoked yet.
