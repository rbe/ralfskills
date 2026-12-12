# RalfSkills rule enforcement review

Nov 27, 2026 · @Ralf

Scope: rbe/ralfskills release v0.8.1 (commit 3bb733a). This is a report. I changed no code.

## Verdict

The framework needs 4 small changes, not many new hooks. The git pre-push hook is the only check that works with any agent. Today it has 3 holes, and one flag bypasses it. CI cannot replace it, because the full artifact quota stops CI before the gates. Fix the pre-push hook first. For most other rules, the written rule and `r-review` are enough.

## How I know

- I read `rules.md`, the 120 requirement rows in `docs/requirements/` (119 in force, 1 planned), `hooks/`, `contract.mk`, `gates-stamp.sh`, `pre-push.sh`, `tree-hash.sh`, and the `ci.yml` template.
- I ran `gates-stamp.sh` and `pre-push.sh` in a temporary Git repository with two scenarios. The results are in the section "Holes in the pre-push hook".
- I listed `.git/hooks/` in the 8 product clones in this cloud container.
- The CI quota fact comes from project memory. I did not check a CI run today. I did not check branch protection on GitHub.

## How the rules are enforced today

| Mechanism | Rules it enforces | Works with any agent | When it runs |
| --- | --- | --- | --- |
| Claude Code guard hooks (R-124) | Stage only named files ([R-114](../requirements/release.md#r-114)). No inline Python script that writes a project file. | No, Claude Code only | Before each Bash command |
| Git pre-push hook with `build/gates.ok` (R-127) | Six gates passed after the last edit ([R-8](../requirements/develop.md#r-8), [R-57](../requirements/release.md#r-57)) | Yes | Before each push, but only if `make setup` ran |
| `make gates` | editorconfig, format, lint, tests, integration, diff coverage ([R-12](../requirements/project-setup.md#r-12)). `make test` also runs `check-docs` ([R-111](../requirements/project-setup.md#r-111)). | Yes | In `r-review` |
| Unit tests of the collection | Skill text names no model ([R-17](../requirements/collection.md#r-17)). Only `r-migrate-docs` names the old board ([R-21](../requirements/project-setup.md#r-21)). The staging rule stands only in `r-release` ([R-114](../requirements/release.md#r-114)). | Yes | `make test` in rbe/ralfskills |
| Make targets that check, but that no gate runs | `make ids` ([R-13](../requirements/record.md#r-13)), `make links-check` ([R-69](../requirements/record.md#r-69)), `make project-report` fails on a test with no id ([R-1](../requirements/record.md#r-1), [R-63](../requirements/project-report.md#r-63)), `make old-board`, `make check-tag` ([R-120](../requirements/github-pipeline.md#r-120)) | Yes | Only when an agent or the owner types them |
| CI (`ci.yml` template) | The same six gates. Manual publish ([R-121](../requirements/github-pipeline.md#r-121)) through the triggers. No CI for board-only pushes ([R-123](../requirements/github-pipeline.md#r-123)). | Yes | On push. Today the setup job fails at the artifact upload, so the gates often do not run. |
| Nothing | Make and Podman only ([R-75](../requirements/project-setup.md#r-75), [R-89](../requirements/project-setup.md#r-89)). No skip and no silent catch ([R-47](../requirements/develop.md#r-47)). No hand-edited index ([R-6](../requirements/record.md#r-6)). Short rows ([R-28](../requirements/record.md#r-28)). Host ports above 1024 ([R-115](../requirements/github-pipeline.md#r-115)). Make 3.81 ([R-44](../requirements/project-setup.md#r-44)). Commit message form. | Not applicable | `r-review` reads them |

## Holes in the pre-push hook

1. **The hook checks the files on disk, not the pushed commit.** I edited `src/a` and `src/b`, wrote the stamp, and committed only `src/a`. `pre-push.sh` passed. The tree of the pushed commit was `d895e22`, and the stamp was `2015900`. So a commit that no gate saw reaches `origin`. This case is common, because [R-114](../requirements/release.md#r-114) tells the agent to stage files by name.
2. **The hook refuses the close commit of `r-release`.** Step 9 of `r-release` commits the board after `r-record` closes the task. I wrote the stamp, then changed and committed `docs/history/H.md`. The stamp check failed. So each close push needs a second full gate run for a docs change, or `--no-verify`. I reproduced this in a temporary repository. I did not see it in a real repository.
3. **The hook is not installed in the clones.** None of the 8 product clones in this container has `.git/hooks/pre-push`. Only `make setup` installs it. I assume that each fresh clone has the same gap until someone runs `make setup`.
4. **One flag bypasses the hook.** `git push --no-verify` skips it. No guard hook of the collection refuses that flag. Auto mode refused it once in odisee26, but that was the platform, not the collection.

emailtodisk pins v0.8.0, so it has no stamp and no pre-push hook yet.

## Where enforcement is necessary

I enforce a rule only when both conditions hold: a breach is expensive or hard to undo after the push, and agents break the rule in practice.

| Rule | Cost of a breach | Do agents break it? | Decision |
| --- | --- | --- | --- |
| Gates passed on the pushed content (R-127, R-57) | High. CI does not catch it now, so a broken default branch stays broken. | Yes. That is why [R-127](../requirements/project-setup.md#r-127) exists. | Enforce. Fix the pre-push hook. |
| No secret or personal data in history (R-114, R-47) | Very high. A pushed secret stays in Git history. | Yes. The guard hook came from emailtodisk. | Keep the Claude Code hook. No new hook. |
| A test names an id (R-1, R-63) | Medium. The requirements map loses its tests. | I assume often, because the stop rule exists. | Enforce. The check exists, so it costs one line. |
| Ids and links are valid (R-13, R-69) | Medium. A reused id or a broken link misleads the next agent. | Yes, agents write ids in prose. | Enforce, with the same target. |
| A tag passes `make check-tag` (R-120) | High. A wrong version is published. | Rare. The owner pushes tags. | Enforce in the pre-push hook, because that script is changed anyway. |
| Make and Podman only (R-75) | Medium. A host run is not reproducible. | Yes, often in cloud sessions. | Do not enforce. A cloud session cannot run Podman, so a block stops all cloud work. `r-review` reads it. |
| No skip, no silent catch (R-47) | Medium. | Sometimes. | Do not add a hook. The linter of the language skill covers part of it. `r-review` checks the rest. |
| No hand-edited index (R-6), short rows (R-28), ports (R-115), Make 3.81 (R-44) | Low. `make toon` rewrites an index, and the other rules are visible in review. | Rarely. | Written rule is enough. |
| Inline Python writes a file | Medium. | Yes, in emailtodisk. | Keep the existing Claude Code hook. |
| Manual publish (R-121) | High. | Not applicable. The workflow triggers decide it. | Already enforced by `ci.yml`. |

## Proposed changes

Three changes are agent-agnostic (git hook or Make target, as [R-17](../requirements/collection.md#r-17) prefers). One is a Claude Code hook.

**P1. Check the pushed commit in the pre-push hook (git hook).** Git gives the hook one line per pushed ref on stdin. For each pushed branch, the hook compares the tree of the pushed commit with `build/gates.ok`. It also accepts the push when the pushed tree differs from the stamped tree only in board files. The board file list is the list of [R-123](../requirements/github-pipeline.md#r-123) (`docs/history/`, `docs/ROADMAP.md`, `docs/proposals/`). That list moves from `sdlc.mk` to `r-project-setup`, so both use one list. For a pushed `v*` tag, the hook runs `make check-tag TAG=<tag>`. A deleted ref passes. This closes holes 1 and 2 and enforces [R-120](../requirements/github-pipeline.md#r-120).

**P2. Install the hook from the gate targets (Make target).** `make gates` and `make test-changed` get `git-hooks` as a prerequisite, as `make setup` has now. The first gate run of any agent then installs the hook. This closes hole 3. A Claude Code `SessionStart` hook could do the same, but it works for Claude Code only.

**P3. One board check inside `make test` (Make target).** A new target `make board-check` runs `make ids`, `make links-check`, and the test-id check of `project_report.py`. `make test` gets it as a prerequisite, as it has `check-docs` now. This enforces [R-1](../requirements/record.md#r-1), [R-13](../requirements/record.md#r-13), [R-63](../requirements/project-report.md#r-63), and [R-69](../requirements/record.md#r-69) in the gates and in CI.

**P4. Refuse `--no-verify` from an agent (Claude Code hook).** A third guard script refuses `git push --no-verify` and `git commit --no-verify`. The owner can still use the flag in an own terminal. Without P4, P1 to P3 are one flag away from no effect.

Not proposed: a host-tool blocker (it breaks cloud sessions), a `SessionStart` hook, and a hook for each written rule.

## Open choice for the owner

A secret scanner, such as gitleaks in a container, could run in `make lint`. It would catch a secret that a named-file commit still contains. I did not include it, because it adds one image and false positives. Tell me if you want it as P5.
