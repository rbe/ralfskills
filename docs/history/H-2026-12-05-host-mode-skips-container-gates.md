---
id: H-2026-12-05-host-mode-skips-container-gates
title: Host mode skips the gates that start containers
status: closed
adrs: [R-127]
skills: [r-record, r-develop, r-review]
roadmap: []
proposals: []
---

# Host mode skips the gates that start containers

## Plan

`r-plan` was not invoked. In odisee26, `make integration` runs `make test-java`, and its tests start containers. A cloud session without Podman could not pass `make gates`, so the pre-push hook refused every odisee26 push. On 5 December 2026 the owner chose that host mode skips such a gate and leaves it to CI.

## Develop

`contract.mk` has the variable `CONTAINER_GATES`. `make gates` runs each gate through `GATE_RUN`. With `TOOLS=host`, `GATE_RUN` skips a gate that `CONTAINER_GATES` names, prints that CI runs it, and adds its name to `build/gates.skipped`. Without host mode, every gate runs as before. `r-review` writes a skipped gate as not run. A new test of [R-127](../requirements/project-setup.md#r-127) runs `make -n gates` with and without `TOOLS=host`. It failed on the old `contract.mk` and passes on the new one.

## Review

`TOOLS=host make gates` passed in the cloud session.

## Release

Ships with the merge of the pull request by the owner and a tag.
