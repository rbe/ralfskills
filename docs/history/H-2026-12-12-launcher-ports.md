---
id: H-2026-12-12-launcher-ports
title: Launcher under bash 3.2, one port table, and only the local tag
status: started
adrs: [R-115, R-198, R-201, R-203]
skills: [r-develop, r-github-pipeline, r-shell, r-record]
roadmap: []
proposals: []
---

# Launcher under bash 3.2, one port table, and only the local tag

## Plan

`r-plan` was not invoked. On 12 December 2026 the owner agreed to the proposals P2 to P7 of the report "GHCR publishing and launchers" of 11 December 2026.

## Develop

- [R-203](../requirements/github-pipeline.md#r-203): `image-ci` runs `launcher-check`, which runs the launcher with bash 3.2 in POSIX mode. The emailtodisk launcher failed on macOS with "syntax error near unexpected token `newline'" because of a `case` inside `$( )`. `r-shell` names the `(pattern)` form.
- [R-201](../requirements/github-pipeline.md#r-201): the launcher file and its container name use `IMAGE_NAME`, the lower-case name. A server launcher names its container `IMAGE_NAME-launcher`, and a command-line launcher sets no name. Without an image the launcher says to run `make image` and stops.
- [R-115](../requirements/github-pipeline.md#r-115): `PORT` defaults to 8443, `HOST_PORT` has no default, and `references/ports.md` gives each project its host port from 8444.
- [R-198](../requirements/github-pipeline.md#r-198): `LOCAL_VERSION` is gone. A local build has only the tag `:local`.

## Review

Not invoked yet.

## Release

Not invoked yet.
