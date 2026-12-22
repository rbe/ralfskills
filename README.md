# ralfskills

Skills for [Microsoft APM](https://github.com/microsoft/apm). This repository is a [skill collection](https://microsoft.github.io/apm/reference/package-types/#skill-collection-skillsnameskillmd): each skill is `skills/r-<name>/SKILL.md`. There is no `SKILL.md` at the repository root, so APM does not treat the repository as one skill.

Install so the files land in `.claude/skills/`. That is the APM target `claude`. Make includes `project.mk` from that path, or `sdlc.mk` when `r-github-pipeline` is installed. `CLAUDE.md` is the only entry file in a project that uses these skills.

## How the parts work together

![The agent reads CLAUDE.md and loads a skill. The skill tells the agent to type make targets and Git commands. Make runs every tool in a Podman image, or from PATH in host mode. r-record writes the board and the glossary under docs. A Git push passes the pre-push hook and starts the GitHub workflow, and the workflow runs the same make targets. make run starts the image in a pod, and make pod-test tests it in a test pod. make all runs clean, setup, build, image, and install. The workflow updates the skills every night, and when the collection gets a new tag. APM also installs ten agents into .claude/agents/, and r-develop and r-review start them.](docs/diagrams/collection-map.svg)

An agent reads `CLAUDE.md`, loads the skill that the task needs, and types only `make` and Git. Make runs every tool in a Podman image. GitHub Actions runs the same Make targets. The orange box is the one point that every command passes. So a gate gives the same result on a laptop and on GitHub. The dashed arrow means that the makefiles come from the installed skills.

1. You ask for a change. The agent reads `CLAUDE.md`, which holds the general rules and the names of the skills.
2. `r-plan` asks you questions, one at a time, and names the boundary of the change. A request that names a file or a failing test starts at `r-develop`.
3. `r-develop` changes the code and the tests with the language skill. It runs `make coverage` and `make test-changed` for fast feedback. `r-review` runs `make gates` once: the six gates, then a stamp `build/gates.ok`. `make setup`, `make gates`, and `make test-changed` install a git pre-push hook. The hook refuses a push when the stamp is missing, or when the pushed commit differs from the stamped content outside the board files. Each target starts a Podman image. On a machine without Podman, such as a cloud session, `TOOLS=host make setup` installs the pinned tools, and `TOOLS=host` runs them from `PATH`.
4. `r-review` checks the change against the accepted rules of the board. `make pull-request` closes the task on the branch, pushes it, and opens the pull request. The push starts the workflow, and the workflow runs the same targets.
5. You test the pull request. `r-release` reads the result with `make ci-status` and merges the branch into the default branch when CI passed.
6. In each stage, `r-record` writes the ids and the board documents under `docs/`.

The diagram is `docs/diagrams/collection-map.svg`. A change that alters what it shows updates it in the same commit.

## Skills

The skills are the folders under [`skills/`](skills/). Each folder has a `SKILL.md` whose `description` says what the skill covers and when to use it. `CLAUDE.md` names the stages, the other skills, the language skills, and the subskills.

The `name` in each skill's frontmatter matches its directory. A project installs the stages, `r-record`, `r-project-setup`, `r-project-report`, the language skills it uses, and the subskills it wants. It installs `r-github-pipeline` when it publishes through GitHub.

`r-project-setup` and `r-github-pipeline` each have setup mode and report mode, written in the skill. Setup mode changes only what is missing or off the contract. Report mode names what matches and what is missing, and it changes nothing.

The rules that hold for every skill stand once, in the `<general_rules>` block of `skills/r-project-setup/rules.md`: the interface, the start of a task, the board, and the gates. That file also holds the Agents section and the communication contract. Each `CLAUDE.md` imports it with one line `@<path>/rules.md` and keeps no copy. Each `SKILL.md` starts with the line ``The general rules in `CLAUDE.md` apply.`` and states only what the skill adds. The body is XML tags: `purpose`, `steps`, `rules`, `output`, and `references`, with `mode` for a skill that has modes, and `questions` and `checks` for a subskill. A table, a sample, or a rule for one condition is in `references/` beside the skill. The agent reads such a file only when a step names it.

`make toon` writes the ADR index and the skill index for a product repository. In this collection it writes `docs/requirements-index.toon`, with the file and the owner of each row, and the skill index, and it does not create `docs/adr/`. `project.mk` and `sdlc.mk` include these targets from `r-record` when the skill is installed, and `make setup` runs `make toon` after `make doctor`. Git holds only the skill index, so an agent reads it without a run. Git does not hold the ADR index and the requirements index, and an agent runs `make toon` before it reads them. `make test` runs `make toon-check`, which fails when the committed skill index differs from what `make toon` writes. Every Python command, including a one-off `make py ARGS='...'`, runs in Podman on the machine where Make runs. Set `PYTHON_IMAGE` before the include to pick the version. The host does not need Python.

## Which skill uses which skill

![Skill dependencies. r-onboard uses r-github-pipeline, r-project-setup, and r-record. r-component-upgrade uses r-plan and the language skills. r-board-merge uses r-board-merge-report. r-system-state-report uses r-project-report. r-plan and r-review read the check skills. r-develop uses the language skills. r-review also uses r-project-report and r-github-pipeline. r-release uses r-github-pipeline. Makefiles of the language skills, r-github-pipeline, r-record, r-project-report, and r-board-merge-report include makefiles of r-project-setup. r-skills-review uses no other skill. r-adoption-report and r-token-cost-report use no other skill. r-develop gives work to the agents r-implementer and r-mechanical. r-review starts r-reviewer, r-log-reader, and the six check agents.](docs/diagrams/skill-dependencies.svg)

An arrow goes from a skill to a skill that it needs. A solid arrow means that a step of the skill reads or invokes the other skill. A dashed orange arrow means that a makefile includes a file of the other skill, or a recipe runs its script. A dashed arrow with two heads means that each skill uses a file of the other. Most skills ask `r-record` for ids and board documents, so a badge R replaces those arrows. A badge S marks a skill whose step invokes `r-project-setup`.

1. `r-onboard` runs `r-project-setup` and `r-github-pipeline`, then asks `r-record` to write the rules that the project follows.
2. `r-component-upgrade` reads `references/upgrade.md` of the language skill. A major version step runs `r-plan` first.
3. `r-plan` asks the questions of each check skill, and `r-review` runs its checks, as `docs/skill-index.toon` lists. `r-develop` invokes the language skill of the files in hand.
4. `r-review` runs `make project-gaps` of `r-project-report` and reads the contract reference of `r-github-pipeline`. `r-release` invokes `r-github-pipeline` when delivery changes.
5. `r-board-merge` applies the findings of `r-board-merge-report`. `r-system-state-report` runs `make project-gaps`. `r-adoption-report` and `r-token-cost-report` use no other skill.
6. `sdlc.mk` of `r-github-pipeline` includes `project.mk` of `r-project-setup`. Each Makefile template of a language skill includes `project.mk`, and its coverage command runs a script of `r-project-report`.
7. `project.mk` includes `report.mk`, `index.mk`, and `merge-report.mk` when their skill is installed. Each of these files includes a makefile of `r-project-setup`.
8. `r-develop` gives a brief to the agent `r-implementer` or `r-mechanical`. `r-review` gives the diff to `r-reviewer`, a failed build log to `r-log-reader`, and starts the six check agents in parallel. Each check agent loads its check skill.

The diagram is `docs/diagrams/skill-dependencies.svg`. A change that alters what it shows updates it in the same commit.

## The cycle

A request goes through `r-plan`, `r-develop`, `r-review`, and `r-release`. A new or vague request starts at `r-plan`. A fix that names a source file, a failing test, or a roadmap defect starts at `r-develop`. `r-review` pushes the slice on one branch and opens the pull request with `make pull-request`, which first closes the task on that branch. `r-release` merges it into the default branch when CI passed. With `r-github-pipeline` installed, that merge publishes.

![You bring an idea to plan. The stages r-plan, r-develop, r-review, and r-release follow in order. r-plan, r-develop, and r-review ask r-record to write the board: the roadmap, the history file, the rules, and the glossary. r-develop writes code and tests. A test names the rule that it proves, and make test checks that line.](docs/diagrams/board-map.svg)

A product repository keeps three kinds of document beside the code. The roadmap lists the things to do. The rules say what must hold. The history reports what was done. The code and the tests are the current state. An arrow from a stage or from `r-record` is a write. Each stage box names what the stage reads. A stage never writes a board document itself. It asks `r-record`.

1. Idea. You name a feature, a defect, or an open question. `r-plan` asks `r-record` for a roadmap file in `docs/roadmap/`. A large item gets a detailed plan in `docs/proposals/`.
2. Plan. `r-plan` reads the roadmap and the rules and asks you one question at a time. It names the slice: what changes, who owns the state, and which pattern applies. `r-record` starts the history file with the Plan section.
3. Decide. If the plan makes a choice that must hold later, `r-record` writes it as a rule: a requirement row, a sentence in a fitting ADR, or a new ADR.
4. Implement. `r-develop` reads the rules, writes the code, and writes the tests. Each test names the rule that it proves in a line `id:`. The history file gets the Develop section.
5. Review. `r-review` runs the gates and the installed checks and compares the change with the rules. A finding goes to the history file. A defect that stays open becomes a new roadmap row.
6. Close and release. `r-review` runs `make pull-request`, which closes the slice on the branch before it opens the pull request. `make history-close` of `r-record` gives the history file the status `closed` and deletes the roadmap row and the proposal. It refuses a history file over 150 words. After your test, `r-release` merges the branch when CI passed. Only `r-board-merge` deletes a closed history file, and only when the owner chooses it.

The diagram is `docs/diagrams/board-map.svg`. A change that alters what it shows updates it in the same commit.

`r-record` writes every board document. Each document has one job:

| Document | Holds |
| --- | --- |
| `docs/roadmap/<id>.md` | The things to do, one file each: id, title, kind (feature, defect, or question), and proposals. A row is not done. `r-record` deletes the file when the slice closes. `make roadmap` prints all files as one table |
| `docs/proposals/<id>.md` | The detailed plan of one roadmap row |
| `docs/adr/` and `docs/requirements/` | The rules in force. A product repository keeps ADRs and may keep requirement rows. This collection keeps only `docs/requirements/`, one file `<skill>.md` for each skill that owns rows, and `collection.md` for the rows with no owning skill. A row is `planned` (open work) or `in force`. `make req ID=R-45` prints one row, and `make req Q=<word>` finds rows |
| `docs/history/<id>.md` | The report of one slice. It is complete at any time and holds nothing that waits for a decision or for work |
| Code and tests | The current state. A test names the rule it proves with `id:` |

A choice that must hold becomes a requirement row, a sentence in an ADR, or a new ADR, as `r-record` decides. `r-develop` and `r-review` open each accepted ADR that names a skill the slice uses, so an agent follows the rules of this one project. Each id in a document is a link to its item, written by `make links`.

## How a project is built, tested, and delivered

A person and an agent type only `make` and Git. Make runs every other tool in a Podman image, so the host needs only Make, Git, and Podman ([R-75](docs/requirements/project-setup.md#r-75)). Only a target that `HOST_TARGETS` names runs a tool on the host ([R-2026-12-22-63v](docs/requirements/project-setup.md#r-2026-12-22-63v)). A laptop and GitHub run the same targets:

| Step | Command | What it does |
| --- | --- | --- |
| 1 | `make setup` | Checks Make, Git, and Podman with `make doctor`. Builds the tool image when the project has `tools/Containerfile`. Installs the dependencies |
| 2 | `make build` | Writes the tested output, such as a binary, a JAR, or a bundle, to `build/dist` |
| 3 | `make test-changed` and `make coverage` | Run the tests that cover the diff, and report the lines that the change touched. `r-develop` uses them for fast feedback |
| 4 | `make gates` | Runs the six gates `editorconfig`, `format`, `lint`, `test`, `integration`, and `coverage`, then writes the stamp `build/gates.ok`. `r-review` runs it once. If the project sets `POD_TEST_CMD`, `make integration` also runs `make pod-test`: the tests run against the image and its members in the pod `NAME-test-pod` ([R-191](docs/requirements/github-pipeline.md#r-191)) |
| 5 | `git push` | The pre-push hook refuses the push when the stamp is missing, or when the pushed content differs from the stamped content outside the board files. The push starts `.github/workflows/ci.yml` |
| 6 | `make image` | Builds the local image `localhost/NAME:local` from `build/dist`. The Containerfile compiles nothing ([R-202](docs/requirements/github-pipeline.md#r-202)) |
| 7 | `make run` or `make install` | `make run` starts the local image in a pod. `make install` writes the launcher `~/.local/bin/NAME`, which runs the image with Podman |
| 8 | `publish-container` on GitHub | A person starts it with `workflow_dispatch`. It pushes `ghcr.io/OWNER/NAME` with the tags `<X.Y.Z>-<run>` and `latest`, for linux/amd64 and linux/arm64 |

The workflow has the jobs `setup`, `build`, `test`, `docs` (optional), `publish-container`, and `report`. `build` and `test` run side by side after `setup`. Each job runs one `make` target, so a gate gives the same result on GitHub and on a laptop. `publish-container` needs `build` and `test`. It runs only when a person starts it, or on a push to the default branch when the repository variable `AUTO_PUBLISH` is `true`. The reason is the GitHub quota of storage, artifacts, and minutes. [`references/workflow.md`](skills/r-github-pipeline/references/workflow.md) of `r-github-pipeline` owns these rules.

A product delivers its container image and the launcher that runs it ([R-202](docs/requirements/github-pipeline.md#r-202)). A library delivers a Git tag or a package ([R-42](docs/requirements/github-pipeline.md#r-42)). The launcher runs the image of the variable `<NAME>_IMAGE`, else `localhost/NAME:local`, else `ghcr.io/OWNER/NAME:latest`. So a laptop runs a published image without a build, after one `podman pull`. A private package needs `podman login ghcr.io` first.

## Images, tool images, and install

A project is installable with `make setup && make build && make install`, and usable through its container image. Versions 0.33.0 to 0.35.1 fix one way to build, tag, install, and run the images ([R-198](docs/requirements/github-pipeline.md#r-198), [R-199](docs/requirements/project-setup.md#r-199), [R-200](docs/requirements/project-setup.md#r-200), [R-201](docs/requirements/github-pipeline.md#r-201)).

- `make image` tags only the local image `LOCAL_IMAGE` (default `localhost/NAME:local`, NAME in lower case). It never tags a version or the registry name `IMAGE`. `make run` runs `LOCAL_IMAGE`. Only `make publish-container` on GitHub pushes `ghcr.io/OWNER/NAME` with the tags `<X.Y.Z>-<run>` and `latest`, for linux/amd64 and linux/arm64. The variable `CI_IMAGE`, the tag `:ci`, and `LOCAL_VERSION` are gone.
- A project sets `IMAGE_FROM_DIST = 1` to take the defaults for an image that holds only `build/dist`: `IMAGE_CONTEXT`, `CONTAINERFILE`, `IMAGE_PREPARE`, and `PUBLISH_PREPARE` ([R-2026-12-22-s6z](docs/requirements/github-pipeline.md#r-2026-12-22-s6z)).
- A container serves https only and listens on 8443 by default. `make run` and the launcher bind `HOST_PORT`, which the project sets in its own `Makefile`, from 8444 on, so no two projects share a port ([R-115](docs/requirements/github-pipeline.md#r-115)). `HOST_PORT` has no default. No project binds host port 8080 or 8443: they stay free for other projects in development and test. [`references/ports.md`](skills/r-github-pipeline/references/ports.md) of `r-github-pipeline` holds the port rules.
- A project with `tools/Containerfile` has one tool image for every language: `tool-image.mk` of `r-project-setup` builds `localhost/NAME-tools:CHECKSUM`, and the contract targets build it first. A language runner uses `$(TOOL_IMAGE)`. `TOOL_IMAGE_TAR` is the file of the CI cache, and `templates/ci.yml` caches it in plain steps. `GRADLE_CONTAINERFILE`, `GRADLE_IMAGE_TAR`, `GRADLE_IMAGE_BUILD_ARGS`, and the target `gradle-image` are replaced by `TOOL_CONTAINERFILE`, `TOOL_IMAGE_TAR`, `TOOL_IMAGE_BUILD_ARGS`, and `tool-image`. The Containerfile moves from `gradle/` to `tools/`.
- `PODMAN_SOCKET`, `PODMAN_SOCKET_ARGS`, and the target `podman-socket` are in `tools.mk` of `r-project-setup`, no longer in `jvm.mk`. A project adds `$(PODMAN_SOCKET_ARGS)` to `NODE_RUN_ARGS`, `PYTHON_RUN_ARGS`, `GO_RUN_ARGS`, `GRADLE_RUN_ARGS`, or `TOOL_RUN_ARGS`.
- A project with no native install sets `INSTALL_LAUNCHER = 1`. `make install` then writes the launcher `PREFIX/bin/IMAGE_NAME` (the name in lower case), and `make uninstall` removes it. `make install` builds no image: `make image` stays a separate step. The launcher runs the image of the variable `<NAME>_IMAGE`, else `LOCAL_IMAGE`, else `IMAGE:latest`. `LAUNCH_ARGS` adds `podman run` arguments, and an empty `HOST_PORT` publishes no port. A mount of `$PWD` takes `--security-opt label=disable` and no `:Z`.
- `make all` runs `make clean`, `make setup`, `make build`, `make image`, and `make install` in that order and stops at the first failure. It leaves out `image` without `PUBLISH_IMAGE = 1` and `install` without `INSTALL_LAUNCHER = 1`. `ALL_STEPS` replaces the list ([R-208](docs/requirements/github-pipeline.md#r-208)).
- `make launcher-check` runs the launcher under bash 3.2, the `/bin/sh` of macOS, and `make image-ci` runs it ([R-203](docs/requirements/github-pipeline.md#r-203)).

## Start

The host needs GNU Make 3.81 or newer, Git, and Podman. It needs no other tool: no APM, no Python, no GitHub CLI, and no Homebrew. Every other tool runs in a Podman image behind a Make target.

1. Add the `apm.yml` below. Then run this one line in the root of the project. It runs APM in a Podman image and installs the skills. The project has no Makefile before the skills are on the machine, so this line is the only command that is not `make` or `git`.

   ```sh
   podman run --rm -v "$PWD":/work:Z -w /work docker.io/library/python:3.13 sh -c 'pip install -q --root-user-action=ignore apm-cli==0.39.4 && apm install'
   ```

   Behind a proxy with its own CA, add `-v <CA file>:/ca.crt:ro -e GIT_SSL_CAINFO=/ca.crt -e SSL_CERT_FILE=/ca.crt` to the `podman run` arguments. For a private repository, add `-e GITHUB_APM_PAT`. These flags change only that one line. `PODMAN_NET_ARGS` holds the same arguments for the Make targets.

2. Tell the agent: `report and integrate`. The [r-onboard](skills/r-onboard/SKILL.md) skill carries the order, for a new project and for an existing one.

`r-onboard` does these steps, and each one is a skill that you can also start alone:

1. It checks that Make, Git, and Podman run on the machine, with `make -f .claude/skills/r-project-setup/doctor.mk doctor`. Once the Makefile has the include, `make doctor` is the same check, and `make setup` runs it first.
2. It reads the project: the language, the remote, and the tests. It asks you only what the files do not tell, such as how the project ships.
3. It runs `r-project-setup` in report mode, then in setup mode. Setup mode asks how the project ships, copies the Makefile template of the language, and runs the tooling target of that language: `make node-tooling`, `make python-tooling`, `make jvm-tooling`, `make go-tooling`, or `make shell-tooling`. It writes `CLAUDE.md`, `.editorconfig`, and `.gitignore`, and commits with `.claude/skills/`, `apm.yml`, and `apm.lock.yaml`.
4. When the project publishes through GitHub, it runs `r-github-pipeline`: one workflow, a `Containerfile`, and the targets of the pipeline.
5. It records each rule the project already follows as an ADR or a requirement row, and gives each existing test the `id:` of the row it proves.
6. It runs every gate. It stops when one fails.

Then the first slice starts with `r-plan`. From here on, a person and the agent type only `make <target>` and Git commands. A typed tool of POSIX `sh`, such as `tail` or `grep`, may only shorten or search output, and writes no file.

### Set up

The communication contract in `rules.md` holds only what this collection adds. The general system prompt of [rbe/system-prompt](https://github.com/rbe/system-prompt) holds the general rules on how an agent writes to the user. Each person who works with an agent installs it once, for the person and not for the project:

1. In Claude Code on your machine, run these two commands in a shell. The plugin applies the prompt as an output style in every session.

   ```sh
   claude plugin marketplace add rbe/system-prompt
   claude plugin install styles@rbe-system-prompt
   ```

   If you installed the plugin under its old name `general-system-prompt`, remove it with `claude plugin uninstall general-system-prompt@rbe-system-prompt` and install `styles`. The plugin applies the style `styles:general`.

2. For sessions in the cloud, add the marketplace `rbe/system-prompt` on claude.ai under Customize > Plugins, and turn on `styles`. A cloud session ignores a marketplace that `.claude/settings.json` of a project names, so a project setting does not reach it.

3. If your claude.ai personal instructions hold an older copy of the prompt, replace it with the current prompt or remove it. Two versions would then not apply at once.

An output style reaches the main session only, not a subagent. The plugin `write-prompt` of the same marketplace is optional. It checks a prompt that you write by hand.

## Update

This collection has tags named `vMAJOR.MINOR.PATCH`. A project that wants a fixed version sets `ref: v0.1.0` under the `git:` line of `apm.yml`. Without `ref`, APM follows the default branch and prints a warning.

To take a newer version:

1. Change `ref` to the new tag. Skip this step when the project has no `ref`.
2. Run `make skills-update`. `make skills-update DRY_RUN=1` shows the plan and changes nothing. The target runs `apm update --yes` in Podman, so it asks no question. `APM_VERSION` and `APM_IMAGE` in `tools.mk` of `r-project-setup` pin APM, and every project uses that one version. `apm install --update` is deprecated since APM 0.36.1.
3. Run `make toon` and `make links`, because a new skill can add rows to the indexes and the links. Commit the skill index.
4. Run the gates of `CLAUDE.md`, and `make ci` when the project has a workflow.
5. Commit `.claude/skills/`, `apm.yml`, and `apm.lock.yaml` together, on the default branch.

APM 0.36.1 does not overwrite a skill file that a person changed in `.claude/skills/`. If such a file exists, `make skills-update` fails and names the file. Restore the file with `git restore <file>`, then run the target again. The target can also refuse when `.claude/skills/` holds files that APM did not install. APM calls them unmanaged. Run `make apm ARGS='install --force'`. That overwrites those files with the files of the collection. Keep project rules in a project skill or in `CLAUDE.md`, not in an installed file. A new Makefile template does not change the `Makefile` of the project. Run `r-project-setup` in report mode to see what a new version adds.

A project that still has `docs/ids.yaml` or a table in `docs/ROADMAP.md` uses the old board. Run `make board-migrate` once and commit the result. It writes one file in `docs/roadmap/` for each roadmap row, deletes `docs/ROADMAP.md` and `docs/ids.yaml`, and rewrites the links. Each old id stays valid. Until then, `make ids` fails only on a repeated id, so the old board still passes.

### Automatic update

A project that publishes through GitHub follows the newest tag without a person. The job `skills-update` of `ci.yml` runs `make skills-update-ci` every night at 05:17 UTC, and on `workflow_dispatch` with the job `skills-update`. It merges the open pull request `Update RalfSkills to vX.Y.Z` when every check passed, or it opens one when a newer tag exists. The job `skills-merge` merges that pull request at the end of its own CI run, so the merge does not wait for the next scheduled run. The owner of a project does 3 things once:

- Turn on the repository setting "Allow GitHub Actions to create and approve pull requests".
- Optional: add the repository secret `SKILLS_TOKEN`, a fine-grained token with Contents, Pull requests, Actions, and Workflows read and write. Without it, a change of the workflow template waits for a person.
- Optional: set the repository variable `SKILLS_AUTO_MERGE` to `false`, so that a person merges each update.

[`references/workflow.md`](skills/r-github-pipeline/references/workflow.md) of `r-github-pipeline` owns the rules of the job. [`references/makefile.md`](skills/r-github-pipeline/references/makefile.md) of `r-github-pipeline` owns the targets `skills-update-ci` and `workflow-sync`, and [`references/makefile.md`](skills/r-project-setup/references/makefile.md) of `r-project-setup` owns `skills-bump`. After a manual `make skills-bump`, run `make workflow-sync` before the commit. `make workflow-sync` ignores an optional block of the template that the project deleted, so a template change inside that block causes no conflict.

## Release

The version of this collection is the field `version` in the root `apm.yml`, as [R-173](docs/requirements/collection.md#r-173) says. A pull request of a change leaves `version` as it is. Only when the owner asks for a release does an agent open the release pull request, as [R-205](docs/requirements/collection.md#r-205) says. It raises `version` to the number of the next tag and changes no other file. Its description is the release note. `make release-check` fails on a branch that changes `version` and also another file. The CI runs it on every push. The workflow `.github/workflows/ci.yml` of this collection runs the checks on every push. After the checks pass on a push to `main`, the job `release-tag` runs `make release-tag`. If the tag `v<version>` does not exist and the version is higher than the newest `v*` tag, the target creates the annotated tag `v<version>` on `HEAD` and pushes it. So the merge of the release pull request creates the tag, and the owner no longer tags by hand. A merge that does not raise `version` creates no tag. A tag that the workflow pushes starts no other workflow, which is intended, because the collection ships no image.

After `release-tag`, the same job runs `make release-notes`, as [R-205](docs/requirements/collection.md#r-205) says. If `HEAD` carries the tag `v<version>` and GitHub has no release of it, the target creates the GitHub Release of the tag. Its text is the description of the release pull request, up to the first line `---`. The job gives the target the token of the workflow, with the permissions Contents write and Pull requests read.

Then the same job runs `make release-dispatch`, as [R-188](docs/requirements/collection.md#r-188) says. If `HEAD` carries the tag `v<version>`, the target starts the job `skills-update` of `ci.yml` on the default branch of each project. So a project opens its update pull request a few minutes after the tag, and does not wait for its nightly run. The target reads the repository variable `DISPATCH_REPOS` and the repository secret `DISPATCH_TOKEN` of this collection. `DISPATCH_REPOS` lists the projects as `owner/name`, separated by spaces. It is a variable, so the owner can edit the list, and the public log shows it. `DISPATCH_TOKEN` is a fine-grained token with the permission Actions read and write on those projects. Without the two the target starts nothing and says so, and the nightly run takes the tag.

## Release notes and reports

- The release note of a tag is the text of its GitHub Release. `make release-notes` writes it from the description of the release pull request. Git holds no note file.
- A report is a snapshot of one day. A report skill writes it into `build/reports/` only when the owner asks, and Git does not hold it: `r-adoption-report` writes `adoption-YYYY-MM-DD.md`, `r-token-cost-report` writes `token-cost-YYYY-MM-DD.md`, and `r-system-state-report` writes `state-YYYY-MM-DD.md`. A copy outside the repository, such as a page on claude.ai, is made only on request.
- `docs/diagrams/` holds the three diagrams of this README.

## Test the collection in a test repository

The owner runs this test before a version tag of the collection. It runs the skills of a branch of this collection in a real project, in a repository that the owner may change. The Update section describes how a project takes a tagged version. This section describes how to try an untagged branch first.

Two branches of the test repository carry the test:

- `claude/framework-test-base` stands for the default branch. The pull request of the test merges into it.
- `claude/framework-test` is the work branch. The skills are installed on it, and every commit of the test goes on it.

The limits hold for every step:

- Never push to or change the default branch (`main`) of the test repository.
- Never delete a release, a tag, or a package version for real. Run a cleanup target only with `DRY_RUN=1`.
- Work only on the two test branches.

The workflow of `r-github-pipeline` runs on a push to any branch. Its `setup` job runs `make cleanup-actions-artifacts`, which deletes the Actions artifacts of every finished run. It keeps the artifacts of the current run and of runs that still run. Its publish job runs only on the default branch of the repository, so neither test branch publishes. Do not dispatch `publish-container` on a test branch.

1. Create the branches. Run this in a clone of the test repository. `origin/main` is the default branch. The commands create two new branches and do not change `main`.

   ```sh
   git fetch origin
   git switch -c claude/framework-test-base origin/main
   git push -u origin claude/framework-test-base
   git switch -c claude/framework-test
   git push -u origin claude/framework-test
   ```

2. Install the branch of the collection on the work branch. APM reads the branch from GitHub, so push that branch of the collection first. Set `ref: <branch of the collection>` under the `git: rbe/ralfskills` line of `apm.yml`. Then run:

   ```sh
   make skills-update DRY_RUN=1
   make skills-update
   ```

   The dry run prints the plan with the old and the new commit. If `make skills-update` refuses and names a file in `.claude/skills/` that APM does not manage, run `make apm ARGS='install --force'`, as the Update section says. The files of the branch then replace such files. `apm.lock.yaml` then holds the commit of the branch as `resolved_commit`. Run `make toon` and `make links`. Commit `apm.yml`, `apm.lock.yaml`, and `.claude/skills/` on `claude/framework-test`.

3. Run the test on the work branch. The pull request targets read the base branch from `DEFAULT_BRANCH`. Without it, they use the default branch of the repository and would open the pull request into `main`. A value on the command line replaces the value that Make finds. Set `GH_TOKEN` or `GITHUB_TOKEN` in the environment.

   ```sh
   make editorconfig
   make format
   make lint
   make test
   make integration
   make coverage
   git push origin claude/framework-test
   make ci-status WAIT=1
   make pull-request DEFAULT_BRANCH=claude/framework-test-base
   make pull-request-merge WAIT=1 DEFAULT_BRANCH=claude/framework-test-base
   ```

   `make ci-status WAIT=1` fails unless the run of the pushed commit passed. `make pull-request-merge` merges only when every check of the pull request passed. The merge is a push to the base branch, so it starts a second run. Pass `DEFAULT_BRANCH=claude/framework-test-base` to `make coverage` and `make test-changed` too when you want them to compare with the base branch.

4. Use the branches again for the next test:

   ```sh
   git fetch origin
   git switch claude/framework-test-base
   git merge origin/main
   git push origin claude/framework-test-base
   git switch claude/framework-test
   git merge claude/framework-test-base
   ```

   The first merge brings the base branch up to the default branch. The second merge brings the work branch up to the base branch. Install the newer collection as in step 2, run step 3 again, and commit before the push. The old pull request is closed after its merge, and `make pull-request` looks only for an open one, so it opens a new pull request.

5. Remove the branches when the test is over:

   ```sh
   git switch main
   git push origin --delete claude/framework-test claude/framework-test-base
   git branch -D claude/framework-test claude/framework-test-base
   ```

## How APM loads them

The `apm.yml` of a project needs `name` and `version`. APM refuses the file without them. `apm install` reads every `skills/r-<name>/` directory and copies it to `.claude/skills/r-<name>/`, including makefiles, `references/`, `scripts/`, and `templates/` inside the skills. That was tested with APM 0.36.1: nine skills installed into a sample project, and `make toon`, `make ids`, and `make project-report` ran there. This collection has a root `apm.yml` with `name` and `version` and no dependencies. APM still reads the collection as a skill bundle and installs the same files. APM copies that `version` into the `version` field of `apm.lock.yaml` of the project. Without the file, APM 0.36.1 and 0.39.4 write `0.0.0` after a download and `unknown` from their cache, so the field changes between installs. That was tested on 6 December 2026: with the file, `apm install`, a second `apm install`, `apm update --yes`, and a changed `ref` all wrote the same `version`. The release pull request sets `version` to the number of the next tag, as [R-205](docs/requirements/collection.md#r-205) says.

```yaml
name: my-project
version: 0.1.0
targets:
  - claude
dependencies:
  apm:
    - git: rbe/ralfskills
      # ref: <tag or commit>   pins the version
      skills:
        - r-plan
        - r-develop
        - r-review
        - r-release
        - r-record
        - r-project-report
        - r-project-setup
        - r-onboard
        - r-system-state-report   # the plain-language report for the owner
        - r-board-merge-report    # finds repeated board text
        - r-board-merge           # applies the findings the owner chose
        - r-skills-review         # finds overlaps between skills
        - r-component-upgrade     # updates one component to a newer version
        - r-token-cost-report     # counts the tokens an agent reads, on request
        - r-github-pipeline   # when the project publishes through GitHub
        - r-node              # or r-python, r-jvm, r-go: the language skills the project uses
        - r-shell
        - r-security
```

A Make-only repository leaves `r-github-pipeline` out.

`apm install` also copies the ten agent files of `.apm/agents/` to `.claude/agents/`, whatever the `skills` list names ([R-108](docs/requirements/collection.md#r-108)). `r-implementer` (Sonnet) does normal work and `r-mechanical` (Haiku) mechanical work, each from a brief. `r-reviewer` (Opus) reviews a diff and changes no file. `r-log-reader` (Haiku) reads a large build file, such as a log in `build/logs/`, and returns only the lines a question needs. Each check skill has a check agent `<name>-check` (Sonnet), such as `r-security-check`. It loads its skill, runs the checks on a diff, and changes no file. `r-review` starts the six check agents in parallel. The four agents were tested with APM 0.39.4 on 20 December 2026. The skills-update pull request commits `.claude/`, so it carries the agents too.

`apm install` does not write `CLAUDE.md`. `apm compile` for the target `claude` keeps a `CLAUDE.md` that a person wrote and prints a warning. That was tested with APM 0.36.1. `r-project-setup` owns the entry file. APM adds `apm_modules/` to `.gitignore`. It also creates `.apm-local/`, which has its own `.gitignore`.

`make skills-install` installs the skills that `apm.yml` names. `make apm ARGS='...'` is a one-off APM command in Podman. Install one skill with `make apm ARGS='install rbe/ralfskills --skill r-go'`. Repeat the flag to add another. `make apm ARGS="install rbe/ralfskills --skill '*'"` installs every skill again.

## Guard hooks

The collection ships three hooks. Claude Code runs them before each Bash command of the agent. [R-124](docs/requirements/collection.md#r-124) states them.

- `block-bare-git-add.sh` refuses a command that stages the whole working copy: `git add -A`, `git add .`, `git add --all`, `git add -u`, or `git add :/` without a pathspec, and `git commit -a`. `git add -A src/` passes, because the pathspec bounds it. This is the rule of [R-114](docs/requirements/release.md#r-114).
- `block-python-file-write.sh` refuses an inline Python command that writes a file of the project, such as `python3 - <<EOF` with `write_text` and `"src/app.py"`. A Python command that only reads passes, and so does a write under `build/` or to an absolute path such as `/tmp/x`.
- `block-hook-bypass.sh` refuses `git push --no-verify`, `git commit --no-verify`, and `git -c core.hooksPath=...`. These skip the pre-push hook of [R-127](docs/requirements/project-setup.md#r-127). The owner can still use them in a terminal.

`hooks/r-guards.json` names the scripts in `hooks/scripts/`. `apm install` copies `hooks/` to `.claude/hooks/ralfskills/hooks/` and adds the hooks to `.claude/settings.json`. It keeps the other settings of the file. It also writes `.claude/apm-hooks.json`, its record of the hooks it added. That was tested with APM 0.36.1 in a sample project that installed only `r-record` and `r-shell`: the hooks came with them. Commit `.claude/hooks/`, `.claude/settings.json`, and `.claude/apm-hooks.json` with `.claude/skills/`.

The scripts need only POSIX `sh`, `awk`, `grep`, and `sed`. They need no `jq`. If the hook input has no command, a script exits 2. Claude Code then blocks the command and shows the message, so a changed input format does not switch the guard off without a sign.

A project that has its own copy of these hooks removes the copy and its entries in `.claude/settings.json` when it takes this version. Otherwise each hook runs twice.
