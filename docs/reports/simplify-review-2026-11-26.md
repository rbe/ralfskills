# RalfSkills simplification review

Nov 26, 2026 · @Ralf

This is a report only. I changed no code and opened no pull request. I reviewed rbe/ralfskills at v0.6.1 (commit 085f006) and the 7 repos on that version: gh-sweep, dashboard, odisee26, erechnung, ernaehrung, reelbox, finanzdesk. I also looked at emailtodisk where it shows a RalfSkills problem.

The earlier audit (`/mnt/project-files/ralfskills/overlap-audit-2026-11-26.md`, 20 candidates at v0.3.0) is mostly fixed. I searched for its rule sentences again. "Secret or personal data", "Report mode writes nothing", "weaken", and the `docs/requirements/` switch now stand only in the CLAUDE.md template or in `r-record` references. One rest: "does one thing" stands in the template and in `r-develop/SKILL.md`. I did not repeat the other findings.

Each finding says how I know it. "Read" means I opened the file or ran a count. "Inferred" means I concluded it and did not check every line.

## Part 1: Large items (owner decision needed)

### 1. Each rule of RalfSkills stands twice: in a requirement row and in a skill

- The 114 requirement rows in `docs/requirements/*.md` have 19,278 words. All 30 `SKILL.md` files together have 13,702 words. Read (word count).
- Many rows restate the skill text in full. Row [R-77](../requirements/board-merge-report.md#r-77) in `docs/requirements/board-merge-report.md` has about 400 words. Read.
- [R-28](../requirements/record.md#r-28) in `docs/requirements/record.md` says the rows must be enough to reimplement the skill set. That rule causes the doubling. Read.
- Choice A: keep it as it is. Choice B: shrink each row to its intent and its reason, as the `cover` finding of `r-board-merge` does. Then the skill text is the only copy of the details.
- Recommendation: B. It removes the largest duplicate in the collection. It needs a change to [R-28](../requirements/record.md#r-28) first.

### 2. The same 861 words are copied into 8 CLAUDE.md files

- The sections General rules, Agents, and Communication contract of `skills/r-project-setup/templates/CLAUDE.md` are identical in gh-sweep, finanzdesk, emailtodisk, dashboard, odisee26, erechnung, ernaehrung, and reelbox. Read (diff).
- `r-project-setup/references/setup-cases.md:19` replaces the block in each repo, and a test in `r-project-report/scripts/test_project_report.py:571` checks it. Read.
- Every RalfSkills change to that block needs 8 repo pull requests.
- Choice: Claude Code can import a file into CLAUDE.md with a line `@path`. A line `@.claude/skills/r-project-setup/templates/rules.md` would replace the copy. This is from my knowledge of Claude Code. I did not test it here.
- Trade-off: an import is a Claude Code feature, and [R-17](../requirements/collection.md#r-17) asks for agent-agnostic skill text. Recommendation: decide [R-17](../requirements/collection.md#r-17) first. If other tools must read CLAUDE.md, keep the copy.

### 3. The "Shared rules" part of docs/pipeline-rules.md is copied into 7 repos

- The template `skills/r-github-pipeline/templates/pipeline-rules.md` has 710 words. 13 to 15 of its lines appear unchanged in each repo copy. Read (line match).
- The template says "Change it everywhere or nowhere". That sentence is a second owner of the rules of `r-github-pipeline`.
- Recommendation: replace "Shared rules" with one sentence that links the skill. Keep only "This repository" and "Divergences". This removes about 600 words from each of 7 repos.

### 4. Three Node repos build a binary that no image ships

- dashboard `Makefile:59-62` builds and smokes a binary in `BUILD_CMD`. ernaehrung and finanzdesk have the targets `linux-binary` and `smoke-linux-binary`, and `make build` runs them. Read.
- The Containerfile of each of the three repos copies no binary. Each CLAUDE.md says the project ships as a container image. Read.
- The scripts `build-binary.mjs`, `smoke-binary.mjs`, and their tests have about 1,000 lines in the three repos. Read (line count).
- Inferred: the binary is not delivered, so the build time and the scripts have no use. Question: do you run the binary yourself? If not, remove it.

### 5. finanzdesk keeps a second governance system beside r-record

- finanzdesk has `scripts/agent-sync.mjs` (362 lines), `scripts/check-skills.mjs` (1,127), `scripts/check-docs.mjs` (750), 4 schemas in `.claude/schemas/`, and 37 generated files in `.claude/generated/` from 11 `agent_sync.yaml` files. Read (counts).
- `r-record` already writes `docs/adr/index.toon` and `docs/skill-index.toon` with `make toon`. `r-skills-review` reports skill overlaps. So finanzdesk has two index systems. Read.
- The 21 finanzdesk project skills have 17,761 words. That is more than all RalfSkills skills together. Read.
- The thin skills `observability` (157 words), `performance` (187), and `accessibility` (151) point to the `r-` skill and add OrgMe facts only. Read for `observability`. Inferred for the other two.
- `make verify` runs its own chain beside the gates. Read in `Makefile:211`.
- `check-docs.mjs` checks links, paths, and API routes. That is more than `r-project-setup/scripts/check_docs.py`, which checks skill paths and Make targets. Read (headers). The generic part is a candidate to move into RalfSkills.
- Recommendation: run `r-skills-review` on finanzdesk as its own task. Remove agent-sync and the generated tables, or make them the RalfSkills way for all repos.

## Part 2: RalfSkills repo, mechanical simplifications

### 6. sdlc.mk repeats the include list of project.mk

- `skills/r-github-pipeline/sdlc.mk:75-85` repeats the 10 include lines of `skills/r-project-setup/project.mk:51-59`, and defines its own `help`. Read.
- `sdlc.mk` includes `report.mk` twice, at line 83 and line 528. The guard `PROJECT_REPORT_MK` makes the second include do nothing. Read.
- Proposal: `sdlc.mk` includes `project.mk`. `help` prints an extra variable such as `HELP_EXTRA`, which `sdlc.mk` sets. Inferred to work. I did not try it.

### 7. The change-diff step of make coverage is copied 7 times, with drift, and stages every new file

- The lines that compute the merge base and run `git add -N .` stand in 6 Makefile templates and in the ralfskills `Makefile:20-22`. The 6 repos gh-sweep, dashboard, erechnung, ernaehrung, reelbox, finanzdesk copied them. Read.
- The copies differ. The ralfskills `Makefile` has no fallback `git merge-base HEAD $(DEFAULT_BRANCH)`. The Python template has it. Read.
- `git add -N .` marks every untracked file in the index. [R-114](../requirements/release.md#r-114) in `docs/requirements/release.md` forbids staging the whole working copy. Inferred conflict: `make coverage` changes the index as a side effect.
- Proposal: one variable in `contract.mk` that writes `build/coverage/change.diff` with `git diff` plus `git ls-files --others --exclude-standard`, so no file is staged. Inferred. Not tried.

### 8. Three CI templates of about 200 lines each

- `templates/ci.make.yml` (182 lines), `ci.node.yml` (202), and `ci.gradle.yml` (224) differ only in the `deps` artifact, `NODE_VERSION`, and the `publish-github` job. Read (diff).
- Proposal: one template with two marked optional blocks. This removes about 400 lines. Inferred.
- Defect: `ci.make.yml` lines 5-7 hold a broken comment. "A repository that renders docs adds the job of" ends in the middle and the next line starts the sentence again. Read.

### 9. Two different files with the name Makefile.gradle, and two with Makefile.node

- `r-github-pipeline/templates/Makefile.gradle` (6,830 bytes, image and release) and `r-jvm/templates/Makefile.gradle` (3,334 bytes) differ. The same holds for `Makefile.node`. Read.
- Python and Go use the language template plus the image block `r-github-pipeline/templates/Makefile.image`, as `references/setup-files.md:13` says. Read.
- Proposal: Node and Gradle use the same pattern. Then the two pipeline Makefile templates go away. The `publish-github` block moves to `Makefile.image` or `sdlc.mk`. erechnung and odisee26 each define `publish-github` today. Read.

### 10. 39 of 57 closed history files are longer than the close rule allows

- `r-record/references/close.md:9` limits a closed history file to 150 words. 39 files in `docs/history/` have more. The 58 files have 27,434 words. Read (count).
- The largest is `H-2026-11-21-make-podman-only-and-short-skills.md` with 5,469 words. Read.
- `H-2026-11-22-one-list-for-rules.md` still has the status `started`. Read. Its work merged later, as far as the newer history files show. Inferred.
- gh-sweep has the same problem: `H-2026-11-20-summary-flag.md` has 1,445 words. Read.
- Proposal: run `r-board-merge-report` and then `r-board-merge` on ralfskills and gh-sweep.

### 11. Four upgrade skills could be references of the language skills

- `r-upgrade-go-components`, `-java-`, `-node-`, and `-python-` have 172 to 237 words each. Read (count).
- Each one gives the facts of one language. A file `references/upgrade.md` in `r-go`, `r-jvm`, `r-node`, and `r-python` would hold the same facts. Then the skill lists in every CLAUDE.md lose 4 names. Inferred.
- Trade-off: a separate skill loads only on an upgrade. A reference also loads only when the skill text says so. Recommendation: merge, unless a requirement row needs them as skills. I did not check that.

### 12. The skill list stands in three places

- The list of skills is in the ralfskills `CLAUDE.md`, in the `README.md` section "Skills" (lines 23-65), and in every product CLAUDE.md. Read (headings). I did not compare the README list line by line.
- Proposal: the README links the skill folders and does not repeat the list.

### 13. check-docs needs r-github-pipeline in a repo that does not use GitHub

- emailtodisk `CLAUDE.md` says it installs `r-github-pipeline` only because `make check-docs` looks for its targets. emailtodisk has no workflow. Read.
- Inferred: `check_docs.py` treats a target of an uninstalled skill as missing. Fix: check only the targets of installed skills. I did not read the code path.

## Part 3: Repo leftovers

### 14. reelbox: a one-time script asks to be deleted

- `reelbox/scripts/move-instagram-lists-once.sh` says "Run it once, then delete this file". `README.md` lines 116-119 and 396 describe it. Read.
- Question: did you run it? If yes, delete the script and those README lines.

### 15. odisee26: Brewfile and a wrong comment

- `odisee26/Brewfile` installs bash, flock, and podman on the Mac. The general rules say the host needs only Make, Git, and Podman. Read.
- `odisee26/Makefile:84` says the Brewfile also installs openjdk@21. The Brewfile does not list it. Read.
- `Makefile:82-83` says the tool `odictl` needs Homebrew bash. So the Brewfile may still be needed for `bin/odidev`. Inferred. Fix at least the comment.

### 16. odisee26 turns container.mk off

- `odisee26/Makefile` sets `CONTAINER_MK := 1` and defines `image` and `publish-container` itself for a multi-arch image. `docs/pipeline-rules.md` records it as a divergence. Read.
- Proposal: if a multi-arch build is wanted in more repos, `container.mk` gets a variable for the platforms. Then odisee26 drops its copy. Inferred.

### 17. Diverging copies of the same Node scripts

- dashboard, ernaehrung, and finanzdesk each keep `scripts/render-docs.mjs`, `render-docs.test.mjs`, and `workflows.test.mjs`. All copies differ (md5). Together about 2,500 lines. Read. erechnung has a fourth renderer, `scripts/render-docs.py`. Read.
- `workflows.test.mjs` has 34 to 41 tests per repo on the shape of `ci.yml`. The contract report of `r-github-pipeline` checks the same shape. Inferred. I did not compare test by test.
- Proposal: one docs renderer in RalfSkills, like the scripts of `r-project-report`. Drop the workflow tests, or move one shared version into `r-github-pipeline`.

## Checked and keep

- `ernaehrung/artifact/vertraeglichkeitstagebuch.html` stays. `README.md:143` and `docs/adr/ADR-0005.md` use it for the CSV format. Read.
- `erechnung/scripts/jacoco-coverage.py` writes a CI summary. `r-project-report/scripts/jacoco_cover_map.py` writes the test map. They do different jobs. Read (headers).
- The `ifndef PYTHON` fallbacks in 4 make files include `podman-python.mk`. They let a file run alone. Read.

## Suggested order

1. Small fixes without a decision: items 6, 7, 8 (broken comment), 10, 15 (comment).
2. Decisions for you: items 1, 2, 4, 14, and the [R-17](../requirements/collection.md#r-17) question in item 2.
3. Separate tasks: item 5 (finanzdesk) and item 17 (shared Node scripts).
