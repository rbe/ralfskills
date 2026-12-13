# P12 to P14 are on `main` at 5b42645, but not released. The RalfSkills CI test job fell from 3,196 to 2,405 tokens, and the projects get the change with the next release.

You asked two things: which parts of RalfSkills cost the most tokens for an agent, and whether the TOON files are used and lower the cost. On 13 December 2026 you asked what is left to optimize, and whether the `apt-get` output is solved. Later that day you asked for updates at the current `main` and at 5b42645.

State of this update: RalfSkills `main` at 5b42645, the merge of ralfskills#129, 8 commits after v0.39.0. All 10 projects pin v0.39.0. The sections below keep the earlier measurements as the baseline.

## Update of 13 December 2026, 16:10 UTC, 5b42645

### What 5b42645 changes

5b42645 merges P12, P13, and P14 ([R-2026-12-13-2ws](../requirements/github-pipeline.md#r-2026-12-13-2ws), [R-2026-12-13-3u4](../requirements/project-setup.md#r-2026-12-13-3u4), [R-2026-12-13-pms](../requirements/github-pipeline.md#r-2026-12-13-pms)). No tag holds it yet. The projects pin v0.39.0, so their CI logs are the same as in the section of 15:45 UTC. A project gets the change when you release and its skills update runs.

### Measured at 5b42645

- **RalfSkills CI.** The `test` job of run 49131823983 has 2,405 tokens. The run of 539174e had 3,196. The old log had 25 pull lines of tool images with 800 tokens. The new log has none, because `--quiet` removes them. I counted both logs.
- **Text that an agent reads.** The rules and the new target added 1,255 tokens to six files. `SKILL.md` of `r-github-pipeline` grew from 2,177 to 2,313 tokens, `SKILL.md` of `r-project-setup` from 2,456 to 2,523, and `SKILL.md` of `r-review` from 1,484 to 1,498. `references/makefile.md` grew by 111 tokens. `sdlc.mk` grew by 744 tokens and `container.mk` by 183. An agent reads the makefiles only when it changes them.

### Expected in the projects after the next release

These numbers come from the logs of 15:45 UTC. I did not measure them after a release.

| Change | Tokens less | Where |
| --- | --- | --- |
| P12, smoke output in `build/logs/smoke.log` | 10,877 | each reelbox `build` job, and a few hundred in gh-sweep and cloudsync |
| P13, `--quiet` on `podman run`, `-q` on `podman save` and `podman load` | up to 24,736 | each set of 9 CI runs |
| P14, `make ci-log` | 31,060 to 12,697 for the failed odisee26 job 151067949345 | each failed job that an agent reads |

The CI logs of 9 projects had 175,806 tokens at v0.39.0. P12 and P13 together can remove up to 35,613 of them, or 20 %. P14 does not change the logs on GitHub. It changes what an agent reads.

## Update of 13 December 2026, 15:45 UTC, v0.39.0

### Is the `apt-get` output still a problem?

No. I downloaded the CI logs and counted the output inside each `RUN` step of an image build that installs packages with `apt-get`, `apk`, or `pip`.

- **CI.** That output fell from 58,914 to 488 tokens in 9 projects. The odisee26 `test` job fell from 49,022 to 15,633 tokens. The 488 tokens left are warnings on stderr, not package lines: a `perl` locale warning in odisee26 (192), the `pip` warning about the root user in reelbox (232), and one `debconf` line in gh-sweep, dashboard, and ernaehrung (64).
- **Local machine.** v0.39.0 has P10, so `make image` and `make pod-test` write their output to `build/logs/` and print one line. I read this in `container.mk` on `main`. I did not run a local image build for this update.

The 488 tokens could go with `--root-user-action=ignore --disable-pip-version-check` and a locale in the image. I recommend to leave them, because they are 0.3 % of the CI logs.

### CI logs now

finanzdesk and emailtodisk have no logs, because GitHub billing stops their jobs. For odisee26 and orgme-contract, the newest push run changed only documents and skipped the build and test jobs. So I took the newest run in which the `test` job passed: odisee26 run 49116573857 and orgme-contract run 49121107469.

| Project | Tokens in all jobs, v0.38.0 | Tokens in all jobs, v0.39.0 | Package installs, v0.38.0 | Package installs, v0.39.0 |
| --- | --- | --- | --- | --- |
| odisee26 | 70,998 | 29,105 | 42,052 | 192 |
| cloudsync | 46,251 | 16,412 | 134 | 0 |
| reelbox | 31,384 | 25,863 | 5,754 | 232 |
| dashboard | 26,559 | 23,795 | 2,764 | 16 |
| ernaehrung | 25,346 | 22,749 | 2,764 | 16 |
| erechnung | 21,329 | 21,435 | 0 | 0 |
| gh-sweep | 20,424 | 15,069 | 5,446 | 32 |
| orgme-contract | 16,791 | 16,878 | 0 | 0 |
| ralfskills | 4,524 | 4,500 | 0 | 0 |
| Sum | 263,606 | 175,806 | 58,914 | 488 |

The cloudsync `test` job now has 7,939 tokens. Before P9, its `make coverage` step alone had 32,566.

### What is in the CI logs now

I sorted the 175,806 tokens by the kind of line. The sum of this table is a little higher, because I counted each line alone here.

| Kind of line | Tokens | Share | Source |
| --- | --- | --- | --- |
| `[command]/usr/bin/git ...` lines of the post-job cleanup | 31,075 | 17 % | `actions/checkout`, after each job |
| Image pulls: `Trying to pull`, `Copying blob`, `Writing manifest` | 24,736 | 14 % | `podman run` of a tool image that the runner does not have yet |
| GitHub step headers: `env:`, `shell:`, `##[group]` | 14,566 | 8 % | the `env:` of `ci.yml`, printed for each step |
| Image build steps: `STEP`, `-->`, `COMMIT` | 9,382 | 5 % | `podman build` |
| `podman run` lines | 6,998 | 4 % | the Make recipes |
| Other lines: tests, linters, coverage, help texts | 90,327 | 51 % | the tools |

Two parts of the other lines are large:

- **reelbox smoke check.** `make build` in CI runs the image with no arguments, so `yt-dlp --help` prints 943 lines. That is 10,877 tokens, 42 % of all reelbox jobs. reelbox sets no `SMOKE_ARGS`, so the image runs its default `CMD ["--help"]`. I read this in the log of run 49116544101 and in `container.mk`.
- **Image pulls.** Each job pulls its tool images again. `python:3.13-slim` is pulled 18 times in the 9 runs. `podman run --quiet` and `podman pull -q` suppress the pull progress. Errors still go to stderr. I read the option in `podman run --help` in this cloud session.

### Proposals

| Id | Change | Where | Saving (measured) |
| --- | --- | --- | --- |
| P12 | The smoke check of `image-ci` writes its output to `build/logs/smoke.log`. It prints the log only when the check fails. | `container.mk` | 10,877 tokens in each reelbox `build` job. gh-sweep and cloudsync print short help texts. |
| P13 | Each `podman run` of a tool image in RalfSkills gets `--quiet`, so a pull prints no progress lines. | `tools.mk` and the language makefiles | up to 24,736 tokens in each set of 9 CI runs |
| P14 | The workflow prints fewer lines that an agent does not need: the git cleanup and the step headers. | `ci.yml` | up to 45,641 tokens. These lines come from GitHub, not from Make, and `gh run view --log-failed` shows only the failed step. I recommend to leave it. |

I recommend P12 first. It is one recipe and removes 42 % of the reelbox CI log. P13 is second. It touches many lines, but each change is the same flag.

You accepted P12, P13, and P14 on 13 December 2026. ralfskills#129 builds them, merged as 5b42645, and the projects get them with the next release:

- **P12** is [R-2026-12-13-2ws](../requirements/github-pipeline.md#r-2026-12-13-2ws). In a sample project, a smoke check with 500 lines of output printed one line. A failing smoke check printed its log and failed.
- **P13** is [R-2026-12-13-3u4](../requirements/project-setup.md#r-2026-12-13-3u4). It also adds `-q` to `podman save` and `podman load`, because `image-ci` printed the progress of the saved image too.
- **P14** is [R-2026-12-13-pms](../requirements/github-pipeline.md#r-2026-12-13-pms), built in another way than proposed. The post step of `actions/checkout` runs its git cleanup in every job, and no input of the action stops it. So `make ci-log` writes the log of each failed job without time stamps, step headers, action steps, and that cleanup. For the failed odisee26 job 151067949345, the raw log has 31,060 tokens, and `build/logs/ci-test.log` has 12,697. Both failed tests stay in it. `r-review` runs `make ci-log` when CI fails.

### Other costs that stay

- The full project report of emailtodisk has 139,143 tokens. An agent reads `build/project-gaps.md` first and searches the full report only for a detail.
- 11 repositories in one cloud environment load 22,568 tokens at each session start. That is a setting of the environment, not of RalfSkills.

## What is left, 13 December 2026, 11:45 UTC, v0.38.0

### Is the `apt-get` output solved?

No, not in CI. On the local machine it is solved for the six gates, but not for `make image`.

- **CI.** P4 keeps the full output when `CI` is set. The odisee26 `test` job of run 49100805648 has 49,022 tokens. 33,778 of them are the package install of the LibreOffice image (`webservice/src/main/container/Containerfile`), which a Gradle task builds in `make integration`. I counted this in the downloaded log.
- **Local machine.** `make integration` and the other gates write their output to `build/logs/<target>.log` and print one line. `make image`, `make pod-test`, and `make all` are not wrapped, so a local image build still prints every package line. I read this in `contract.mk` and `container.mk`. A local build prints the lines only when the layer is not in the image cache.

### CI logs now

I downloaded the last green push run of `CI` of 9 projects and counted the tokens after the first `make` step. finanzdesk and emailtodisk have no logs, because GitHub billing stops their jobs.

| Project | Tokens in all jobs | Package installs in image builds | Largest other part |
| --- | --- | --- | --- |
| odisee26 | 70,998 | 42,052 | Gradle output of 4 runs |
| cloudsync | 46,251 | 134 | 32,566 tokens of output in the `make coverage` step |
| reelbox | 31,384 | 5,754 (`pip install`) | |
| dashboard | 26,559 | 2,764 | |
| ernaehrung | 25,346 | 2,764 | |
| erechnung | 21,329 | 0 | |
| gh-sweep | 20,424 | 5,446 | |
| orgme-contract | 16,791 | 0 | |
| ralfskills | 4,524 | 0 | |
| Sum | 263,606 | 58,914 (22 %) | |

An agent reads a CI log when a job fails. `gh run view --log-failed` gives the whole failed step, so the package lines of that step come with it.

The cloudsync `make coverage` step runs every bats file again under kcov, and kcov prints the output of the script under test. That is the help text of `cloudsync` many times. The recipe is from the template `Makefile.shell` of `r-shell`.

### A test of quiet package installs

I built an Ubuntu 24.04 image with `curl` and `ca-certificates` in Podman in this cloud session, in two forms.

| `RUN` line | Lines of output | Tokens |
| --- | --- | --- |
| `apt-get update -qq && apt-get install -y -qq ...` | 95 | 2,698 |
| the same with `> /dev/null` after each `apt-get` | 17 | 540 |
| the same with a package that does not exist | 15 | 560 |

13 lines of each output are warnings of this cloud session. With `> /dev/null`, `apt-get` still prints its error to stderr: "E: Unable to locate package no-such-package-xyz". The build then fails with exit status 100. So the error stays visible, and the package lines go.

### Proposals

| Id | Change | Where | Saving (measured or estimated) |
| --- | --- | --- | --- |
| P8 | Each package install in a Containerfile sends its stdout to `/dev/null`: `apt-get ... > /dev/null`, `apk add -q`, `pip install -q`. Errors stay on stderr. `r-github-pipeline` states the rule, and its templates follow it. | RalfSkills rule and templates; Containerfiles of odisee26 (2), gh-sweep, dashboard, ernaehrung, reelbox, cloudsync, emailtodisk (2), erechnung | 58,914 tokens in each set of CI runs above, 33,778 in the odisee26 `test` job alone. Also the local `make image`. |
| P9 | The coverage recipe of `Makefile.shell` writes the output of each kcov run to `build/logs/kcov-<file>.log`. It prints the log only when kcov fails. | `r-shell` template; cloudsync `Makefile` | about 32,000 tokens in each cloudsync `test` job |
| P10 | `make image`, `make pod-test`, and `make all` use `LOG_RUN` of P4, like the six gates. | `container.mk` | on the local machine, all build output of an image that is not in the cache |
| P11 | CI prints one line for a target that passes, and the full log for a target that fails. | `contract.mk` | the green steps of a CI log. An agent rarely reads green steps, so I recommend to leave it. |

P6 and P7 are still open, and I still recommend to leave them.

I recommend P8 first. It is one rule, and it removes the largest remaining part of the CI logs in every mode. P9 is second. P10 helps only when an agent builds an image locally.

You accepted P8, P9, and P10 on 13 December 2026. ralfskills#122 (released in v0.39.0) adds the rules [R-209](../requirements/github-pipeline.md#r-209), [R-210](../requirements/github-pipeline.md#r-210), and [R-211](../requirements/shell.md#r-211). The projects change their Containerfiles in their own pull requests.

### Other costs that stay

- The full project report of emailtodisk has 139,143 tokens. An agent reads `build/project-gaps.md` first and searches the full report only for a detail.
- 11 repositories in one cloud environment load 22,568 tokens at each session start. That is a setting of the environment, not of RalfSkills.

## Update of 13 December 2026, 10:40 UTC

You accepted P1, P2, P3, P4, and P5. P6 and P7 are not done.

| Id | Pull request | State |
| --- | --- | --- |
| P1 | ralfskills#111 | released in v0.38.0 |
| P2 | ralfskills#111 | released in v0.38.0 |
| P3 | odisee26#124 | merged, active in odisee26 |
| P4 | ralfskills#103 | released in v0.37.0 |
| P5 | ralfskills#111 | released in v0.38.0 |
| P6 | none | open, I recommend to leave it |
| P7 | none | open, I recommend to leave it |

v0.38.0 released P1, P2, and P5 on 13 December 2026, and all 10 projects pin it.

### Measured again

| Cost | 12 December | 13 December | How I measured on 13 December |
| --- | --- | --- | --- |
| What `r-review` reads of the project report, RalfSkills | 31,063 | 1,101 (`build/project-gaps.md`) | I ran the report script of `main`. |
| The same, emailtodisk | 384,506 | 122 | I ran the report script of `main` in the emailtodisk checkout. |
| The same, finanzdesk | 18,073 | 172 | the same |
| The same, odisee26 | 11,173 | 79 | the same |
| Full report, RalfSkills | 31,063 | 31,959 | The map table still names the tests. The file has more rows now. |
| Full report, emailtodisk | 384,506 | 139,143 | The two reviews fell from 129,181 and 129,809 to 5,253 and 5,880 tokens. |
| Full report, finanzdesk | 18,073 | 13,974 | |
| Full report, odisee26 | 11,173 | 8,577 | |
| odisee26 `setup` job in CI | 168,935 | 4,484 | I downloaded the log of the push run of `ee397d3`. The run before #124 had 169,630. |
| odisee26 `test` job in CI | 48,083 | 49,437 | No change. The `apt-get` lines of the image build are still there. |
| `make gates` in RalfSkills, terminal output | 2,702 (before P4) | 1,181 | I ran `make gates` in this cloud session. |
| `CLAUDE.md` and `rules.md` of the 11 repositories | 23,209 | 22,568 | I counted the files. |
| `docs/requirements-index.toon` | 3,830 | 3,612 (141 rows) | I counted the file. |
| All 25 skill bodies | 22,688 | 22,937 | I counted the files. |

A typical feature task in RalfSkills now reads about 27,000 tokens of RalfSkills text and tool output, not 57,000. The gaps file replaces the 31,000 tokens of the full report. This is an estimate from the read steps of the stage skills. I did not record a real task.

### What stays large

- In CI, the jobs print the full output, because P4 keeps the full output when `CI` is set. The odisee26 `test` job still prints 49,437 tokens, and most of it is `apt-get` lines. An agent sees this output only when it reads a CI log.
- The full project report of emailtodisk has 139,143 tokens. The agent reads it only for a detail, with `grep`.
- 11 repositories in one cloud environment load 22,568 tokens at each session start. That is a setting of the environment, not of RalfSkills.

### What you decide

Nothing now. P6 and P7 save less than 2,500 tokens for each task. I recommend to leave them.

## Summary of 12 December 2026

| Rank | Cost | Tokens for one read | Who reads it |
| --- | --- | --- | --- |
| 1 | `build/project-report.md` | 31,063 in RalfSkills, 384,506 in emailtodisk, 18,073 in finanzdesk, 11,173 in odisee26 | `r-review` step 6, through `r-project-report` step 2, and `r-system-state-report` |
| 2 | Output of `make setup` and `make integration` | up to 168,935 (odisee26 setup) and 48,083 (odisee26 test job) in CI | the agent that runs the target |
| 3 | `CLAUDE.md` and `rules.md` of all 11 repositories in this cloud environment | 23,209 at each session start | Claude Code, before the first message |
| 4 | `docs/requirements-index.toon` | 3,830 | `r-plan` step 1, in RalfSkills only |
| 5 | The 6 check skills | 2,432, read two times in one task | `r-plan` step 2 and `r-review` step 1 |
| 6 | All skill bodies together | 22,688 (25 skills) | one stage skill at a time; a feature task loads about 11,500, with the check skills read two times |
| 7 | `CLAUDE.md`, `rules.md`, and the 25 skill descriptions of one repository | 3,037 in RalfSkills, 4,478 in emailtodisk | Claude Code, before the first message |

A typical feature task in RalfSkills reads about 57,000 tokens of RalfSkills text and tool output. The project report is 31,000 of them, or 54 %. I estimated the task from the read steps of the stage skills. I did not record a real task.

TOON: the 3 index files are used, and they replace much larger reads. The index of the requirements has 3,830 tokens. The 20 requirement files that it replaces have 25,341 tokens. The TOON form itself is only 5 % to 19 % smaller than the same table in Markdown.

## How I measured

- I counted tokens with the public tokenizer `Xenova/claude-tokenizer` from Hugging Face. That is an older Claude tokenizer. The tokenizer of current models can give up to about 35 % more tokens for the same text. The ranking does not change. I also give bytes where they help.
- I read each `SKILL.md` to find which file a step reads.
- I ran `make project-report TOOLS=host` in ralfskills, emailtodisk, finanzdesk, and odisee26. The target writes only `build/`.
- I downloaded the logs of the last green push run of `CI` on the default branch of 6 repositories with `gh api`. I removed the time stamps and counted the part after the first `make` step.
- Prices are from the Claude API reference that is cached in Claude Code, dated 2026-11-03. I did not check them on the web.

## 1. The project report

`make project-report` writes `build/project-report.md`. `r-review` step 6 runs `r-project-report`, and step 2 of that skill says "Read `build/project-report.md`". `r-review` step 7 needs only the list "Ids with no test". I read this in the skills.

| Repository | Tokens | Bytes | Requirements map | Architecture review | Development review |
| --- | --- | --- | --- | --- | --- |
| ralfskills | 31,063 | 94,590 | 26,945 | 1,701 | 2,391 |
| emailtodisk | 384,506 | 1,073,700 | 125,490 | 129,181 | 129,809 |
| finanzdesk | 18,073 | 55,430 | | | |
| odisee26 | 11,173 | 36,488 | | | |

The cost comes from the text "Proved by:". Each ADR or requirement lists the names of all tests that prove it, on one line. The emailtodisk report has lines of 65,000 bytes. The three sections repeat the same test names, so emailtodisk lists its 4,207 tests three times. The list "Ids with no test" in emailtodisk is 3 lines.

The Read tool of Claude Code reads about 25,000 tokens in one call. An agent therefore cannot read the emailtodisk report in one call. It must read it in parts or search it. I know the limit from the tool description. I did not test it with this file.

Each turn after the read sends the file again as context. A cached read of input costs 10 % of the normal input price (for Opus 5.5, $0.20 instead of $4 for one million tokens). So the cost of a large read grows with each later turn of the same session.

## 2. Output of Make targets

The agent sees all output of a Make target that it runs. I measured the CI logs as a substitute for a local run.

| Job | Tokens after the first `make` step | Largest part |
| --- | --- | --- |
| odisee26 setup | 168,935 | 153,150 tokens of Gradle dependency trees |
| odisee26 test | 48,083 | 28,001 tokens of `apt-get` lines in the image build of `make integration` |
| emailtodisk setup | 51,265 | 15,144 tokens of `apt-get` lines |
| gh-sweep build | 10,043 | 4,570 tokens of `apt-get` lines |
| dashboard test | 9,264 | 2,064 tokens of echoed `podman run` commands |
| erechnung test | 7,987 | 2,991 tokens of echoed `podman run` commands |
| ralfskills test | 3,023 | |

- odisee26: the target `_setup` in its `Makefile` runs `:dependencies` for 4 Gradle projects and prints each tree. The template `Makefile.gradle` of `r-jvm` sends that output to `/dev/null`. This is a divergence of odisee26, not of RalfSkills.
- An image build prints each `apt-get` package line. A local run builds the image again only when its file changed, so a local run prints these lines less often than CI. I assume this from the image cache. I did not run it locally.
- Make prints each recipe line that has no `@`. A `podman run` line of the language includes is 1,000 to 1,900 bytes. A `make gates` run echoes 2 to 4 of them, which is 600 to 3,000 tokens.

## 3. What Claude Code loads before the first message

| Part | RalfSkills | emailtodisk |
| --- | --- | --- |
| `CLAUDE.md` | 357 | 1,728 |
| `rules.md` (imported by `CLAUDE.md`) | 1,258 | 1,288 |
| Name and description of each skill | 1,422 (25 skills) | 1,462 (26 skills) |
| Sum | 3,037 | 4,478 |

This is small for one repository. But this cloud environment has 11 repositories. Claude Code loads the `CLAUDE.md` of each, and each imports its own copy of `rules.md`. That is 23,209 tokens at each session start. I counted the files. I saw the 11 files in the context of this session.

The 4 guard hooks write no text into the context unless they refuse a command. `hooks/r-guards.json` is not in the context.

## 4. Skill bodies and references

A stage skill loads its body when it starts. It reads a reference only when a step says so.

| Skill | Body | References (Markdown) |
| --- | --- | --- |
| r-project-setup | 2,447 | 7,384 (`makefile.md` alone 4,756) |
| r-github-pipeline | 2,042 | 9,516 (`makefile.md` 4,350, `workflow.md` 2,533) |
| r-record | 1,694 | 4,499 |
| r-review | 1,387 | 723 |
| r-system-state-report | 1,373 | 194 |
| r-onboard | 1,078 | 155 |
| r-plan | 1,054 | 0 |
| r-develop | 1,009 | 0 |
| r-release | 949 | 0 |
| 6 check skills | 285 to 601 each, 2,432 together | 0 |
| 5 language skills | 565 to 880 each | 1,049 to 2,919 each |

The bodies are short. The two `makefile.md` files are the largest references. An agent reads them only in setup mode or when a target fails.

## 5. TOON files

**Are they used?** Yes. `make toon` writes 3 files. `r-plan` step 1, `r-develop` steps 2 and 3, `r-review` steps 1 and 2, and `rules.md` tell the agent to read them. I read this in the skills.

| File | Rows | Tokens | Replaces |
| --- | --- | --- | --- |
| `docs/skill-index.toon` | 11 | 229 | the frontmatter of 25 skills |
| `docs/requirements-index.toon` (RalfSkills) | 151 | 3,830 | 20 files in `docs/requirements/`, 25,341 tokens |
| `docs/adr/index.toon` (emailtodisk) | 18 | 985 | 18 ADR files, 13,625 tokens |
| `docs/adr/index.toon` (finanzdesk) | 28 | 1,323 | 28 ADR files, 57,719 tokens |

The index lowers the cost because the agent opens only the ADRs or rows that the change touches. That saves 85 % to 98 % against reading all of them. This saving comes from the index, not from the TOON format.

**Does the TOON format lower the cost?** A little. I wrote the same rows in 7 forms and counted them.

| Form | skill-index | requirements-index | emailtodisk ADR index | finanzdesk ADR index |
| --- | --- | --- | --- | --- |
| TOON | 229 | 3,830 | 985 | 1,323 |
| CSV | 222 | 3,825 | 978 | 1,316 |
| Markdown table | 284 | 4,144 | 1,037 | 1,448 |
| JSON, rows as arrays | 247 | 3,982 | 1,015 | 1,393 |
| JSON, rows as objects | 352 | 5,479 | 1,238 | 1,727 |
| JSON, indented | 590 | 8,204 | 1,612 | 2,297 |
| YAML list | 366 | 5,486 | 1,247 | 1,770 |

- TOON is equal to CSV (0 % to 3 % more).
- TOON is 5 % to 19 % smaller than a Markdown table. For the requirements index, that is 314 tokens for each read.
- TOON is 20 % to 61 % smaller than JSON with objects or indented JSON.
- I did not measure whether an agent reads TOON as correctly as Markdown. TOON is newer and less common in training text than Markdown or CSV.

The columns cost more than the format. In `docs/requirements-index.toon`, the column `owner` is the file name without `.md`, so the column `file` repeats it. Without `file` the index has 2,473 tokens (−35 %). Grouped by owner, with the status written only for the 2 planned rows, it has 1,646 tokens (−57 %).

## 6. Subagents and models

`rules.md` says: Fable or Opus discusses, plans, orchestrates, and reviews. Sonnet implements normal work. Haiku implements mechanical work. No skill starts a fixed number of subagents. Only `r-system-state-report` starts one subagent, the cold reader, which receives only the report.

| Model | Input, $ per million tokens | Output, $ per million tokens |
| --- | --- | --- |
| Fable 5.2 | 8.00 | 40.00 |
| Opus 5.5 | 4.00 | 20.00 |
| Sonnet 5.5 | 2.00 | 10.00 |
| Haiku 5.5 | 0.10 | 0.50 |

- Fable 5.2 costs two times Opus 5.5 for each token. The rule gives the choice between them to the agent.
- Each subagent starts with its own context. In this cloud environment that includes the 23,209 tokens of section 3. I assume this from how Claude Code loads `CLAUDE.md`. I did not measure a subagent.
- The rule "The reviewing model runs the checks itself" is correct for quality. It means that the reviewer reads the gate output a second time.

## Proposals

| Id | Change | Where | Saving (estimate) |
| --- | --- | --- | --- |
| P1 | `make project-report` also writes `build/project-gaps.md` with only the 3 gap lists. `r-review` and `r-project-report` read that file. The full report stays for a person. | `r-project-report`, `r-review` | 30,000 tokens for each review in RalfSkills, about 380,000 in emailtodisk |
| P2 | The report names each test once, in the requirements map. The two review sections give the number of tests, not the names. | `r-project-report` script | 2/3 of the report: emailtodisk from 384,506 to about 130,000 |
| P3 | odisee26 `_setup` sends the Gradle trees to `/dev/null`, as the `r-jvm` template does. | odisee26 `Makefile` | about 150,000 tokens for each `make setup` |
| P4 | Image builds and long tool runs write their full output to `build/logs/<target>.log`. The terminal shows the last 30 lines when the target fails, and one line when it passes. The `podman run` lines of the language includes get `@`. | `r-project-setup`, `r-github-pipeline`, language includes | 2,000 to 30,000 tokens for each run that builds an image |
| P5 | The Agents section names Opus as the default orchestrator and Fable only when the owner asks. | `rules.md` | 50 % of the orchestration price for each token |
| P6 | Drop the column `file` from `docs/requirements-index.toon`. | `r-record` `index.mk` and script | 1,357 tokens for each `r-plan` in RalfSkills |
| P7 | Put the 6 check skills into one skill file. | the 6 check skills | about 1,000 tokens for each task |

A cloud environment for one repository, instead of one for all 11, would save about 20,000 tokens at each session start. That is a setting of the environment, not of RalfSkills.

I recommend P1, P2, P3, and P4 first. P1 alone saves more than all other proposals together for each review.
