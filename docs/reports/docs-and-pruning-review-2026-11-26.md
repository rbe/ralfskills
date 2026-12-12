# RalfSkills review: docs, pruning, lessons from other repos

Nov 26, 2026 · @Ralf

## Short answers

You asked three questions about RalfSkills at tag v0.3.0 (commit `2c28e37`). This is a report only. I changed no file.

1. **Docs and diagrams.** The repository has no diagram. The two diagram artifacts, ralfskills Map and ralfskills Board Map, were correct for v0.3.0 except for their version lines, which I updated. Four doc points are outdated or missing: the host port rule, the Gradle rule for targets that start containers, the APM version in the README, and the default `SDLC_CI` list. Details are in section 1.
2. **Pruning after implementation.** RalfSkills has no automatic step. Close mode of `record` keeps the full history file and the `done` proposal. Only `board-merge-report` and `board-merge` prune, and only when you ask. I propose a compact step at close. Details are in section 2.
3. **Lessons from other repos.** OrgMe in `finanzdesk` has 9 non-domain rules that RalfSkills lacks. The best three are the stage routing table, the drift checks for paths and links, and the test rule "a fix gets a test that fails without the fix". Five repos also repeat the same 4 pipeline divergences, which belong in `github-pipeline`. Details are in section 3.

## 1. Outdated docs and diagrams

The RalfSkills repository holds no diagram. I searched all `.md`, `.mk` and `.py` files for Mermaid blocks and the word "diagram". The history file `docs/history/H-2026-11-25-readme-migration-facts.md` already says this. The two RalfSkills diagrams are artifacts outside the repository. I checked both against v0.3.0 on 2026-11-26 and republished them. Agents do not need a diagram inside the repository, because it costs tokens and adds no rule. A diagram inside `README.md` would help a human reader only.

| Diagram | What I found | What I changed |
| --- | --- | --- |
| [ralfskills Map](https://claude.ai/artifact/ELRbgKwmF5X8A6dnRMGu8b) | It matches v0.3.0. It already states the POSIX read-only rule. It had no version line. | Added the line "This page shows the version v0.3.0 (commit 2c28e37)". |
| [ralfskills Board Map](https://claude.ai/artifact/Ed1oGvN4PPHR7QNep3gvoW) | It said "model of the version v0.2.0". Between v0.2.0 and v0.3.0 only `README.md` changed, so the model is still correct. Step 6 did not say what happens to the proposal and the history text at close. | Version line set to v0.3.0. Step 6 now says the proposal gets `done`, both files keep their full text, and only `board-merge` deletes a closed history file. |

After each RalfSkills pull request from the last section merges, I update both diagrams. The port rule and the compact step are proposals, so the diagrams do not show them yet.

The v0.3.0 rule "a typed POSIX `sh` tool may only shorten or search output" is consistent. It stands in `README.md`, `skills/project-setup/templates/CLAUDE.md`, `skills/project-setup/SKILL.md`, `skills/shell/SKILL.md` and the requirement files. I read these files.

| What is outdated or missing | Where in RalfSkills | What holds now in your projects | Proposed change |
| --- | --- | --- | --- |
| Host port rule | No file states it. `skills/github-pipeline/templates/Makefile.node` line 114 binds host port = container port (`PORT ?= 4173`). | Your rule: a container may use a standard port inside. The host binding is a user port above 1024, for example 8nnn. finanzdesk ADR-0018 decision 7 and odisee26 ADR-0007 hold it. | Add one rule to the `security` skill and a requirement row. Split `PORT` into `HOST_PORT` (default 8nnn) and the container port in the Node template. |
| Gradle targets that start containers | `skills/jvm/templates/Makefile.gradle` and `skills/github-pipeline/templates/Makefile.gradle` run Gradle in Podman. No file says how a Gradle task that starts containers (Testcontainers, compose) reaches Podman. | odisee26 PR #60: `GRADLE_PODMAN` mounts the host Podman socket, sets `CONTAINER_HOST`, uses `--network host`. `make podman-socket` starts the socket. The host needs no JDK. | Add `GRADLE_PODMAN` and `podman-socket` to the JVM template, and a section in `skills/jvm/references/gradle.md`. |
| APM version | `README.md` line 65 and `skills/project-setup/tools.mk` line 43 pin `apm-cli==0.36.1`. | ernaehrung needed apm-cli 0.39.0, because its `apm.lock.yaml` is lockfile version 4 (project memory). | Raise the pin after a test, or state which lockfile version 0.36.1 reads. |
| Default `SDLC_CI` list | `skills/github-pipeline/sdlc.mk` line 92 includes `docs` in `SDLC_CI`. | gh-sweep, reelbox and odisee26 each write a divergence to remove `docs`. | Add `docs` only when `RENDER_DOCS=1`. |

One code defect came up in the finanzdesk thread. `THIS_MAKE` is defined at line 117 of `sdlc.mk`, after the includes at lines 75 to 83. I read this order in the code. The finanzdesk thread reported warnings under `--warn-undefined-variables` from it. I did not run that check.

erechnung still runs `./gradlew` on the host JDK (its `docs/pipeline-rules.md`, first divergence). That breaks your new rule "the host needs no JDK". The fix belongs in erechnung, not in RalfSkills.

## 2. Pruning docs after implementation

RalfSkills does not prune automatically. Pruning exists only as two skills that you start by hand.

**What exists now** (I read these files):

- `skills/record/references/close.md`: close mode sets the history file to `closed`, deletes the roadmap row, and sets the proposal to `done`. The history file keeps its full text. The proposal file stays.
- `skills/board-merge-report/SKILL.md` and `skills/board-merge/SKILL.md`: on your request, they delete a closed history file, merge duplicate rows, and shrink a row to its intent when tests pin every fact ("Covered by code"). They never shorten a history file. They delete it whole or keep it whole.
- Agents read a history file only when an id names it (`skills/record/SKILL.md` line 46). So closed history files cost tokens mainly when an agent searches `docs/`, and when `board-merge-report` reads all of them.

**Size today** (I counted with `wc -w`): RalfSkills has 41 history files with 23,322 words. 34 are `closed`. One file, `H-2026-11-21-make-podman-only-and-short-skills.md`, has 5,469 words. The requirement files have 15,623 words. For comparison, emailtodisk `docs/waves/` has 164,639 words.

**Proposal: a compact step in close mode.** `record` runs it after the slice is closed, in the last commit of the slice.

1. `record` rewrites the history file to a fixed short form: the frontmatter, one sentence per stage, each `Declined:` line with its reason, and each owner answer that no rule holds. Target: at most 150 words.
2. The short form names the commit that holds the full text. Git keeps it, so nothing is lost.
3. `record` deletes the proposal file of a `done` proposal. The history file names its id.
4. `record` runs the "Covered by code" test of `board-merge-report` only for the rows that the slice wrote or proved. It lists each row that can shrink. You choose by id, as now.
5. A reason that only the history file holds moves to its ADR or requirement row first. This is the existing rule of `skills/board-merge-report/references/finding-kinds.md`.

A one-time run of `board-merge-report` with `delete` findings can delete the 34 closed files that exist now. Or the new compact step runs once over them.

Three OrgMe rules support the same goal and fit the general rules: "Git is history. No document keeps a change log." "No dated change notes in an ADR." "Skills state procedure, not a chronicle of past bugs." They are in `finanzdesk/.claude/skills/docs-governance/SKILL.md`.

## 3. What RalfSkills can learn from other repos

I left out domain skills (`camt`, `food`, `data-model`, `i18n`, `design` tables and similar). The table is ranked by the effect on token use and on defects. "Source" is where the rule stands today.

| Rank | Rule or skill | Source | What RalfSkills has now | Proposed home in RalfSkills |
| --- | --- | --- | --- | --- |
| 1 | **Stage routing table.** One row per project skill, one column per stage, each cell says when that stage loads the skill. A stage loads only the rows the change touches. | finanzdesk `.claude/skills/docs-governance/agent_sync.yaml`, output `.claude/generated/skill-docs-governance-skill-routing.toon` | `docs/skill-index.toon` lists kind and order, but not when a stage loads a project skill. | Add a `when` column per stage to the skill index, read from each skill's frontmatter. |
| 2 | **Drift checks.** Every link, backticked repo path and route in docs exists. Every docs file is linked from an index. An exception list entry that no longer excuses anything fails. | finanzdesk `scripts/check-docs.mjs`, `scripts/check-skills.mjs` | `make links` writes links. I found no check that a named path or link target exists. | A `make doc-check` target in `record`, run by `review`. |
| 3 | **Test rules.** A fix gets a test that fails without the fix. Do not mock the step whose failure you test. | finanzdesk `.claude/skills/orgme-develop/SKILL.md` § Writing tests, `orgme-review` § Checklist | `develop` and `review` have no such rule. I searched for "fails without" and "mock". | Two rules in `skills/develop/SKILL.md`. |
| 4 | **Stage addenda by name.** Project rules for a stage go in `<project>-<stage>`, for example `orgme-plan`. The APM stage skill stays unedited. | finanzdesk `orgme-plan`, `orgme-develop`, `orgme-review`, `orgme-release` | `README.md` says "Keep project rules in a project skill or in `CLAUDE.md`". No naming rule. | One rule in the `CLAUDE.md` template, and stage skills that load `<project>-<stage>` when it exists. |
| 5 | **Incident review.** After data loss or wrong numbers: stop writes, snapshot the data, reproduce with synthetic data. Then record impact, root cause, fix and prevention. | finanzdesk `orgme-review` § Incident review | Not present. | A reference file of `review`. |
| 6 | **Temporary skew block.** When code and a skill disagree for a short time, the skill gets a block with skew, why and removal date. | finanzdesk `docs-governance` § Skills | Not present. | A rule in `record` or `develop`. |
| 7 | **Dependency upgrade procedure.** Baseline, adding a package, runtime rotation, upgrade order and risks. | finanzdesk `orgme-develop` § Dependencies and upgrades | `node` says only "run `make npm ARGS=...`". | A reference file of each language skill. |
| 8 | **Agent definitions.** One file per subagent with its skill list and scope, so a briefing is not retyped. | finanzdesk `.claude/agents/*.md` (8 files), emailtodisk `.claude/agents/` | Not present. | Optional templates in `project-setup`. Low priority. |
| 9 | **Guard hooks.** A `PreToolUse` hook refuses `git add -A` without a path, so private data does not get committed. | emailtodisk `.claude/hooks/block-bare-git-add.sh`, `.claude/settings.json` | The general rules forbid personal data in fixtures. No hook enforces staging. | A hook template in `project-setup`. Fits repos with private data: ernaehrung, finanzdesk, reelbox. |

OrgMe's `accessibility`, `observability` and `performance` skills are mostly OrgMe facts. Their generic parts overlap `ux-ui-design`, `privacy` and `api-design`. I do not propose them as new skills.

**Repeated pipeline divergences.** The `docs/pipeline-rules.md` files of the migrated repos repeat the same divergences. A rule that 2 or more repos need belongs in `github-pipeline`.

| Divergence | Repos | Proposed change |
| --- | --- | --- |
| A second workflow `publish-client.yml` publishes a TypeScript client to GitHub Packages on tag `client-v*` | dashboard, reelbox, ernaehrung | Allow it in the contract, with a template. |
| `build` also builds and smokes a Linux binary | dashboard, ernaehrung, finanzdesk | An optional `BINARY_CMD` in the Node template. |
| No `docs` job, so `SDLC_CI` is changed | gh-sweep, reelbox, odisee26 | Default from `RENDER_DOCS` (section 1). |
| The image smoke also checks the app page for `id="root"` | dashboard, ernaehrung | A second needle variable in the Node template. |
| `setup` checks that a `v*` tag matches `package.json` | ernaehrung, finanzdesk | A `check-tag` target in the Node template. |

### What RalfSkills can learn from emailtodisk

emailtodisk is not migrated, so its own skills, agents and hooks still run there. I read its 7 skills, 3 agents, 3 hooks and 3 memory files on `main` (`749bc7d`). I left out the domain parts: the mail pipeline, the local-only gate and the prompt benchmark corpus. The table is ranked by the effect on defects and on wasted work.

| Rank | Rule or skill | Source in emailtodisk | What RalfSkills has now | Proposed home in RalfSkills |
| --- | --- | --- | --- | --- |
| 1 | **Defect report in eight parts.** Location with path and line, the mechanism quoted from the code, evidence with the inputs, proof that it is not a regression (`git stash` or `git worktree` at an older commit), the rule it contradicts, fix options, and one named acceptance check that was run before filing. | `.claude/skills/defect-report/SKILL.md` (844 words) | A defect is a roadmap row with a title and a proposal. No rule says what the proposal must prove. | A reference file of `record` for a roadmap row of the kind `defect`, or a `references/defect.md` of `develop`. |
| 2 | **Re-check an agent's claims.** Run the check yourself instead of reading the summary. Compare the reports of two agents. Check that the agent stayed inside its file scope. Reason: subagents twice reported "all tests pass" over broken code. | `.claude/skills/review/SKILL.md` § 3, `.claude/memory/verify-agent-claims-independently.md` | No rule about subagents. | Two rules in `skills/review/SKILL.md`. |
| 3 | **Delegation rules.** Each agent owns a disjoint set of files. The brief names the acceptance check. The model tier matches the work (strong model for subtle logic, small model for scans). | `.claude/skills/plan/SKILL.md` § 5, `.claude/agents/*.md` | No rule about delegation. | A step in `plan`, and the agent templates of section 3 rank 8. |
| 4 | **Guard hooks.** `block-bare-git-add.sh` refuses `git add -A`, `.` or `-u` without a path. `block-source-heredoc-write.sh` refuses a heredoc that rewrites a source file. `suggest-dir-on-missing-path.sh` lists the parent directory after a missed path, so the agent stops guessing file names. | `.claude/hooks/`, `.claude/settings.json` | Rules in prose only. Nothing enforces them. | Hook templates and a `settings.json` template in `project-setup`. This is rank 9 of the table above, with two more hooks. |
| 5 | **Measure before and after.** Take a baseline before the edit. Measure both arms in one session, with `git worktree` for the old commit. Report a distribution, not pass or fail. | `.claude/skills/bench-a-change/SKILL.md` | `review` has one line: "A finding about a model change or a prompt change needs a baseline from the same session." | Generalize that line to any performance or quality claim, with the `git worktree` method, in `review`. |
| 6 | **Never guess a number. Derive it** with a command. | `.claude/skills/wave-doc/SKILL.md` § Never guess a number | `record` already derives ids with `make id`. | Nothing to adopt. RalfSkills already does this. |
| 7 | **Audit snapshots with a status banner.** A dated audit keeps its findings as written. Each change that closes a finding updates the banner at the top. | `CLAUDE.md` § Hard rules, `docs/AUDIT-*.md` | `board-merge-report` writes nothing, so no audit file exists. | Not needed. The RalfSkills board holds open findings as roadmap rows instead. |
| 8 | **Release placeholder.** A release skill that is not defined yet lists what is known and stops before any tag, version bump or push. | `.claude/skills/release/SKILL.md` | `release` is complete. | Not needed. |

emailtodisk also shows why section 2 matters. Its log `docs/waves/` has 164,639 words. Its `wave-doc` skill writes a long page per change, and nothing compacts closed pages. A compact step at close would cut that size.

### Proposed rule: agent orchestration

You proposed this rule on 2026-11-26 and agreed to the two exceptions. RalfSkills has no rule about models today. I searched `skills/` and `docs/requirements/` for Opus, Sonnet, Haiku and "model tier" and found none.

**Rule text (proposal):**

1. A strong model (Fable or Opus) does the discussion with the owner, the planning, and the orchestration.
2. The strong model hands implementation only to Sonnet or Haiku agents. Haiku does mechanical edits, such as a rename or a search. Sonnet does normal implementation.
3. Exception 1: a strong model reviews the work and runs the checks itself. It does not trust an agent's "tests pass".
4. Exception 2: if a Sonnet agent fails the same task twice, the orchestrator takes over the task or gives it to a stronger model.

**Why.** Implementation by a cheaper model costs fewer tokens. The review by a strong model catches false reports. In emailtodisk, agents twice reported passing tests over broken code (`.claude/memory/verify-agent-claims-independently.md`). The "same failure twice, then stop" pattern already stands in the general rules for a step that fails twice.

**Where it already exists.** emailtodisk `.claude/skills/plan/SKILL.md` § 5 has a tier rule: Opus for subtle logic, Sonnet for mechanical breadth, Haiku for simple scans. finanzdesk has the rule "only Sonnet and Haiku for implementation" in this project's memory, not in a repository file. I searched finanzdesk for Sonnet and Haiku and found no match.

**Proposed home.** A new requirement row in `docs/requirements/collection.md`, and the four sentences in the `<general_rules>` block of `skills/project-setup/templates/CLAUDE.md`, under a new heading "Agents". Then every project gets the rule through `project-setup`. This fits the pull request for ranks 1 to 4 of section 3, or a separate small one.

**Should a skill name its model?** Mostly no. A stage skill gets no `model:` field. Implementation agents get one. I checked the current Claude Code docs on 2026-11-26: [Skills](https://code.claude.com/docs/en/skills) and [Subagents](https://code.claude.com/docs/en/sub-agents).

| Question | What the docs say |
| --- | --- |
| Does `SKILL.md` accept `model:`? | Yes. "The override applies for the rest of the current turn and isn't saved to settings. The session model resumes when you send your next prompt." |
| What is the risk? | The model of the whole session changes until the turn ends. If `develop` said `model: haiku`, the orchestrator would plan and review as Haiku for the rest of that turn. |
| Can a skill run in its own agent? | Yes. With `context: fork`, the skill runs in a new subagent of the type in `agent:`, and `model:` sets the model of that subagent only. How `agent:` and `model:` combine when both are set is not documented. |
| Does an agent file accept `model:`? | Yes, in `.claude/agents/*.md`: `sonnet`, `opus`, `haiku`, `fable`, a full model id, or `inherit`. |
| Which model wins? | 1. The `model` parameter of the single call. 2. The `model:` field of the agent file. 3. The environment variable `CLAUDE_CODE_SUBAGENT_MODEL`. 4. The model of the main session. |
| Is there an effort field? | Yes, `effort:` on skills and agents (`low` to `max`). Whether a skill's `effort:` ends with the turn is not documented. |

**What I would add to the rule:**

5. A stage skill (`plan`, `develop`, `review`, `release`) has no `model:` field. The model of the session stays the strong model.
6. An implementation agent file in `.claude/agents/` sets `model: sonnet` or `model: haiku`. The orchestrator can also pass `model` per call.
7. Use aliases (`sonnet`, `haiku`), never full model ids. An alias follows the newest model, so the files need no edit after a model release.
8. The brief of each agent names the files it owns, the acceptance check, and `CLAUDE.md`. Two agents never own the same file. This comes from emailtodisk `plan` § 5.
9. The history file names each escalation to a stronger model, with the reason. Then a repeated failure becomes visible.

Both rules hold together. [R-17](../requirements/collection.md#r-17) says skill text is agent-agnostic. `model:`, `context: fork`, and `.claude/agents/` are Claude Code features. If the rule goes into the general rules, it names Claude Code models. [R-17](../requirements/collection.md#r-17) keeps skill text agent-agnostic. The orchestration rule is about efficiency and cost. So the model names stand only in one marked "Agents" paragraph of the `CLAUDE.md` template, and keep the skill files free of them.

You confirmed on 2026-11-26 that both rules must hold.

**What [R-17](../requirements/collection.md#r-17) says and does.** The full text in `docs/requirements/collection.md` line 8: "Installed skills live under `.claude/skills/`. That is the APM target `claude`. Skill text is agent-agnostic. A skill file does not name Cursor, and it does not mention `.agents/`. This applies to this collection and to the skills a product repository installs."

- "Agent" here means an AI coding tool, such as Cursor or Claude Code. It does not mean UNIX tools. Which shell tools an agent may type is a different rule: the interface rule of the general rules ("Type only `make <target>` and Git commands...").
- `.agents/` is the skill folder that some other AI coding tools read. The rule came in on 2026-11-20 (commit `4ea3d8b`). That commit gives no reason for it.
- No test names [R-17](../requirements/collection.md#r-17). I searched all tests for `R-17`, `Cursor` and `.agents/` and found none. So nothing checks the rule today.

**Proposed wording:** "Installed skills live under `.claude/skills/`. That is the APM target `claude`. Skill text is agent-agnostic: a skill file names no AI coding tool and no folder of one, such as Cursor, `.cursor/`, or `.agents/`. A skill file names no model and has no `model:` field. Only the Agents paragraph of the `CLAUDE.md` template names models. The shell tools that an agent may type are the interface rule of the general rules. This applies to this collection and to the skills a product repository installs."

A new test would then name `id: R-17` and search every `SKILL.md` for `Cursor`, `.cursor/`, `.agents/`, and a `model:` line.

## 4. Your principles and three more topics

You added two principles on 2026-11-26.

**Principle 1: skills never overlap** in what they state or what they do. RalfSkills has part of this today: "A skill states only what it adds to these rules" stands in the general rules. No check compares one skill with another. A Sonnet agent compared all skills at v0.3.0 and found 20 overlaps. I checked two by hand: one held, one was partly wrong (the agent named 7 places for one sentence, I found 5). So treat the list as candidates.

| Overlap group | Where it repeats | Proposed single owner |
| --- | --- | --- |
| Writing rules | `system-state-report` restates the communication contract, with 20 words per sentence where the contract says 25 | The communication contract in `CLAUDE.md` |
| The `id:` line of a test | General rules, `project-setup`, `record`, `review`, `develop` | General rules |
| "Requirements and no ADR" fallback | General rules, `plan`, `record` | General rules |
| One line per check row | General rules, `plan`, `review`, `record` | General rules says it; `record` writes it |
| Podman only, no shell wrapper, no second target name | General rules, `project-setup`, `github-pipeline`, `python`, `go`, `jvm` | General rules and `project-setup` |
| Makefile, `.gitignore`, and `make setup build test` | `project-setup` and `github-pipeline` both write and run them | `project-setup`; `github-pipeline` adds only its own lines |
| Open question or defect is a roadmap row | `plan`, `record`, `review`, `system-state-report`, `migrate-docs`, `onboard` | `record` |
| Secret or personal data in a fixture | General rules, `security`, `privacy` | `security` and `privacy`; general rules points to them |
| "A method does one thing" | General rules, `develop`, `review`, `python`, `go` | General rules |
| Report mode writes nothing | General rules, `project-setup`, `github-pipeline`, `system-state-report` | General rules |

All 20 findings, with file and line, are in the audit. A cleanup would also add a test that fails when two skill files contain the same sentence.

**Principle 2: a skill updates components and versions.** None exists. I searched all `SKILL.md` and reference files for upgrade and dependency rules and found none. The makefiles of RalfSkills pin 26 versions and images, for example `APM_VERSION`, `GH_VERSION`, `RUFF_IMAGE`, `JDK_IMAGE`, and Node 24. `make skills-update` updates only the RalfSkills skills in a project. `node` says only "run `make npm ARGS=...`".

Proposed skill `upgrade`: one component per slice (a library, a runtime, a base image, a tool pin, or RalfSkills itself). Steps: list what is outdated, read the release notes for breaking changes, take the gates as a baseline before the change, change one pin, run the gates again, and record the old and the new version. The language skill gives the commands. The "Update" section of the README moves into this skill, so the two do not overlap.

**Accessibility, observability, and performance** (OrgMe `.claude/skills/accessibility`, `observability`, `performance`). I read all three. Each mixes general rules with OrgMe facts, such as `tx_YYYY-MM.json`, German labels, and the 10 MB body limit. The general parts can be adopted.

| Topic | General part worth adopting | Overlap today | Proposed home |
| --- | --- | --- | --- |
| Accessibility | Keyboard reaches every control, visible focus, WCAG AA contrast, a label for each input, an error as text next to the field, never colour alone, `aria-hidden` on decorative icons, no flashing | `ux-ui-design` already asks about keyboard, focus, and contrast | Extend `ux-ui-design`. A separate skill would state the same three rules twice. |
| Observability | One startup line with the address and the data paths, short messages, no log per request in a hot path, error responses in one machine-readable shape, a user-visible error instead of a silent empty view | `privacy` owns "no personal data in logs". `api-design` owns the error body. | New subskill `observability` that points to those two and states only the rest |
| Performance | Read each file once per request, no repeated reads in a loop, one pass over an import, no aggregation in the client that the server can do, a measured baseline before and after a claim | `review` asks for a baseline only for prompt changes | New subskill `performance`, which also takes over the baseline rule from `review` |

## What I checked, and proposed slices

I read the files on the default branches as of today: RalfSkills `2c28e37`, finanzdesk `c32d570`, emailtodisk `749bc7d`, and the `docs/pipeline-rules.md` of the 7 migrated repos. I ran no gate and no Make target. promptadvisor and cloudsync have only `.claude/memory/` and no skills, so I found nothing to adopt there.

If you agree, I would cut the work into 4 RalfSkills pull requests. I open none before you say so.

1. Docs and templates of section 1: port rule, `GRADLE_PODMAN`, APM pin, `SDLC_CI` default, `THIS_MAKE` order.
2. The compact step of section 2 in `record`, plus one run over the 34 closed history files.
3. Ranks 1 to 4 of section 3: routing column, drift check, test rules, stage addenda, plus the agent orchestration rule.
4. The 5 repeated pipeline divergences of section 3, as options in `github-pipeline`.

The erechnung host-JDK fix is a separate erechnung change.
