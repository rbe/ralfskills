# Simplification review: verification

Nov 27, 2026 · @Ralf

I checked the 17 findings of the [RalfSkills simplification review](https://claude.ai/artifact/EJ9kKXDhojX4mJ7fz27qrC) on the default branches. ralfskills is at `4c028a8` (tag `v0.8.0`). The 7 projects are at their merge commits of 2026-11-27. "Read" means I opened the file or counted. "Ran" means I ran the command. I changed no code.

## Result

15 of 17 findings are done. Finding 5 is only partly done. Finding 10 has one file left. odisee26 `master` fails `make test`: 2 of 264 tests fail. This is a new defect from odisee26 PR #67.

## The 17 findings

| # | Finding | State | Evidence |
| --- | --- | --- | --- |
| 1 | Rules stand twice (rows and skills) | Done | [R-28](../requirements/record.md#r-28) in `docs/requirements/record.md:24` now says a row holds intent and reason only (commit `8443607`). Rows have 9,855 words, before 19,278. [R-77](../requirements/board-merge-report.md#r-77) has 75 words. Read. |
| 2 | 861 words copied into 8 CLAUDE.md | Done in 7 repos | Each CLAUDE.md has one line `@.claude/skills/r-project-setup/rules.md` (gh-sweep:17, finanzdesk:58, dashboard:35, reelbox:13, odisee26:17, erechnung:15, ernaehrung:24) and no `<general_rules>` copy. Read. Open: emailtodisk still has the copy, because it is pinned to v0.6.1. |
| 3 | "Shared rules" in 7 pipeline-rules.md | Done | The template has 121 words. No repo copy has "Shared rules" or "everywhere or nowhere". Read. |
| 4 | Unshipped Node binary | Done | Commits `c05a9d0` (dashboard), `de4a1df` (ernaehrung), `0d45dbc` (finanzdesk). No binary script is left. Read. |
| 5 | Second governance system in finanzdesk | Partly done | Commit `373d39e` removed agent-sync and `.claude/generated/`. Still there: `scripts/check-skills.mjs` (939 lines), `scripts/check-docs.mjs` (739 lines), 3 schemas in `.claude/schemas/`, and the own chain of `make verify` (`Makefile:200`). Read. |
| 6 | sdlc.mk repeats the includes | Done | `skills/r-github-pipeline/sdlc.mk:85` includes `project.mk` once. Read. |
| 7 | `git add -N .` in the change diff | Done | No Makefile or template has it. `CHANGE_DIFF` is in `tools.mk:43`. `test_project_report.py:1999` fails if it comes back. Read. |
| 8 | Three CI templates, broken comment | Done | One `templates/ci.yml` with optional blocks. The three old files are gone. Read. |
| 9 | Two Makefile.node and Makefile.gradle | Done | `r-github-pipeline/templates/` has only `Makefile.image`. `publish-github` is at `Makefile.image:145`. Read. |
| 10 | Long history files | Done but one | 62 of 63 ralfskills files and 5 of 5 gh-sweep files have at most 150 words below the frontmatter. Open: `docs/history/H-2026-11-27-simplify-remaining.md` has 220 words and the status `started`. Read. |
| 11 | Four upgrade skills | Done | `references/upgrade.md` exists in r-go, r-jvm, r-node, r-python. No `r-upgrade-*` skill or CLAUDE.md name is left. Read. |
| 12 | Skill list in three places | Done | The README section "Skills" links `skills/` and has no list. Read. |
| 13 | check-docs needs r-github-pipeline | Done in RalfSkills | `check_docs.py:25` and `uninstalled_targets` skip targets of skills that are not installed. Read. Open: emailtodisk still installs r-github-pipeline (your answer Q10 A). |
| 14 | reelbox one-time script | Done | `reelbox/scripts/` is gone. `tests/test_reelbox.sh:952` fails if it comes back. Read. |
| 15 | odisee26 Brewfile and comment | Done | Commit `4f11105` deleted the Brewfile. New: `odisee26/Makefile:79` says host targets "install OpenJDK 21 when java is not 21". I found no code that does this. Inferred: a stale comment. |
| 16 | odisee26 own multi-arch image | Done, with a defect | `container.mk:59` sets `PLATFORMS ?= linux/amd64,linux/arm64`. odisee26 no longer sets `CONTAINER_MK`. Read. The odisee26 tests were not updated (see Gates). |
| 17 | Diverging Node scripts | Done | One renderer `skills/r-project-setup/scripts/render_docs.py`, called from `contract.mk:137`. dashboard, ernaehrung, finanzdesk, erechnung have no renderer and no `workflows.test.mjs`. Read. |

## Gates

| Repo | Result | How I know |
| --- | --- | --- |
| ralfskills | editorconfig, format, lint, test pass (246 tests) | Ran in the cloud container. |
| gh-sweep | All six gates pass | CI run 20 on the merge commit. |
| dashboard | All six gates pass | CI run 79 on the merge commit. |
| reelbox | lint and test pass (130 Python tests and the shell tests) | Ran. CI ran no gate: the artifact upload of setup failed on the quota. |
| ernaehrung | lint and test pass (10 test files) | Ran. CI ran no gate, same quota reason. |
| finanzdesk | lint and test pass (65 test files) | Ran. CI ran no gate, same quota reason. |
| odisee26 | **test fails: 2 of 264** | CI run 25. `BuildPipelineTest.groovy:162` expects `linux/amd64` and `linux/arm64` in `docs/pipeline-rules.md`, which has neither. `MakefileHelpTest.groovy:90` lists 64 targets, but `make help` shows 65: `multiarch-host` is new from `container.mk`. I read both and ran `make help`. |
| erechnung | Not run | CI ran no gate (quota). In the cloud, Maven Central answered HTTP 429. |

Not run anywhere: an image build and a two-platform publish. For reelbox, ernaehrung and finanzdesk I ran only lint and test, not editorconfig, format, integration and coverage.

## Other open items

1. odisee26 `make test` fails on `master` (above). The fix is two test updates in odisee26. Not done; report only.
2. ralfskills history file `H-2026-11-27-simplify-remaining.md` is not closed (220 words, status `started`).
3. finanzdesk keeps `check-skills.mjs`, `check-docs.mjs`, the schemas and `make verify` (finding 5).
4. emailtodisk is on RalfSkills v0.6.1. It keeps the rules copy and r-github-pipeline (findings 2 and 13).
5. erechnung runs Gradle on the host JDK (`Makefile:30`, `GRADLE ?= ./gradlew`). `docs/pipeline-rules.md:25` records it as a divergence. It conflicts with the general rule that Make runs every tool in Podman.
6. odisee26 `Makefile:79` stale comment about OpenJDK 21 on the host.
7. [R-108](../requirements/collection.md#r-108), plugin `r`: status `planned` (`docs/requirements/collection.md:20`).
8. APM 0.39.0 move: `tools.mk:62` still pins `APM_VERSION ?= 0.36.1`.
9. gh-sweep `auth` and `token` still call host `gh` (`Makefile:142-147`).
10. odisee26 `make wrapper` runs `gradle` in `GRADLE_IMAGE`, and `gradle/Containerfile` installs no Gradle. Read, not run.
11. The first two-platform image publish is unproven.

## Rule: does the agent run lint, tests and checks after development?

Yes, the rule exists. No hook enforces it.

- `skills/r-project-setup/rules.md:29`: "A change is done when `make lint` and `make test` passed after the last edit. Report a gate that did not run as not run, and why." Every CLAUDE.md imports this file.
- [R-8](../requirements/develop.md#r-8) "Lint and test before done", `docs/requirements/develop.md:10`, status in force.
- `r-develop/SKILL.md:31` step 9: run `make lint` and `make test`, stop when either fails. Step 8 runs `make coverage` and `make test-changed`.
- `r-review/SKILL.md:15` runs the same two targets again. `r-release/SKILL.md:16` ([R-57](../requirements/release.md#r-57)) stops when the history file does not report both as passed.
- The guard hooks ([R-124](../requirements/collection.md#r-124), `hooks/r-guards.json`) block only `git add` without a path and inline Python file writes. No hook checks that the gates ran.

The rule names `make lint` and `make test` only. The other four gates (editorconfig, format, integration, coverage) run in CI and in `r-review`, not at the end of `r-develop`. A hook that blocks the end of a turn until the gates pass is possible in Claude Code. It would conflict with [R-17](../requirements/collection.md#r-17) (agent-agnostic skills) and would run slow suites on each stop. I recommend no new rule. If you want the six gates at the end of development, the change is one sentence in `rules.md:29`.
