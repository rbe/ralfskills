# GHCR publishing works in 4 of 9 image projects. The emailtodisk launcher has a bash 3.2 bug.

You asked for two things: a manual GHCR publish from RalfSkills in every project, and launchers in `~/.local/bin` that work and use different host ports from 8444.

State: RalfSkills v0.34.0 (52e00ee) and the default branch of each project on 2026-12-11, 18:45 UTC. This report proposes changes. Nothing is built yet.

[What you decide](#decide)[1. Publish](#publish)[2. Launchers](#launch)[3. Ports](#ports)[4. Local tags](#tags)[How I checked](#method)

## What you decide

**A. Version tags.** 5 projects have no vX.Y.Z tag on the default branch, so `make publish-container` stops. You push one tag in each (proposal P1).

**B. Launcher fixes in RalfSkills and emailtodisk** (P2 to P5). Do you agree?

**C. Port table** (P6). Do you agree with the numbers, and with port 443 inside for the 3 HTTPS images?

**D. Local image tags** (P7). You clarified: a local build gets only `:local`, and only a GitHub build gets the version tag, such as `0.1.0-355`. P7 now says this.

## 1. Manual GHCR publish: 4 projects are ready, 5 lack a version tag

Each of the 9 image projects has the job `publish-container` in `ci.yml`. Each job has `packages: write`. Each runs only when you start the workflow with the job `publish-container`, or with the variable `AUTO_PUBLISH`. Each image name is lower case. I read this in the files.

The job first runs `make version`. That target needs a tag vX.Y.Z on the default branch, and stops without one with "Refusing to invent a version". I read this in `sdlc.mk`. I did not run the job.

| Project        | Image                   | Input of publish                             | Tag on default branch | Result                                        |
|----------------|-------------------------|----------------------------------------------|-----------------------|-----------------------------------------------|
| dashboard      | ghcr.io/rbe/dashboard   | source (Containerfile compiles)              | v1.2.0                | ready                                         |
| ernaehrung     | ghcr.io/rbe/ernaehrung  | source (Containerfile compiles)              | v1.1.0                | ready                                         |
| reelbox        | ghcr.io/rbe/reelbox     | source (Containerfile compiles)              | v1.0.0                | ready                                         |
| erechnung      | ghcr.io/rbe/erechnung   | build/dist (JAR)                             | v1.2.0                | ready                                         |
| gh-sweep       | ghcr.io/rbe/gh-sweep    | build/dist (Go binary per arch)              | none                  | stops at make version                         |
| cloudsync      | ghcr.io/rbe/cloudsync   | build/dist (script)                          | none                  | stops at make version                         |
| odisee26       | ghcr.io/rbe/odisee26    | build/dist (JAR)                             | none                  | stops at make version. PR \#116 is still open |
| finanzdesk     | ghcr.io/rbe/orgme       | build/dist (bundle)                          | v0.1.0 is not on main | stops at make version. CI also has no billing |
| emailtodisk    | ghcr.io/rbe/emailtodisk | build/dist (wheel files)                     | none                  | stops at make version. CI also has no billing |
| orgme-contract | none                    | ships as a Git tag, so it has no publish job |                       | not applicable                                |

Two more facts. First, nobody has run `publish-container` since the migration, so the multi-arch publish (amd64 and arm64) is untested. A check earlier today found only the old dashboard and odisee26 images on GHCR. Second, I assume that GitHub makes a new package private. Then the launcher on your Mac cannot pull it without `podman login ghcr.io`. I did not check this.

### P1. Push a first version tag in 5 projects, then publish erechnung as the first test

You push the tags, because this cloud session cannot push tags. Run `make check-tag TAG=…` first. Suggested tags: gh-sweep v0.1.0, cloudsync v0.1.0, emailtodisk v0.1.0, finanzdesk v0.2.0, odisee26 v2.7.0 (GHCR already holds 2.6.0-82). Merge odisee26 PR \#116 before its tag.

Then start `publish-container` in erechnung. It has a tag and its CI runs. If it passes, start the others. finanzdesk and emailtodisk can only publish when GitHub Actions runs again for them.

## 2. Launchers: one syntax error, and four ways a start fails

I ran `make install` into a test folder for all 10 projects. Then I ran each launcher under bash 3.2.57, the shell of macOS `/bin/sh`, with a fake `podman` that prints its arguments. 8 of 9 launchers built a correct `podman run` line. orgme-contract has no launcher.

### emailtodisk: syntax error under bash 3.2 (reproduced)

bash 3.2 gave your exact error: "command substitution: line 31: syntax error near unexpected token \`newline'", then "d: unbound variable".

The cause is `LAUNCH_ARGS` in the emailtodisk Makefile. It holds a `case` inside `$( )`. bash 3.2 reads the `)` after the pattern `/*` as the end of `$( )`. Newer bash and dash accept it, so `sh -n` on Linux did not find it.

    case $$d in /*) ;; *) d=$$PWD/$$d ;; esac      # fails in bash 3.2
    case $$d in (/*) ;; (*) d=$$PWD/$$d ;; esac    # works: I ran it in bash 3.2

### Why other launchers can fail on your Mac

I cannot see which launchers failed for you. These causes come from the code. Please tell me the error text of each failed launcher, then I can match them.

| Cause                             | Projects                          | Effect                                                                                                                                                                                                                              |
|-----------------------------------|-----------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| No local image                    | all with the RalfSkills launcher  | Without `make image`, the launcher pulls `ghcr.io/rbe/NAME:latest`. That image exists only for dashboard and odisee26, and both are old (2026-11-26 and 2026-11-14). The other pulls fail. `make install` does not build the image. |
| Own launcher, no local fallback   | reelbox                           | The installed reelbox runs `ghcr.io/rbe/reelbox` with `--pull=never`. It never uses `localhost/reelbox:local`. So it fails until that image exists on GHCR and you pulled it.                                                       |
| Same container name as `make run` | dashboard, ernaehrung, finanzdesk | Both use the container name NAME. When `make run` runs, the launcher stops with "name is already in use". The same happens for a second launcher start of one project.                                                              |
| Missing services                  | odisee26                          | The launcher starts odisee alone. `make stack` also starts MinIO and Keycloak. I assume odisee needs them for a document request. I did not run it.                                                                                 |
| Other data folder                 | dashboard, ernaehrung             | The launcher uses `~/.local/share/NAME`. `make run` uses `data/` in the checkout. The launcher starts, but shows other data.                                                                                                        |

One more divergence: the launcher file takes NAME from your git remote, with its case. On your Mac this gave `~/.local/bin/EmailToDisk`. In the cloud clone it is `emailtodisk`.

### P2. Fix the emailtodisk launcher, and test launchers with bash 3.2

emailtodisk writes the patterns as `(/*)` and `(*)`. RalfSkills adds a test that runs every launcher under the `bash:3.2` image with a fake podman. r-shell gets the rule "a case inside \$( ) uses (pattern)". Effect: this error class fails CI, not your Mac.

### P3. Launcher file and container name in lower case

`container.mk` uses IMAGE_NAME for the launcher file and the container name. Effect: the command is `emailtodisk` on every machine.

### P4. A clear message when no image exists

When neither the local image nor the GHCR image exists, the launcher prints "run make image in the checkout of NAME" and stops. reelbox uses `localhost/reelbox:local` when it exists, like the RalfSkills launcher.

### P5. Launcher container name NAME-launcher

The launcher of a web image names its container NAME-launcher. A CLI launcher sets no name, so two starts can run at the same time. Effect: the launcher and `make run` no longer collide. Open question: should the launcher use the same data folder as `make run`?

## 3. Ports: 2 projects break the "standard port inside" rule, and the default 8443 is shared

`container.mk` sets `HOST_PORT ?= 8443`. Every project that does not set it binds 8443. finanzdesk binds 8443 now. Ports today, read in the Makefiles:

| Project             | Protocol | Inside now | Host now                       | Inside proposed | Host proposed  |
|---------------------|----------|------------|--------------------------------|-----------------|----------------|
| finanzdesk (orgme)  | https    | 443        | 8443                           | 443             | **8444**       |
| dashboard           | https    | 4173       | 4173                           | 443             | **8445**       |
| ernaehrung          | https    | 4174       | 4174                           | 443             | **8446**       |
| emailtodisk (serve) | http     | 8765       | 8765                           | 8447            | **8447**       |
| odisee26            | http     | 8080       | 8080                           | 8080            | **8448**       |
| erechnung (--serve) | http     | 8080       | none, the launcher is CLI only | 8080            | 8449, reserved |
| reelbox (API)       | http     | 8787       | none in the launcher           | 8787            | 8450, reserved |
| gh-sweep, cloudsync | CLI      | no port    |                                |                 |                |

emailtodisk keeps the same port inside and outside. Its serve compares the Origin header with its own port (ADR-0019). Port 443 inside would need a change in that check. Today the finanzdesk API dev port 8765 equals the emailtodisk port. The table removes that overlap. The odisee26 stack also binds MinIO 9000 and Keycloak 8180. The table leaves them as they are.

### P6. One port table in RalfSkills, no default host port

RalfSkills keeps the table above in `r-github-pipeline/references/ports.md`. `container.mk` sets no default `HOST_PORT`, and `make run` stops when a web image has none. Each project sets its port from the table. dashboard and ernaehrung listen on 443 inside.

## 4. Local tags: the commit tag comes from R-198

`make image` gives the image two tags: `localhost/NAME:local` and `localhost/NAME:LOCAL_VERSION`. [R-198](../requirements/github-pipeline.md#r-198) added the second tag in v0.33.0. You agreed to it on 2026-12-10. LOCAL_VERSION is the newest v tag. emailtodisk has no v tag, so the tag is the commit, `3930a54`. I read this in `container.mk`.

Each build with a new commit keeps one more tagged image. For emailtodisk that is 458 MB each, until you delete it.

In finanzdesk on your Mac the second tag was `0.1.0-355-gac131f0`. That is the output of `git describe`: tag v0.1.0, 355 commits later, commit ac131f0. It is not the CI version format `X.Y.Z-run`, which `make version` writes with the run number of GitHub.

### P7. :local for a local build, X.Y.Z-run only for a GitHub build

`make image` tags only `localhost/NAME:local`. RalfSkills removes LOCAL_VERSION. Only `publish-container` on GitHub tags `X.Y.Z-run` and `latest`. A new local build moves `:local`. The old image becomes untagged, so `podman image prune` removes it. This changes [R-198](../requirements/github-pipeline.md#r-198).

### finanzdesk: the image name orgme is intended

finanzdesk sets `NAME ?= orgme` in its Makefile. CLAUDE.md and ADR-0018 name the image `ghcr.io/rbe/orgme`, after the product OrgMe. So `localhost/orgme` and the launcher `~/.local/bin/orgme` are intended. I read this in the files.

### finanzdesk: your v0.1.0 differs from the one on GitHub

On your Mac, `git describe` found v0.1.0 below main. On GitHub, v0.1.0 points to commit 7edabea, and that commit is not below main. I checked this in a fresh clone. So I assume that your local tag v0.1.0 points to another commit. Compare with `git rev-parse 'v0.1.0^{commit}'`. For a GitHub publish only the GitHub tag counts, so finanzdesk still needs a new tag (P1).

## Update of 13 December 2026: host ports 8080 and 8443 stay free

You set a new rule on 13 December 2026: no project binds port 8080 or 8443 on the host. You keep these two ports free to develop and test other projects.

Host bindings today, read on the default branch of each project:

| Project             | Protocol | Inside | Host  | Where the binding is                                    | Rule kept |
|---------------------|----------|--------|-------|---------------------------------------------------------|-----------|
| finanzdesk (orgme)  | https    | 8443   | 8444  | `make run` (pod `orgme-pod`); `make dev` 8175 and 8765; `make preview` 8173 | yes |
| dashboard           | https    | 8443   | 8445  | `make run`, launcher                                    | yes       |
| ernaehrung          | https    | 8443   | 8446  | `make run`, launcher                                    | yes       |
| emailtodisk (serve) | http     | 8447   | 8447  | `make run`, launcher; `corpus serve` on the host 8765   | yes       |
| odisee26            | https    | 8443   | 8448  | `make run`, `make stack` (also MinIO 9000, 9001, Keycloak 8180); tests 2002, 9000 | yes |
| erechnung (--serve) | http     | 8449   | 8449  | `java -jar --serve` on the host. Before: 8080           | fixed     |
| reelbox (API)       | http     | none   | 8450  | `python3 -m server` on the host                         | yes       |
| gh-sweep, cloudsync | CLI      | none   | none  | no port                                                 | yes       |

Only erechnung broke the rule. Its `--serve` listened on `127.0.0.1:8080` when you ran the JAR on the host, as its README shows. The fix makes 8449 the default port.

The OrgMe pod of finanzdesk starts odisee26 on 8080 and erechnung on 8082 inside the pod. These ports are in the network of the pod, not on the host. The pod publishes only 8444.

RalfSkills now refuses the two ports. `container.mk` has `HOST_PORTS_FREE := 8080 8443`. `make run`, `make install`, and `image-ci` stop when `HOST_PORT` is one of them. CI runs `image-ci`, so a Makefile with such a port fails in CI. `references/ports.md` states the rule, and the glossary names it "free host port".

Open, not in this change:

- The odisee26 stack binds MinIO 9000 and 9001 on all addresses of the host, not only on 127.0.0.1. No rule of RalfSkills names these ports.
- emailtodisk and erechnung still serve http. The rule "https only inside" of 13 December 2026 is the work of the thread on https inside the OrgMe pod.

## How I checked

- I read `container.mk`, `sdlc.mk`, `templates/launcher.sh`, and `templates/ci.yml` at the tag v0.34.0.
- I read the Makefile, `ci.yml`, and Containerfile on the default branch of each project, and listed the tags of each repository on GitHub.
- I ran `make install PREFIX=/tmp/…` in all 10 projects, and each launcher in `docker.io/library/bash:3.2` with a fake podman.
- I did not run a publish job, and I did not start any image.

Report of 2026-12-11. RalfSkills v0.34.0. Section of 13 December 2026: I read the Makefiles, compose files, Gradle files, and server defaults of all 10 projects at RalfSkills v0.38.0. I ran the tests of `container.mk`. I did not start any image.
