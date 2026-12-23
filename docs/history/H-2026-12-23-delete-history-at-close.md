---
id: H-2026-12-23-delete-history-at-close
title: The close of a task deletes its history file
adrs: [R-58, R-99, R-26, R-77, R-57, R-2026-12-23-2ak]
skills: [r-develop, r-record, r-github-pipeline, r-python, r-shell, r-review]
roadmap: []
proposals: []
---

# The close of a task deletes its history file

## Plan

The owner chose on 23 December 2026 that the close of a task deletes the history file. A review of ten projects found 244 history files. No stage reads a closed one again.

- `make pull-request` puts the text of the history file into the description of the pull request. Git keeps the file too.
- The README or the manual describes the system as it is, and the same change updates it.
- Declined: merge the history into the README, because a manual says what the system does now, and not how it got there.
- Declined: delete a history file only when its rule has a test, because a test does not hold the reason of a choice. A reason that must stay known goes into the rule.

## Develop

- `history-close` deletes the history file, its roadmap rows, and its proposals. It stops when a board file is not committed, or when another document names the history file. The status, the Release section, and the limit of 150 words are gone.
- `history-text.sh` is new. It prints the text of each history file that the branch wrote and closed. `make pull-request` adds that text to the description, also when the pull request is already open. It takes the title from the history file when `TITLE` is empty.
- `r-develop` updates the README or the manual, and `r-review` checks it ([R-2026-12-23-2ak](../requirements/develop.md#r-2026-12-23-2ak)).
- `r-board-merge-report` and `r-board-merge` no longer handle history files.
- A project that still holds closed history files keeps them until it deletes them. `make pull-request` does not copy their text.

## Review

`make gates` passed with `TOOLS=host` in a cloud session, without Podman and without macOS.

An independent review found 8 defects, and all are fixed. The two worst: a delete that was not committed lost the text without a message, and a second history file with the same id was not added to the description. Each has a test.

security: no listener and no secret. privacy: no personal data. ux-ui-design: no screen. api-design: `make history-close` and `make pull-request` keep their names and parameters. observability: each stop names the file and the next step. performance: one `git log` for each run.

Not run: `make pull-request` against GitHub before this pull request.
