---
id: H-2026-12-11-image-only-delivery
title: Delivery is the container image from the tested build output
status: started
adrs: [R-198, R-199, R-116, R-192, R-202]
skills: [r-develop, r-github-pipeline, r-project-setup, r-jvm, r-record]
roadmap: []
proposals: []
---

# Delivery is the container image from the tested build output

## Plan

`r-plan` was not invoked. On 11 December 2026 the owner decided that every product ships as the container image only, and that the image holds the tested build output, never a second compile of the source.

## Develop

- [R-198](../requirements/github-pipeline.md#r-198) and [R-199](../requirements/project-setup.md#r-199): `IMAGE_NAME` in `tools.mk` is the project name in lower case. EmailToDisk gave `localhost/EmailToDisk-tools`, which Podman refuses.
- [R-116](../requirements/jvm.md#r-116) and [R-192](../requirements/jvm.md#r-192): `jvm.mk` sets defaults for `GRADLE` and `GRADLE_PODMAN`.
- [R-202](../requirements/github-pipeline.md#r-202): the targets `publish-github` and `cleanup-github-releases`, the Release blocks of `templates/ci.yml` and `templates/Makefile.image`, and their tests are removed.
- [R-202](../requirements/github-pipeline.md#r-202): the Containerfile templates for Go, Python, Node, and Gradle compile nothing. `make build` writes the tested output to `build/dist`, and `IMAGE_PREPARE` copies it into `build/image-context`.
- `GRADLE_PODMAN` adds `--network host` only when `PODMAN_NET_ARGS` names no network. Podman refused the second `--network` in the odisee26 rollout ([R-116](../requirements/jvm.md#r-116)).
- `TOOL_IMAGE_ENSURE` exits the recipe shell when the build or the load fails. Inside an `&&` list, `set -e` did not stop the shell, and the next command ran ([R-199](../requirements/project-setup.md#r-199)).
- `LAUNCH_PREPARE` of `container.mk` and `GH_TOKEN_LAUNCH` of `sdlc.mk`: the launcher of gh-sweep reads the GitHub token from the keyring of the host and passes it by name ([R-201](../requirements/github-pipeline.md#r-201)).

## Review

Not invoked yet.

## Release

Not invoked yet.
