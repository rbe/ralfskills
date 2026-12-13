---
id: H-2026-12-13-conflict-free-board
title: Parallel pull requests do not conflict in board files
status: started
adrs: [R-13, R-2026-12-13-ns3, R-58, R-67]
skills: [r-develop, r-review, r-record, r-python]
roadmap: []
proposals: []
---

# Parallel pull requests do not conflict in board files

## Plan

`r-plan` was not invoked. On 13 December 2026 the owner reported 15 of 16 merge conflicts in `docs/ids.yaml`, and asked for ids without a shared counter, one file for each roadmap row, a migration, and a check of merge drivers.

## Develop

`make id` prints the kind, the day, and 3 random signs, and writes no file. `docs/roadmap/<id>.md` holds one roadmap row. `make board-migrate` moves `docs/ROADMAP.md` and deletes `docs/ids.yaml`. A test merges 2 Git branches that each add a roadmap file and an ADR. A draft pull request showed that GitHub ignores `merge=union`.

## Review

Not invoked yet.

## Release

Not invoked yet.
