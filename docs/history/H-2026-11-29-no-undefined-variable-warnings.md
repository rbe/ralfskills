---
id: H-2026-11-29-no-undefined-variable-warnings
title: Make shows no undefined-variable warning
status: closed
adrs: [R-71]
skills: [r-record, r-develop, r-review]
roadmap: []
proposals: []
---

# Make shows no undefined-variable warning

## Plan

`r-plan` was not invoked. On 29 November 2026, `make gates` of finanzdesk printed `Makefile:85: warning: undefined variable 'TOOLS'`. The owner said that the warning makes users try to set the variable. The finanzdesk Makefile sets `--warn-undefined-variables`.

## Develop

Each parse-time conditional of the `.mk` files now reads its variable with `$(value ...)`. These are the `TOOLS` tests of 7 files and the command variable tests of `contract.mk`, `test-changed.mk`, `report.mk`, and `deps-token.mk`. `$(value ...)` does not expand the variable, so a command variable that names a variable of a later file gives no warning. `references/makefile.md` tells a project to test `$(value TOOLS)` before the includes. A new test of [R-71](../requirements/project-setup.md#r-71) runs `make --warn-undefined-variables -n help` on a project with these lines, with and without `TOOLS=host`. The test failed on the old files and passes on the new ones.

## Review

`TOOLS=host make gates` passed in the cloud session.

## Release

Ships with the merge of the pull request by the owner and a tag.
