# Releases

Each tag `vX.Y.Z` of this collection has a row. A release note `vX.Y.Z.md` in this folder says what changed and what a project changes when it takes the tag. The release pull request adds the note and the row of the new tag, as [R-204](../requirements/collection.md#r-204) and [R-205](../requirements/collection.md#r-205) say. A pull request of a change adds no note. `git rev-parse vX.Y.Z^{commit}` prints the commit of a tag. A note that covers several tags is named after their common prefix, such as `v0.26.md`. Tags before v0.10.0, and some later tags, have no note: the summary column then holds one line, and `git log` holds the rest.

| Tag | Date | Note | Summary |
| --- | --- | --- | --- |
| v0.39.0 | 2026-12-13 | [v0.39.0.md](v0.39.0.md) | See the note. |
| v0.38.0 | 2026-12-13 | [v0.38.0.md](v0.38.0.md) | See the note. |
| v0.37.0 | 2026-12-13 | [v0.37.0.md](v0.37.0.md) | See the note. |
| v0.36.0 | 2026-12-12 | [v0.36.0.md](v0.36.0.md) | See the note. |
| v0.35.1 | 2026-12-12 | [v0.35.1.md](v0.35.1.md) | See the note. |
| v0.35.0 | 2026-12-12 | [v0.35.0.md](v0.35.0.md) | See the note. |
| v0.34.0 | 2026-12-11 | [v0.34.0.md](v0.34.0.md) | See the note. |
| v0.33.2 | 2026-12-11 |  | `make install` finds its launcher template after any later include. `TOOL_IMAGE_CONTEXT`, `TOOL_IMAGE_INPUTS`, and `make tool-image-sum` ([R-193](../requirements/github-pipeline.md#r-193), [R-199](../requirements/project-setup.md#r-199), [R-201](../requirements/github-pipeline.md#r-201)). |
| v0.33.1 | 2026-12-11 |  | `release-dispatch` drops carriage returns from `DISPATCH_REPOS`. |
| v0.33.0 | 2026-12-11 | [v0.33.0.md](v0.33.0.md) | See the note. |
| v0.32.0 | 2026-12-10 | [v0.32.0.md](v0.32.0.md) | See the note. |
| v0.31.1 | 2026-12-09 | [v0.31.md](v0.31.md) | See the note. |
| v0.31.0 | 2026-12-09 | [v0.31.md](v0.31.md) | See the note. |
| v0.30.0 | 2026-12-08 |  | The CI of the collection starts `skills-update` in the projects when it creates a tag ([R-188](../requirements/collection.md#r-188)). |
| v0.29.0 | 2026-12-07 |  | `make gh-token` reads the GitHub token from the keyring of the host, and `$(GH_TOKEN_FROM_KEYRING)` passes it as `GH_TOKEN` ([R-187](../requirements/github-pipeline.md#r-187)). |
| v0.28.0 | 2026-12-07 |  | `$(TOOL_RUN)` runs a tool that no language skill covers ([R-186](../requirements/project-setup.md#r-186)). `COVERAGE_CMD` of the Gradle template runs `jacoco_summary.py` (R-157). |
| v0.27.0 | 2026-12-07 | [v0.27.0.md](v0.27.0.md) | See the note. |
| v0.26.4 | 2026-12-07 |  | The README and `r-github-pipeline` describe workflow-sync, SKILLS_TOKEN, and CHECKS_TOKEN. |
| v0.26.3 | 2026-12-07 | [v0.26.md](v0.26.md) | See the note. |
| v0.26.2 | 2026-12-07 | [v0.26.md](v0.26.md) | See the note. |
| v0.26.1 | 2026-12-07 | [v0.26.md](v0.26.md) | See the note. |
| v0.26.0 | 2026-12-07 | [v0.26.md](v0.26.md) | See the note. |
| v0.25.0 | 2026-12-06 | [v0.25.0.md](v0.25.0.md) | See the note. |
| v0.24.0 | 2026-12-06 |  | The cleanup of Actions artifacts no longer fails with HTTP 404 ([R-96](../requirements/github-pipeline.md#r-96)). |
| v0.23.0 | 2026-12-06 | [v0.23.0.md](v0.23.0.md) | See the note. |
| v0.22.0 | 2026-12-06 |  | APM 0.39.4, and the root `apm.yml` version ([R-173](../requirements/collection.md#r-173)). |
| v0.21.0 | 2026-12-06 | [v0.21.0.md](v0.21.0.md) | See the note. |
| v0.20.0 | 2026-12-06 | [v0.20.0.md](v0.20.0.md) | See the note. |
| v0.19.0 | 2026-12-05 | [v0.20.0.md](v0.20.0.md) | Hook variables such as `NODE_RUN_ARGS` and `GRADLE_RUN_ARGS`. |
| v0.18.0 | 2026-12-05 | [v0.20.0.md](v0.20.0.md) | Committed TOON indexes and `make toon-check` ([R-6](../requirements/record.md#r-6)). A Makefile template for a shell project ([R-163](../requirements/shell.md#r-163), R-164). |
| v0.17.0 | 2026-11-29 | [v0.20.0.md](v0.20.0.md) | `r-system-state-report` saves its report in `docs/reports/` ([R-74](../requirements/system-state-report.md#r-74)). |
| v0.16.0 | 2026-11-29 | [v0.16.0.md](v0.16.0.md) | See the note. |
| v0.15.0 | 2026-11-28 | [v0.15.0.md](v0.15.0.md) | See the note. |
| v0.14.0 | 2026-11-28 |  | One token `DEPS_TOKEN` for private git dependencies ([R-161](../requirements/github-pipeline.md#r-161)). |
| v0.13.0 | 2026-11-28 | [v0.13.0.md](v0.13.0.md) | See the note. |
| v0.12.0 | 2026-11-28 | [v0.12.0.md](v0.12.0.md) | See the note. |
| v0.11.0 | 2026-11-28 |  | The Gradle cache of the workflow, one cache for each project. |
| v0.10.0 | 2026-11-27 | [v0.10.0.md](v0.10.0.md) | See the note. |
| v0.9.0 | 2026-11-27 |  | No notes. See `git log` of the tag. |
| v0.8.1 | 2026-11-27 |  | No notes. See `git log` of the tag. |
| v0.8.0 | 2026-11-27 |  | No notes. See `git log` of the tag. |
| v0.7.1 | 2026-11-26 |  | No notes. See `git log` of the tag. |
| v0.7.0 | 2026-11-26 |  | No notes. See `git log` of the tag. |
| v0.6.2 | 2026-11-26 |  | No notes. See `git log` of the tag. |
| v0.6.1 | 2026-11-26 |  | No notes. See `git log` of the tag. |
| v0.6.0 | 2026-11-26 |  | No notes. See `git log` of the tag. |
| v0.5.0 | 2026-11-26 |  | No notes. See `git log` of the tag. |
| v0.4.0 | 2026-11-26 |  | No notes. See `git log` of the tag. |
| v0.3.0 | 2026-11-25 |  | No notes. See `git log` of the tag. |
| v0.2.0 | 2026-11-25 |  | No notes. See `git log` of the tag. |
| v0.1.0 | 2026-11-21 |  | No notes. See `git log` of the tag. |
