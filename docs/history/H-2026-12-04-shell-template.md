---
id: H-2026-12-04-shell-template
title: Add the Makefile template for a shell project
status: started
adrs: [R-163, R-164, R-63, R-38]
skills: [r-develop, r-record, r-project-report, r-project-setup, r-shell]
roadmap: []
proposals: []
---

# Add the Makefile template for a shell project

## Plan

`r-plan` was not invoked. On 4 December 2026 the owner decided that a project whose code is a shell script can pass the six gates. The first user is `rbe/cloudsync`, one bash script with no file extension. Before this slice `r-shell` had no template, no test runner, and no coverage tool, so step 2 of `r-project-setup` and step 7 of `r-onboard` stopped for such a project. The owner chose shfmt, shellcheck, bats, and kcov, all in Podman.

## Develop

`r-shell` now has `shell.mk`, the template `templates/Makefile.shell`, and the references `tooling.md`, `coverage.md`, and `upgrade.md`. The template sets `SHELL_FILES`, runs shfmt, shellcheck, bats, and kcov in pinned Podman images, and has `install` and `uninstall`. `bash -n` is the build. kcov v42 runs the bats of the bats image, which the recipe mounts into the kcov container, because the kcov image has no bats and the tag v43 does not exist. `shell_cover_map.py` in `r-project-report` writes the coverage map and the Cobertura file, so `make test-changed` selects bats files. The project report reads the `# id:` line of a `.bats` file. The new rows are [R-163](../requirements/shell.md#r-163) and [R-164](../requirements/shell.md#r-164). `r-project-setup`, `r-onboard`, and the README name the shell template. The trial in a scratch project passed all six gates in Podman.

## Review

`TOOLS=host make gates` passed in the cloud session: editorconfig, format, lint, 298 tests, integration, and coverage. The scratch project `shell-trial` ran `make gates` in Podman and passed, with the pip proxy CA mounted through `PODMAN_NET_ARGS`. The trial did not run in `TOOLS=host` mode, because the host has no shfmt, shellcheck, bats, or kcov, and `make host-tools` does not install them. A bash 3.2 check does not exist, because no image has that bash. The trial ran no rootless Podman.

## Release

Not invoked yet.
