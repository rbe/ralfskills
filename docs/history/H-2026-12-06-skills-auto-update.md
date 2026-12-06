---
id: H-2026-12-06-skills-auto-update
title: Projects follow the newest RalfSkills tag by themselves
status: started
adrs: [R-175, R-176, R-177, R-178, R-179, R-180, R-181, R-182, R-173, R-57]
skills: [r-develop, r-review, r-record, r-github-pipeline, r-project-setup, r-node, r-shell]
roadmap: []
proposals: []
---

# Projects follow the newest RalfSkills tag by themselves

## Plan

`r-plan` was not invoked. On 6 December 2026 the owner asked that the ten project repositories stay on the newest RalfSkills tag without a person, and that code which the projects repeat move into this collection. The ten repositories are gh-sweep, finanzdesk, emailtodisk, dashboard, reelbox, odisee26, erechnung, ernaehrung, cloudsync, and orgme-contract. The orchestrator wrote the brief, and one agent made the change. The agent read the projects and changed none of them.

Decisions of the brief:

- A failed update pull request waits for a human. The repository variable `SKILLS_AUTO_MERGE` set to `false` stops every merge.
- A merge or a push with the token of the workflow starts no push run, so the target starts `ci.yml` with a `workflow_dispatch` of the job `report`.
- The collection tags its own version after a merge to `main`, so the owner no longer tags by hand.
- Host ports of `make run` stay above 1024, as [R-115](../requirements/github-pipeline.md#r-115) says.

## Develop

`make skills-bump` in `skills.mk` of `r-project-setup` moves the `ref` of `rbe/ralfskills` to the newest tag and runs `apm install --force`. `make skills-update-ci` in `sdlc.mk` of `r-github-pipeline` merges or opens the update pull request. `ci.yml` of the template has a nightly schedule, the job `skills-update`, and its own concurrency group for a scheduled run. The template also has optional Docs blocks and Deps blocks. The Deps blocks upload the directory `build/deps/`, where the Node blocks uploaded the file `node_modules.tar`. `container.mk` has the HTTP smoke check, `run`, and `stop`. `node.mk` has the Vitest default of `TEST_CHANGED_CMD`, and `test-changed.mk` reads that variable when the recipe runs, so the default works after `sdlc.mk`. The root `Makefile` has `release-tag`, and the collection has its own `.github/workflows/ci.yml`. Rows [R-175](../requirements/github-pipeline.md#r-175) to [R-182](../requirements/collection.md#r-182) state the rules. `apm.yml` has the version 0.25.0 for the next tag, as [R-173](../requirements/collection.md#r-173) says. Six new test files in `tests/` run the targets against a fake `gh`, a fake APM, and local git repositories.

## Review

`make gates` passed in Podman mode in a cloud session on 6 December 2026: editorconfig, format, lint, test with 365 tests, integration, and coverage. Six existing tests of `test_project_report.py` checked the old place of the smoke check, of `run`, and of the check count in `pull-request-merge`. The agent updated them to the new place and weakened none. The change adds no listener and no secret. The workflow of the collection pushes a tag with the token of the workflow and holds `contents: write` in that one job only.

The agent did not run a workflow on GitHub, so the nightly job, the merge, the dispatches, and the tag push are tested against a fake `gh` and local git remotes only. The agent did not change any project repository. The ten projects still hold their own copies of the smoke check, `run`, `stop`, the docs job, and the Vitest command until each one is migrated.

## Release

Not invoked yet.
