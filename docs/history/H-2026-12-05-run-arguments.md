---
id: H-2026-12-05-run-arguments
title: Hook variables for extra runner arguments
status: started
adrs: [R-165, R-166, R-167, R-122]
skills: [r-develop, r-record, r-project-setup, r-node, r-python, r-jvm]
roadmap: []
proposals: []
---

# Hook variables for extra runner arguments

## Plan

`r-plan` was not invoked. On 5 December 2026 the owner asked that a project sets only its extra arguments and keeps the RalfSkills runner. Before this slice, finanzdesk, dashboard, ernaehrung, emailtodisk, reelbox, odisee26, and erechnung copied whole `podman run` lines. A copy leaves host mode, `PODMAN_NET_ARGS`, and later fixes of the runner behind.

## Develop

`node.mk` has `NODE_RUN_ARGS`, `NODE_WORKDIR`, and `NODE_USER`, and `$(NODE)` carries `$(PODMAN_NET_ARGS)`. `podman-python.mk` has `PYTHON_RUN_ARGS`. `jvm.mk` has `GRADLE_RUN_ARGS`. Each hook sits at the end of the arguments, before the image, so a later `-e` or `-w` replaces an earlier one. In host mode a `NODE_WORKDIR` below `/work` makes `$(NODE)` change into the same folder below the project root. An empty `NODE_USER` runs the image default user and leaves out `--userns=keep-id`. The new rows are [R-165](../requirements/node.md#r-165), [R-166](../requirements/project-setup.md#r-166), and [R-167](../requirements/jvm.md#r-167). `tests/test_run_arguments.py` checks the expanded variables with Make, and the host-mode folder change by running `pwd`. The references of the four skills list the variables.

## Review

Not invoked yet.

## Release

Not invoked yet.
