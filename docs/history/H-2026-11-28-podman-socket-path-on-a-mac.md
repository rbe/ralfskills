---
id: H-2026-11-28-podman-socket-path-on-a-mac
title: The Podman socket is a path on a Mac
status: closed
adrs: [R-116]
skills: [r-record, r-develop, r-review]
roadmap: []
proposals: []
---

# The Podman socket is a path on a Mac

## Plan

`r-plan` was not invoked. On 28 November 2026, `make integration` of odisee26 stopped on a Mac with `invalid option type "/run/podman/podman.sock"`. The Podman client on that Mac wrote the socket path with the prefix `unix://`.

## Develop

`PODMAN_SOCKET` in `jvm.mk` removes the prefix `unix://` with `sed`. A new test of [R-116](../requirements/jvm.md#r-116) runs `jvm.mk` with a stub `podman` that writes a URL. The test failed on the old `jvm.mk` and passes on the new one.

## Review

`TOOLS=host make gates` passed in the cloud session.

## Release

Ships with the merge of the pull request by the owner and a tag.
