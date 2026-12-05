---
id: H-2026-12-03-committed-toon-indexes
title: Git holds the TOON indexes
status: started
adrs: [R-6]
skills: [r-record, r-develop, r-review]
roadmap: []
proposals: []
---

# Git holds the TOON indexes

## Plan

`r-plan` was not invoked. On 3 December 2026, an audit of the 8 projects showed that each `.gitignore` ignores `docs/adr/index.toon` and `docs/skill-index.toon`. The owner said that the indexes must be there in every environment, because they make the choice of ADRs, rules, and skills cheaper. An ignored index exists only where someone ran `make toon`.

## Develop

`toon.py check` renders each index and compares it with the file on disk. It writes nothing and names each index that is missing or differs. `make toon-check` runs it, and `board-check` depends on it, so `make test` fails on an old index. `adr_index.py`, `skill_index.py`, and `requirements_index.py` each return the path and the text of their index, so `make toon` and the check share one renderer. The `.gitignore` template of `r-github-pipeline`, step 5 of `r-project-setup`, the general rules, `references/indexes.md`, and [R-6](../requirements/record.md#r-6) now say that Git holds the indexes. This collection commits `docs/requirements-index.toon` and `docs/skill-index.toon`. Three new tests of [R-6](../requirements/record.md#r-6) cover a matching index, a missing or old index, and a check that writes no file.

## Review

`TOOLS=host make gates` passed in the cloud session: editorconfig, format, lint, 290 tests, integration, and coverage. The cloud session had no Podman, because archive.ubuntu.com answered 504. `make toon-check` passed on the committed indexes of this collection. The rules sentence about the indexes is short, because `rules.md` has a limit of 870 words.

## Release

Not invoked yet.
