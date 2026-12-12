# RalfSkills: divergences and automatic updates

2026-12-06. Read-only review. I changed no file. Base: the default branch of each repository and RalfSkills tag v0.24.0 (commit 4691391). gh-sweep pins v0.23.0. The other 9 projects pin v0.22.0.

Method: a script removed the optional blocks of `templates/ci.yml` that a project does not need, replaced OWNER and NAME, and compared the YAML of each `ci.yml` job by job. I read each `docs/pipeline-rules.md` and searched each Makefile for own targets and literal `podman run` lines.

Verdicts: **remove** (take the template), **move** (RalfSkills gets a setting, and the project drops its copy), **keep** (a real difference, recorded in `docs/pipeline-rules.md`).

## 1. Differences that several projects share

| Difference | Projects | Verdict |
| --- | --- | --- |
| The `report-test` upload lacks `build/reports`, or lists other paths. | all 8 with CI | remove. odisee26 keeps its subproject paths (Gradle multi-project). |
| A hand-written `docs` job (checkout, `make docs`, 2 uploads). The template only says "add a docs job". | dashboard, erechnung, ernaehrung, finanzdesk, orgme-contract | move: an optional Docs block in `templates/ci.yml`. |
| The `make login` step has the name "Log in to GHCR". | dashboard, ernaehrung, finanzdesk, reelbox | remove (name only). |
| `success() &&` in the `if` of build and test. | dashboard, orgme-contract | remove (logic in the YAML). |
| `SMOKE_CMD` is a 12-line loop: start the image, curl an API path for a needle, and optionally the page for a second needle. | dashboard, ernaehrung, finanzdesk | move: an HTTP smoke in `container.mk` with `SMOKE_PATH`, `SMOKE_NEEDLE`, `SMOKE_PAGE_NEEDLE`. |
| `TEST_CHANGED_CMD` runs `vitest related --run` with an own loop. | dashboard, ernaehrung, finanzdesk, orgme-contract, emailtodisk (UI) | move: the default of `node.mk` in r-node. |
| An own `run` and `stop` target with a literal `podman run`. | dashboard, ernaehrung, finanzdesk, gh-sweep | move: `run` and `stop` in `container.mk` with `RUN_ARGS` and `HOST_PORT` (host port above 1024). |

## 2. Per project

**dashboard**

- `publish-container` has its own `if` with `needs.*.result` and `workflow_dispatch`. Verdict: remove (logic in the YAML).
- `.containerignore` keeps `data/dashboard.example.md`. Verdict: keep.
- `publish-client.yml` equals the template. Verdict: keep (allowed).
- `contract-check` target. Verdict: keep (OrgMe contract, project fact).

**erechnung**

- `publish-client.yml` differs in 178 lines and is not recorded. It has its own version input and `ubuntu-latest`. `client/` has a lock file, so the template fits. Verdict: remove.
- Divergence "the workflow may log in in its own run step" is out of date: the template runs `make login`. Verdict: remove the entry.
- AOSP style of google-java-format, image from the tested JAR, Temurin JRE instead of a native binary. Verdict: keep.

**ernaehrung**

- Extra env `IMAGE_NAME`. Verdict: remove.
- `setup` checks a `v*` tag against `package.json`. The workflow never runs on a tag, and `make check-tag` exists. Verdict: remove.
- Page smoke `id="root"`. Verdict: move (HTTP smoke above).
- `publish-client.yml` installs from the root, because `client/` has no lock file. Verdict: keep, or give `client/` its own lock file and take the template (question 5).

**finanzdesk**

- Env `IMAGE_NAME` instead of `IMAGE`. Verdict: remove (set `IMAGE: ghcr.io/rbe/orgme`).
- `report-test` uploads `build/test-output`. Verdict: remove (write to `build/test-results`).
- `DOCS_OUT = build/docs-html`. Verdict: remove (the Docs block uses `build/docs`).
- The npm script `editorconfig:check` repeats `make editorconfig`. Verdict: remove.
- The DEPS\_TOKEN entry repeats [R-161](../requirements/github-pipeline.md#r-161). Verdict: shorten to one line.
- `test` also runs both typechecks. Prettier formats `docs/`. Laptop targets `dev`, `preview`. Verdict: keep.

**gh-sweep**

- `gh` in the image, no `publish-github`, no docs. Verdict: keep.
- `auth` and `token` call `gh` on the host. Verdict: move to the `gh-image` of `sdlc.mk`.

**odisee26**

- Env `JAVA_VERSION`, `timeout-minutes` 60/60/120, the cache step `id` in build and test, checkout `fetch-depth` swapped between build and test. Verdict: remove.
- Artifact name `dist` instead of `jar`. Verdict: remove (the zip goes in `jar` at `build/dist`).
- `GRADLE_PODMAN` with the Podman socket, the zip release, the Containerfile under `webservice/`, laptop targets, the `.editorconfig` exceptions. Verdict: keep.
- The `SDLC_CI` entry. Verdict: remove the entry if `sdlc.mk` drops docs by itself when `RENDER_DOCS` is unset (I did not check this yet).

**orgme-contract**

- No publish job. Verdict: keep (allowed for a library).
- `setup` and `build` lack `DEPS_TOKEN`. Verdict: remove (take the template).

**reelbox**

- `setup` uploads `pydeps/` as artifact `pydeps`. Verdict: move: a Python deps block in the template, path `build/deps`.
- `publish-client.yml` equals the template. No docs. Verdict: keep.

**emailtodisk**: no CI. Question 3.

**cloudsync**: no CI and no r-github-pipeline. Question 4.

## 3. Automatic updates

GitHub has no Renovate or Dependabot support for APM. Renovate could change the `ref:` in `apm.yml`, but it cannot run APM in Podman to write `apm.lock.yaml` and `.claude/skills/`. So the proposal uses one job in the existing `ci.yml`.

1. RalfSkills adds `make skills-bump` (r-project-setup). It reads the newest `vX.Y.Z` tag of rbe/ralfskills with `git ls-remote`. If the pin is older, it sets the `ref:` and runs APM in Podman.
2. RalfSkills adds `make skills-bump-pr` (r-github-pipeline). It commits on branch `ralfskills-vX.Y.Z`, pushes, opens the pull request with `make pull-request`, and starts CI on that branch with `workflow_dispatch`. A push with the workflow token starts no workflow, but a dispatch does.
3. `templates/ci.yml` gets a `schedule` trigger (daily, 05:00 UTC) and a job `skills-update`. It runs only on the schedule and on the dispatch input `skills-update`. With no new tag it ends in under a minute.
4. Optional auto-merge: the same job runs `make pull-request-merge` for an open bump pull request whose checks passed (question 1).
5. Owner step: each repository must allow GitHub Actions to create pull requests (Settings, Actions, General). I can set this with the GitHub API if you allow it.

**Tags in RalfSkills.** RalfSkills has no CI today. Proposal: a `ci.yml` in RalfSkills runs `make gates` on each push. On `main`, if `apm.yml` `version` ([R-173](../requirements/collection.md#r-173)) is higher than the newest tag, it creates the tag `vX.Y.Z`. Your merge of the release pull request then is the release (question 2).

Chain after both: you merge a RalfSkills pull request, CI tags it, the next daily run in each project opens and tests a bump pull request, and merges it when CI passes.
