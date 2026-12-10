---
id: H-2026-12-10-typecheck-in-lint
title: The TypeScript typecheck runs in make lint
status: started
adrs: [R-197]
skills: [r-develop, r-review, r-record, r-node]
roadmap: []
proposals: []
---

# The TypeScript typecheck runs in make lint

## Plan

`r-plan` was not invoked. On 10 December 2026 the owner asked to fix four divergences of adoption report v13. One of them had no owner in RalfSkills: finanzdesk and ernaehrung run `tsc --noEmit` inside `make test`, because `r-node` named no target for the typecheck.

## Develop

`node.mk` of `r-node` has `TYPECHECK_PROJECTS`, the tsconfig files that `tsc --noEmit` checks, with the default `tsconfig.json` when it exists, and the shell command `NODE_TYPECHECK`. `LINT_CMD` of `templates/Makefile.node` runs it after ESLint. `npm exec --no` stops npm from downloading a package named `tsc`. [R-197](../requirements/node.md#r-197) states the rule. `tests/test_typecheck.py` runs the command with a stand-in for `$(NODE)`. `SKILL.md` and `references/tooling.md` of `r-node` name the variables. `apm.yml` has the version 0.32.0.

## Review

`make gates` passed in Podman mode in a cloud session on 10 December 2026: editorconfig, format, lint, test with 432 tests, integration, and coverage. The change adds no listener, no secret, and no personal data. It runs no new command at build time, because `tsc` is a dev dependency of the project.

## Release

Not invoked yet.
