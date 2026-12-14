---
id: H-2026-12-14-stable-tool-image-tag
title: A version bump keeps the tool image tag, and a build removes old tool images
status: closed
adrs: [R-2026-12-14-2n4, R-199]
skills: [r-project-setup, r-record]
roadmap: []
proposals: []
---

# A version bump keeps the tool image tag, and a build removes old tool images

## Plan

`r-plan` was not invoked. On 14 December 2026 the owner found three `emailtodisk-tools` images within 24 hours. emailtodisk commits `2e4d2bd` and `0cf9195` changed only the project version in `pyproject.toml` and `uv.lock`, and each gave a new checksum.

## Develop

[R-2026-12-14-2n4](../requirements/project-setup.md#r-2026-12-14-2n4): `tool-image.mk` leaves out the lines of `TOOL_IMAGE_INPUTS` that match `TOOL_IMAGE_SUM_IGNORE`, default `^version *=`. After a build or load, `TOOL_IMAGE_ENSURE` removes the other tags of `TOOL_IMAGE_REPO`. `make tool-image-prune` does the same by hand. With the new file, emailtodisk at `2e4d2bd` and at `0cf9195` gives the same checksum, 1240477424.

## Review

`make gates` passed in Podman in a cloud session on 14 December 2026. The new tests use a stand-in `podman`.

## Release

The merge of the branch `claude/project-thread-t2857o` into `main` ships this slice.
