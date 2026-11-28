---
id: H-2026-11-28-deps-token
title: One token for private git dependencies
status: closed
adrs: [R-161]
skills: [r-record, r-develop, r-review]
roadmap: []
proposals: []
---

# One token for private git dependencies

## Plan

`r-plan` was not invoked. On 28 November 2026, `make setup` of finanzdesk failed on the machine of the owner and in CI with "ssh: not found". `@rbe/orgme-contract` and `@rbe/orgme-ui` come from private GitHub repositories, and the Node image has no ssh client. finanzdesk had its own token mechanism with the secret `ORGME_DEPS_TOKEN`. The owner asked for one mechanism that every project can use.

## Develop

`deps-token.mk` of `r-project-setup` defines `DEPS_REPOS`, `DEPS_TOKEN_ENV`, `DEPS_GIT_AUTH`, `DEPS_TOKEN_BUILD_ARGS`, and the setup step `deps-token`. `project.mk` includes it, so `sdlc.mk` has it too. `container.mk` adds `DEPS_TOKEN_BUILD_ARGS` to both `podman build` lines. `templates/ci.yml` sets `DEPS_TOKEN` from the secret `DEPS_TOKEN` for `make setup`, `make build`, and `make publish-container`. `references/makefile.md` has the `Containerfile` lines, and `references/workflow.md` names the steps. The new row is [R-161](../requirements/github-pipeline.md#r-161).

## Review

`TOOLS=host make gates` passed in the cloud session. 282 tests passed, and 2 of them are new. The test of [R-123](../requirements/github-pipeline.md#r-123) now reads the `make setup` step with its `env` block, and it still requires the `if` guard. Podman did not run, because the cloud session has none.

## Release

Ships with the merge of the pull request by the owner and a tag.
