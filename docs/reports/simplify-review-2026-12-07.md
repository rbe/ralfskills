# RalfSkills v0.26 simplification review

Dec 7, 2026 · @Ralf

## Result

The new code of v0.25.0 to v0.26.4 works as a design, but it repeats itself in 14 places. Two findings need a decision by Ralf. The other 12 are cleanups without a change of behaviour.

Scope: the diff from tag v0.24.0 to main (f08c78c, v0.26.4) of rbe/ralfskills. That diff holds PRs #69 to #74: the nightly job skills-update, make skills-bump, make skills-update-ci, make workflow-sync, SKILLS\_TOKEN and CHECKS\_TOKEN, make release-tag, and the moves of run, stop, and the HTTP smoke check into container.mk. I also read the Makefile of the 10 project repositories on their default branch, because a cleanup in RalfSkills changes them.

How I know: I read the code and the git diff. I ran no target and no test. Each finding names the file and line at main f08c78c. I skipped the 17 findings of the review of 2026-11-26.

| No. | Finding | Kind | Effect |
| --- | --- | --- | --- |
| 1 | Make SKILLS\_TOKEN required | Decision | About 14 shell lines and 2 dispatch paths go |
| 2 | Two defaults for make test-changed in Node | Decision | One owner for the Node test-changed rule |
| 3 | The skills-update text stands in 7 places | Reuse | About 20 comment lines leave each of 10 project ci.yml files |
| 4 | The changed\_tests.py recipe is copied 8 times | Reuse | 3 to 4 lines become 1 line in 8 Makefiles |
| 5 | CURL\_IMAGE is set again in 2 projects | Reuse | 2 to 4 lines go in dashboard and ernaehrung |
| 6 | The version sort is copied 5 times | Reuse | 5 copies become 1 definition |
| 7 | Two awk programs find the same apm.yml dependency | Reuse | 1 scope rule in place of 2 |
| 8 | Test helpers are copied in 5 test files | Reuse | About 40 test lines go |
| 9 | The bot identity is written twice | Reuse | 1 definition in place of 2 |
| 10 | skills-update-ci does two things in 54 lines | Altitude | 2 parts that a reader can follow one at a time |
| 11 | Four awk calls split one row | Simplification | 6 lines become 2 |
| 12 | gh-image is built before the branch check | Efficiency | No image build on a wrong branch |
| 13 | skills-bump checks a value that is always valid | Simplification | 1 check runs only where it can fail |
| 14 | A comment in test-changed.mk is wrong | Correctness of a comment | The comment matches the code |

## Findings that need a decision

### 1. Make SKILLS\_TOKEN required

What holds now: make skills-update-ci has two paths. With SKILLS\_TOKEN, the push and the merge start CI by themselves. Without it, the target restores .github/workflows, writes `workflow-sync: pending`, and starts ci.yml with a workflow\_dispatch.

Where: skills/r-github-pipeline/sdlc.mk:359-361 (dispatch after the merge), sdlc.mk:376-383 (restore and the note without token), sdlc.mk:390-392 (dispatch after the push). The permission `actions: write` of the job skills-update in templates/ci.yml:406 serves only those dispatches. The text of the no-token path stands in workflow.md:27, makefile.md:60, contract.md:11, and README.md:106-117.

Fact: all 10 project repositories have the secret. The job log line `SKILLS_TOKEN_SET: true` showed it on 2026-12-07. I took this from project memory, not from a new check.

Choices:

- A. Make the token required. The target stops with a clear message when SKILLS\_TOKEN\_SET is not true. The note `workflow-sync: pending` stays only for a merge conflict. Effect: about 14 shell lines, 1 permission, 2 dispatch calls, and their tests go. A new repository without the secret gets a red nightly job, not a pull request.
- B. Keep both paths. Effect: no change. A repository without the secret still gets update pull requests that do not touch ci.yml.

Recommendation: A. The rule of 2026-12-06 says every repository follows the newest tag automatically. Without the token, a template change never arrives automatically, so path B only half works.

Decision (Ralf, 2026-12-07): B. SKILLS\_TOKEN stays optional, so that other repositories can reuse RalfSkills without it. A cleanup may simplify the no-token path but keeps it.

### 2. Two defaults for make test-changed in Node

What holds now: two places give the Node recipe of make test-changed, with different test runners.

- skills/r-node/node.mk:62-75 runs `vitest related` on the changed files ([R-181](../requirements/node.md#r-181)). It applies only when TEST\_CHANGED\_CMD is empty.
- skills/r-node/templates/Makefile.node:40-43 sets TEST\_CHANGED\_CMD to changed\_tests.py with `node --test`. A project made from this template therefore never uses the node.mk default.
- skills/r-node/references/coverage.md:13 describes only the template recipe.

This breaks the rule that one place owns each rule. The Node projects dashboard, ernaehrung, and orgme-contract set no TEST\_CHANGED\_CMD, so they use the vitest default. I read this in their Makefile on the default branch.

Choices:

- A. node.mk owns the rule. Delete Makefile.node:40-43 and change coverage.md:13 to vitest related. Effect: one Node rule, 4 template lines go.
- B. The template owns the rule. Delete the default in node.mk and [R-181](../requirements/node.md#r-181). Effect: the 3 Node projects switch from Vitest to node --test, which can change which tests run.

Recommendation: A, because the 3 projects already run the vitest default.

Decision (Ralf, 2026-12-07): A. node.mk owns the rule.

## Reuse and duplicate text

### 3. The skills-update text stands in 7 places

The same rules for the job skills-update, SKILLS\_TOKEN, CHECKS\_TOKEN, and the dispatch stand in these 7 places:

- skills/r-github-pipeline/templates/ci.yml:22-41 (20 comment lines)
- skills/r-github-pipeline/sdlc.mk:318-336 (19 comment lines)
- README.md:106-117 (section Automatic update)
- skills/r-github-pipeline/references/workflow.md:26-27
- skills/r-github-pipeline/references/makefile.md:60 (row skills-update-ci)
- skills/r-github-pipeline/references/contract.md:11
- docs/requirements/github-pipeline.md, rows [R-175](../requirements/github-pipeline.md#r-175) and [R-183](../requirements/github-pipeline.md#r-183) to [R-185](../requirements/github-pipeline.md#r-185)

Change: make references/workflow.md the owner of the job and references/makefile.md the owner of the target. Cut the template comment to one line that points to workflow.md. Cut the sdlc.mk comment to 3 lines. Cut the README section to one paragraph with a link.

Effect: the header comment of templates/ci.yml has 66 lines and 755 words now. Each of the 10 project ci.yml files carries about 20 of these lines. v0.26.2 changed only such a comment, and workflow-sync then had to merge it into 10 repositories. With a one-line pointer, a doc fix no longer changes the template. This is a new case of the kind that the review of 2026-11-26 named for requirement rows.

### 4. The changed\_tests.py recipe is copied 8 times

The same 3 to 4 recipe lines run `changed_tests.py --print`, print a message when the list is empty, and else pass the list to a test runner. They stand in:

- 4 language templates: r-node/templates/Makefile.node:40, r-jvm/templates/Makefile.gradle:50, r-go/templates/Makefile.golang:57, r-shell/templates/Makefile.shell:54
- 4 project Makefiles: gh-sweep:52, odisee26:142, erechnung:108, cloudsync:54

Only the runner differs: `$(GO) test`, `$(BATS)`, or `$(GRADLE) test` with one `--tests` per name.

Change: test-changed.mk gets a default TEST\_CHANGED\_CMD that runs changed\_tests.py and calls `$(TEST_CHANGED_RUNNER)` with the list. A variable TEST\_CHANGED\_ARG, empty by default, goes before each name, for `--tests` of Gradle. A project then sets one line, such as `TEST_CHANGED_RUNNER = $(BATS)`.

Effect: 3 to 4 lines become 1 line in 8 files. The `|| exit 1` after the command substitution also goes. It is not needed, because TEST\_CHANGED\_RUN in test-changed.mk starts with `set -eu`. gh-sweep already omits it. I read this in the code. I did not run it.

### 5. CURL\_IMAGE is set again in 2 projects

container.mk now gives `CURL_IMAGE ?= docker.io/curlimages/curl:8.17.0` ([R-178](../requirements/github-pipeline.md#r-178)). dashboard Makefile:34-36 and ernaehrung Makefile:24 set the same value again. The dashboard comment above it repeats the text of container.mk.

Change: delete those lines. Effect: 4 lines go in dashboard and 1 in ernaehrung. A later bump of curl in container.mk then reaches both projects. Today the project value would keep the old version. finanzdesk Makefile:61 sets another spelling (`curlimages/curl:8.17.0`) for its own run target. I did not check if finanzdesk still needs it.

### 6. The version sort is copied 5 times

The pipe `sort -t. -k1,1n -k2,2n -k3,3n | tail -n 1` finds the highest MAJOR.MINOR.PATCH in 5 places: sdlc.mk:446 (check-tag), skills.mk:65 and skills.mk:70 (skills-bump), and Makefile:52 and Makefile:54 (release-tag). The strict regular expression for vMAJOR.MINOR.PATCH stands in skills.mk:57, sdlc.mk:439, and sdlc.mk:442.

Change: define SEMVER\_MAX and SEMVER\_RE once in r-project-setup/tools.mk, which sdlc.mk, skills.mk, and the root Makefile all include. Effect: 5 copies of the sort and 3 copies of the regular expression become 1 definition each.

### 7. Two awk programs find the same apm.yml dependency

skills.mk:39-41 (SKILLS\_PINNED\_REF) reads the ref of rbe/ralfskills. skills.mk:75 writes it. Both programs decide where the dependency ends, but with different rules: the writer adds `&& !/rbe\/ralfskills/`, and the reader uses `next`.

Change: one awk program with `-v new=`. An empty value prints the ref, a set value rewrites it. Effect: one scope rule in place of two, so read and write cannot find different lines. tests/test\_skills\_bump.py covers both uses.

### 8. Test helpers are copied in 5 test files

`git_env()` stands in tests/test\_workflow\_sync.py:17, test\_skills\_bump.py:39, test\_skills\_update\_ci.py:84, test\_release\_tag.py:14, and test\_test\_changed.py:20, in 3 variants. FAKE\_APM stands in test\_skills\_bump.py:34 and test\_skills\_update\_ci.py:71, and the second is the first plus 8 lines.

Change: a module tests/support.py with git\_env(author), script(path, text), and one FAKE\_APM with an option for the template edit. Effect: about 40 lines go, and git isolation is defined in one place.

### 9. The bot identity is written twice

`github-actions[bot]` and its noreply address stand in sdlc.mk:387 and Makefile:58-59. Change: one BOT\_NAME and BOT\_EMAIL in tools.mk. Effect: 1 definition in place of 2.

## Small code cleanups

### 10. skills-update-ci does two things in 54 lines

The target skills-update-ci (sdlc.mk:338-392) merges an open update pull request, and else opens a new one. The general rules say that a method does one thing or only composes other methods.

Change: move the two parts into two defines, SKILLS\_UPDATE\_MERGE (sdlc.mk:346-363) and SKILLS\_UPDATE\_OPEN (sdlc.mk:364-392). The target then only checks the branch and calls one of them. Effect: no change of behaviour. Each part is about 25 lines, and a reader follows one at a time. tests/test\_skills\_update\_ci.py stays as it is.

### 11. Four awk calls split one row

sdlc.mk:347-350 start 4 awk processes to cut number, sha, head, and the pending flag from one tab-separated row. sdlc.mk:303-304 in pull-request-merge do the same for 2 fields.

Change: `IFS="$tab" read -r number sha head pending_workflow` with the row as a here-document. Effect: 6 lines become 2, and 6 subprocesses go.

### 12. gh-image is built before the branch check

sdlc.mk:341 runs `make gh-image`. sdlc.mk:344-345 then stop the target when the branch is not the default branch.

Change: swap the two steps. Effect: a run on another branch builds and checks no GitHub CLI image.

### 13. skills-bump checks a value that is always valid

skills.mk:69 checks that the newest tag is vMAJOR.MINOR.PATCH. When SKILLS\_TAG is empty, the sed at skills.mk:65 already keeps only such tags, so the check cannot fail.

Change: run the check only when SKILLS\_TAG is set. Effect: one check runs only where it can fail, and the line says why it exists.

### 14. A comment in test-changed.mk is wrong

skills/r-project-setup/test-changed.mk:11-14 says that a language include can give a default with `TEST_CHANGED_CMD ?=`. But test-changed.mk:19 already sets the variable to empty, so a later `?=` does nothing. node.mk:69 uses `ifeq` for this reason.

Change: the comment names `ifeq ($(strip $(value TEST_CHANGED_CMD)),)`, as node.mk uses it. Effect: the next language skill that follows the comment gets a working default. Finding 4 would remove this need.

## Checked and clean, and not checked

Clean, from reading the code:

- workflow-sync (sdlc.mk:402-419) is 18 lines, uses `git merge-file` once per file, and leaves a file unchanged on a conflict. I found nothing to cut.
- SDLC\_CHECK\_COUNTS (sdlc.mk:201-205) is already shared by pull-request-merge and skills-update-ci. PR #71 made it one definition in place of two inline copies.
- The HTTP smoke check and run and stop moved from templates/Makefile.image into container.mk ([R-178](../requirements/github-pipeline.md#r-178), [R-179](../requirements/github-pipeline.md#r-179)). That removed 25 template lines. dashboard, ernaehrung, and gh-sweep now set `RUN_IMAGE = 1` and keep no own copy.
- The concurrency group and the `if:` lines of templates/ci.yml are the smallest form I found that keeps skills-update out of the job graph within one workflow file.

Not checked:

- I ran no target and no test. The line numbers are from main f08c78c.
- I did not read tests/test\_ci\_template.py, tests/test\_container\_targets.py, and tests/test\_test\_changed.py beyond their helpers.
- I did not reopen the review of 2026-11-26. I used its summary in project memory to skip its findings.
- I did not check if finanzdesk still needs its own CURL\_IMAGE (finding 5).
