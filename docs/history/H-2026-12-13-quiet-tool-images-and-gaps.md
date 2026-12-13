---
id: H-2026-12-13-quiet-tool-images-and-gaps
title: Tool image builds in a log file, and the full report only on request
status: closed
adrs: [R-2026-12-13-apt, R-2026-12-13-jvt]
skills: [r-project-setup, r-github-pipeline, r-project-report, r-review, r-onboard, r-system-state-report]
roadmap: []
proposals: []
---

# Tool image builds in a log file, and the full report only on request

## Plan

`r-plan` was not invoked. On 13 December 2026 the owner saw Podman output locally, asked for the full report only on request, and chose `make project-gaps`.

## Develop

[R-2026-12-13-apt](../requirements/project-setup.md#r-2026-12-13-apt): the tool image build and `gh-image` write to `build/logs/`. They print one line on success and the log tail on failure.

[R-2026-12-13-jvt](../requirements/project-report.md#r-2026-12-13-jvt): `make project-gaps` writes only `build/project-gaps.md`, and the skills run it. `make project-report` runs only on the owner's request.

## Review

`make gates` passed in Podman in a cloud session on 13 December 2026.

## Release

The merge of the branch `claude/project-thread-bk3qy3` into `main` ships this slice.
