---
id: H-2026-12-13-quiet-ci-logs
title: Smoke output in a log, quiet image pulls, and make ci-log
status: started
adrs: [R-2026-12-13-2ws, R-2026-12-13-3u4, R-2026-12-13-pms]
skills: [r-github-pipeline, r-project-setup, r-review, r-record, r-python]
roadmap: []
proposals: []
---

# Smoke output in a log, quiet image pulls, and make ci-log

## Plan

`r-plan` was not invoked. On 13 December 2026 the owner accepted the proposals P12, P13, and P14 of the token cost report.

## Develop

[R-2026-12-13-2ws](../requirements/github-pipeline.md#r-2026-12-13-2ws): `image-ci` of `container.mk` writes the output of the smoke check to `build/logs/smoke.log` and prints it only when the check fails. [R-2026-12-13-3u4](../requirements/project-setup.md#r-2026-12-13-3u4): each `podman run` of a tool image in the makefiles has `--quiet`, and each `podman save` and `podman load` has `-q`. [R-2026-12-13-pms](../requirements/github-pipeline.md#r-2026-12-13-pms): `make ci-log` of `sdlc.mk` writes the log of each failed CI job without time stamps, step headers, action steps, and the post-job cleanup. `ci-status` names it when a run failed, and `r-review` runs it.

P14 proposed to change `ci.yml`. The post step of `actions/checkout` runs its git cleanup whenever `.git/config` exists, and no input of the action stops it. So the change filters the log when the agent reads it.

A sample project in a cloud session ran `make image-ci`. A smoke check with 500 lines printed one line. A smoke check that exited with status 3 printed its log and failed. `make ci-log` read the failed odisee26 job 151067949345 from GitHub: 31,060 tokens in the raw log, 12,697 in `build/logs/ci-test.log`, with both failed tests kept.

## Review

`make gates` passed in Podman in a cloud session on 13 December 2026.
