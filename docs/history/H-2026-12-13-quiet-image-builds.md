---
id: H-2026-12-13-quiet-image-builds
title: Quiet package installs, kcov output in a log, image build output in a log
status: started
adrs: [R-206, R-209, R-210, R-211]
skills: [r-github-pipeline, r-shell, r-record, r-python]
roadmap: []
proposals: []
---

# Quiet package installs, kcov output in a log, image build output in a log

## Plan

`r-plan` was not invoked. On 13 December 2026 the owner accepted the proposals P8, P9, and P10 of the token cost report and declined P11.

## Develop

[R-209](../requirements/github-pipeline.md#r-209): a package install in a Containerfile sends its standard output to `/dev/null`. `SKILL.md` of `r-github-pipeline` states it, and `templates/Containerfile.python` uses `pip install -q`. [R-210](../requirements/github-pipeline.md#r-210): `make image` and `make pod-test` of `container.mk` run through `LOG_RUN`. [R-211](../requirements/shell.md#r-211): `COVERAGE_CMD` of `templates/Makefile.shell` writes each kcov run to `build/logs/kcov-<file>.log`.

A sample project in a cloud session ran `make image` with an Ubuntu image. It printed one line, and its log had 20 lines. With a package name that does not exist, it printed the `apt-get` error "E: Unable to locate package" and failed.

## Review

`make gates` passed in Podman in a cloud session on 13 December 2026, with 512 tests.
