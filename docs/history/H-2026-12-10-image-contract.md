---
id: H-2026-12-10-image-contract
title: One way to build, tag, install, and run images
status: started
adrs: [R-198, R-199, R-200, R-201]
skills: [r-develop, r-github-pipeline, r-project-setup, r-jvm, r-record]
roadmap: []
proposals: []
---

# One way to build, tag, install, and run images

## Plan

`r-plan` was not invoked. On 10 December 2026 the owner approved the proposal: local tags `:local` and `:VERSION`, one tool image, the Podman socket for every runner, and make install with an image launcher.

## Develop

- [R-198](../requirements/github-pipeline.md#r-198): `container.mk` has `LOCAL_IMAGE` (`localhost/NAME:local`) and `LOCAL_VERSION` in place of `CI_IMAGE`. `image` tags only the local names, `run` runs `LOCAL_IMAGE`, and only `publish-container` uses the registry name.
- [R-199](../requirements/project-setup.md#r-199): the new `tool-image.mk` replaces the Gradle-only mechanism of `jvm.mk`. The contract targets and `test-changed` run `$(TOOL_IMAGE_ENSURE)` first. `templates/ci.yml` caches `TOOL_IMAGE_TAR` in plain steps. [R-192](../requirements/jvm.md#r-192) and [R-193](../requirements/github-pipeline.md#r-193) name the Gradle and CI parts.
- [R-200](../requirements/project-setup.md#r-200): `PODMAN_SOCKET`, `PODMAN_SOCKET_ARGS`, and `podman-socket` moved to `tools.mk`.
- [R-201](../requirements/github-pipeline.md#r-201): with `INSTALL_LAUNCHER = 1`, `container.mk` adds `install` and `uninstall`, and `templates/launcher.sh` is the launcher.
- `SKILL.md` of `r-github-pipeline` no longer writes `publish-client.yml` as a divergence, because the file is the template.
- `TOOL_IMAGE_SUM` is a recursive variable, not a simply expanded one, so the default build argument that `jvm.mk` sets after the include counts in the checksum.

## Review

Not invoked yet.

## Release

Not invoked yet.
