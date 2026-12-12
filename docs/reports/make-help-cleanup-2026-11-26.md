# Make help cleanup

Nov 26, 2026 · @Ralf

I ran `make help` on the default branch of 7 repositories. All 7 pin RalfSkills v0.5.0. I read each Makefile, each `.github/workflows/ci.yml`, and the RalfSkills `.mk` files and templates. I changed no file.

## Why the lists differ

| Repository | Lines in `make help` | From RalfSkills | From the project Makefile |
| --- | --- | --- | --- |
| gh-sweep | 49 | 43 | 6 |
| dashboard | 47 | 44 | 3 |
| odisee26 | 59 | 37 | 22 (6 of them repeat RalfSkills targets) |
| erechnung | 46 | 44 | 2 |
| ernaehrung | 50 | 44 | 6 |
| reelbox | 45 | 43 | 2 |
| finanzdesk | 80 | 42 | 38 |

The RalfSkills part has 42 to 44 lines in every repository. Almost all of the difference is the project part. There are five causes.

1. **Order.** The help recipe in `sdlc.mk` prints targets in the order Make reads the files. Make reads the project Makefile first. So the project targets come first, in the order each project wrote them. The RalfSkills targets follow in include order, with no groups. For example, `publish-tags`, `help`, and `gh-image` come before `setup` and `test`.
2. **Copied templates.** RalfSkills ships language targets as templates (`Makefile.node`, `Makefile.gradle`, `Makefile.golang`, `Makefile.python`). A project copies a template once. The copies then differ. The skill `r-node` tells the agent to run `make npm`, but only ernaehrung has an `npm` target. dashboard, erechnung, and finanzdesk have none. gh-sweep has no `go` or `go-tooling` target from the `r-go` template.
3. **Optional includes.** `sdlc.mk` includes `migrate.mk` and `merge-report.mk` only when the skill is installed. finanzdesk does not install `r-migrate-docs` and `r-board-merge-report`. So it lacks `old-board-delete` and `board-numbers`.
4. **Flags.** `RENDER_DOCS=1` shows `docs`. `PUBLISH_IMAGE=1` shows `login`. gh-sweep, odisee26, and reelbox do not render docs.
5. **Repeated contract targets.** odisee26 writes `setup`, `build`, `test`, and `login` again, only to change their help text. `contract.mk` says that no project defines a contract target again.

## Classification of the project targets

A **duplicate** does what a RalfSkills target or another target already does. **Dead** means no workflow, no other target, and no document calls it. **Project** means it is really specific to the project. **Template** means it is a copy of a RalfSkills template target.

### gh-sweep (6)

| Target | Class | Reason |
| --- | --- | --- |
| `install` | Project | CLAUDE.md: the project ships a binary with `make install`. |
| `run` | Project | Runs gh-sweep with the token. Same name as the `r-go` template target. |
| `clean` | Template | Same as the template `clean`. |
| `auth`, `token` | Project, but against a rule | Both call `gh` on the host. The general rules allow only Make, Git, and Podman on the host. RalfSkills already has the `gh-image` image. |
| `notes` | Dead | It prints 4 lines of text. No target or workflow calls it. The text belongs in README.md. |

### dashboard (3)

`run`, `stop`, `clean`: Template (`Makefile.node`). Keep. Missing: `npm`.

### odisee26 (22)

| Target | Class | Reason |
| --- | --- | --- |
| `setup`, `build`, `test`, `login` | Duplicate | Help text lines only. The recipes come from `contract.mk`. |
| `image`, `publish-container` | Project | Multi-arch image. Recorded as a divergence in `docs/pipeline-rules.md`. |
| `publish-github`, `podman-socket`, `clean` | Template | `Makefile.gradle`. |
| `gradle-image` | Project | Builds the Gradle image. Every Gradle target calls it. |
| `test-java` | Project | A CI job. |
| `test-office`, `test-minio`, `test-keycloak`, `stack`, `user`, `token`, `pull`, `run`, `stop`, `rm`, `clean-images` | Project | Developer commands. The Makefile header documents them. Note: `run` here runs the published image. In the other repositories `run` runs the local build. |

### erechnung (2)

`publish-github`, `clean`: Template (`Makefile.gradle`). Keep. Missing: `npm` (the repository has a Node client).

### ernaehrung (6)

`run`, `stop`, `clean`, `npm`: Template. `linux-binary`, `smoke-linux-binary`: Project (`make build` calls them). Keep all.

### reelbox (2)

`install`: Project (CLAUDE.md). `python-tooling`: Template (`Makefile.python`).

### finanzdesk (38)

| Targets | Class | Reason |
| --- | --- | --- |
| `housekeep` | Duplicate | Only calls `format-fix`. |
| `install`, `npm-ci`, `ensure-deps`, `audit` | Duplicate | Steps of `setup`. They need no help line. |
| `clean-install`, `rebuild`, `all`, `distclean` | Duplicate | Only chain other targets. |
| `build-binary` | Duplicate | Same as `linux-binary`. |
| `smoke-binary` | Duplicate | Same as `smoke-linux-binary`, without the build. |
| `npm-tarball` | Duplicate | Same as `npm-package`. |
| `npm-package` | Dead | CLAUDE.md: OrgMe publishes no npm package. No caller. |
| `typecheck`, `typecheck-server`, `check-skills`, `agent-sync-check` | Duplicate | `make test` runs all four. |
| `check-docs` | Duplicate and name clash | `make test` runs it. RalfSkills main (62e0102) adds its own `check-docs` with another meaning. |
| `check-tag` | Name clash | It checks package.json against the lock file. RalfSkills main adds `check-tag`, which checks a new release tag. `make setup` calls the finanzdesk one. Rename it before the next RalfSkills update. |
| `brew-bundle-cli`, `brew-bundle-ollama`, `brew-bundle-editor`, `setup-dev`, `setup-cursor`, `setup-git`, `setup-all`, `ollama-model` | Project, but against a rule | Homebrew and editor setup on the host. Recorded as a divergence. Your decision is open since 2026-11-25. |
| `verify` | Project | Overlaps the gates, but CLAUDE.md says "`make verify` stays". |
| `dev`, `dev-server`, `dev-client`, `preview`, `run`, `stop`, `clean`, `agent-sync`, `linux-binary`, `smoke-linux-binary` | Project | Keep. |

Result: 21 of 38 finanzdesk targets can go, without the Homebrew block. With the Homebrew block, 29 can go.

## Should RalfSkills fix the help format?

Yes. My recommendation has two parts.

1. **Fixed groups.** Each RalfSkills `.mk` file names its group in one marker line, for example `# help-group: Board`. Targets of the project Makefile are in the group Project. `make help` prints the groups in one fixed order: Gates, Project, Board, Delivery, Tools. Then the same target is at the same place in every repository.
2. **Language includes instead of templates.** Each language skill ships an include file with its generic targets: `r-node` gets `npm` and `node-tooling`, `r-python` gets `python-tooling`, `r-go` gets `go` and `go-tooling`, `r-jvm` gets `wrapper`, `jvm-tooling`, and `podman-socket`. Then no project copies them, and they cannot differ.

An option: `make help` shows only Gates and Project, and `make help ALL=1` shows all groups. That cuts the default list to about 12 lines plus the project lines.

## Proposed pull requests

1. RalfSkills: help groups, and the language include files. Then you tag the next version, for example v0.6.0.
2. One PR per repository (7 PRs): pin the new tag, delete the copied template targets and the duplicates, delete `notes` in gh-sweep, rename `check-tag` in finanzdesk. The same PRs can carry the open v0.6.0 rollout (manual publish with `AUTO_PUBLISH`, `project-report` rename).
