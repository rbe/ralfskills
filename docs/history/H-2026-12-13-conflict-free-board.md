---
id: H-2026-12-13-conflict-free-board
title: Parallel pull requests do not conflict in board files
status: closed
adrs: [R-13, R-2026-12-13-ns3, R-58, R-67]
skills: [r-develop, r-review, r-record, r-python]
roadmap: []
proposals: []
---

# Parallel pull requests do not conflict in board files

## Plan

`r-plan` was not invoked. The owner asked on 13 December 2026, after 15 of 16 merge conflicts were in `docs/ids.yaml`.

## Develop

`make id` writes no file. One file holds one roadmap row. Git holds no ADR index. `make board-migrate` moves the old board. GitHub ignored `merge=union` in ralfskills#123.

## Review

`make gates` passed in Podman with 511 tests. In gh-sweep, 2 branches from one base each added a roadmap file and an ADR. After the merge of #75, GitHub showed #76 as mergeable.

## Release

The merge of the branch `claude/project-thread-idswcu` into `main` ships this slice.
