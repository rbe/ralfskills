---
id: H-2026-12-06-python-run
title: The Python runner without its command
status: started
adrs: [R-166]
skills: [r-develop, r-review, r-record, r-project-setup, r-python]
roadmap: []
proposals: []
---

# The Python runner without its command

## Plan

`r-plan` was not invoked. On 6 December 2026 the owner asked that the own `podman run` lines of emailtodisk, reelbox, and finanzdesk move to RalfSkills settings. The existing hooks cover emailtodisk `DEV`, the four dev servers of finanzdesk, and reelbox `PYDEPS_PIP` except its network arguments. They do not cover reelbox `SHELL_TEST`, which runs `bash` in the Python image.

## Develop

`podman-python.mk` has `PYTHON_RUN`, the runner without the command `python3`, and `$(PYTHON)` is `$(PYTHON_RUN) python3`. The runner carries `$(PODMAN_NET_ARGS)`, as `$(NODE)` does. In host mode `PYTHON_RUN` is `env` with `PYTHONDONTWRITEBYTECODE` and `PYTHONPATH`. [R-166](../requirements/project-setup.md#r-166) states both. `tests/test_run_arguments.py` checks the expanded variables with Make. The references of `r-project-setup` and `r-python` name the variable.

## Review

`make gates` passed in Podman mode in a cloud session on 6 December 2026: editorconfig, format, lint, test with 312 tests, integration, and coverage. The change adds no listener, no secret, and no personal data.

## Release

Not invoked yet.
