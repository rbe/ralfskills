---
id: H-2026-12-24-github-api-network
title: The GitHub CLI and APM reach the GitHub API on every GitHub runner
adrs: [R-2026-12-24-uv5]
skills: [r-develop, r-record, r-shell, r-python, r-review]
roadmap: []
proposals: []
---

# The GitHub CLI and APM reach the GitHub API on every GitHub runner

## Plan

`r-plan` was not invoked, because the request named the fault: a CI job of a project fails when the runner cannot reach `api.github.com`.

The owner chose on 24 December 2026 that the targets retry by themselves. A probe on GitHub runners then showed that a retry cannot help.

- Some runners resolve `api.github.com` to `127.0.0.2`, where a proxy of the runner listens.
- A container with its own network gets `connection refused` there. Four tries in 15 seconds all failed, also without the hosts file of the runner.
- Declined: a retry of the call, because it fails again on the same runner and only makes the job longer.

## Develop

- `GITHUB_API_NETWORK` in `tools.mk` is `--network host` in GitHub Actions and empty elsewhere. `$(GH)` and `$(APM)` carry it, because both call `api.github.com`.
- A `--network` of the project in `PODMAN_NET_ARGS` wins.
- The call has no retry. So an HTTP error or a failed check still stops the target at once.
- A project needs no change in its Makefile.

python: the tests in `tests/test_run_arguments.py`. shell: the makefiles. `r-review` runs the gates.

## Review

`make gates` passed in Podman in a cloud session.

A temporary workflow ran the old and the new call on 20 GitHub runners. One runner had the proxy address. There the old call failed and the new call passed. On the other 19 runners both passed. The workflow is not part of this change.

security: in GitHub Actions the two containers can reach the local ports of the runner; the runner lives for one job, and the images are pinned by version. privacy: no personal data. ux-ui-design: no screen. api-design: one new Make variable, no changed one. observability: errors stay as they were. performance: no extra call.

Not run: APM on a runner with the proxy address, and macOS.
