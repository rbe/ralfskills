---
id: H-2026-12-12-make-output-in-logs
title: Output of a Make target in a log file
status: started
adrs: [R-205, R-127]
skills: [r-develop, r-review, r-record, r-shell]
roadmap: []
proposals: []
---

# Output of a Make target in a log file

## Plan

`r-plan` was not invoked. The token cost report of 12 December 2026 (`docs/reports/token-cost-2026-12-12.md`) measured up to 168,935 tokens of output for one `make setup`. On 12 December 2026 the owner chose, on a decision card, that every target an agent runs writes its output to a file in `build/`, so the agent sees a short result and greps the file for details.

## Develop

`contract.mk` has `LOG_RUN` and `LOG_RUN_STATUS`. `setup`, `build`, `test`, `editorconfig`, `format`, `format-fix`, `lint`, `integration`, and `coverage` run their real recipe, the internal target `_contract-<target>`, through `LOG_RUN`. `test-changed.mk` does the same for `test-changed`. All output goes to `build/logs/<target>.log`. With `LOG_QUIET=1`, the default when `CI` is unset, the terminal shows one line on a pass and the last `LOG_TAIL` lines on a failure. In CI the output also goes to the terminal. `SDLC_LOG` of `sdlc.mk` now uses `LOG_RUN_STATUS`, so a project that calls it inside `SETUP_CMD` writes to the log of `setup` and not to the same file twice. `SDLC_LOG` called `$${MAKE}`, which the shell does not have, so it now calls `$(THIS_MAKE)`. `project-report` keeps its recipe, because it already writes its result to `build/project-report.md` and prints only its command lines.

## Review

Not invoked yet.

## Release

Not invoked yet.
