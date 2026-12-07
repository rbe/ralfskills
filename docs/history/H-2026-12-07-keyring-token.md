---
id: H-2026-12-07-keyring-token
title: The GitHub token from the keyring of the host, without gh on the host
status: started
adrs: [R-187]
skills: [r-develop, r-review, r-record, r-github-pipeline]
roadmap: []
proposals: []
---

# The GitHub token from the keyring of the host, without gh on the host

## Plan

`r-plan` was not invoked. On 7 December 2026 the owner decided that gh-sweep reads its GitHub token from the macOS Keychain and gives it to the container. gh-sweep ran `gh auth login` and `gh auth token` with `gh` of the host, because a container cannot read the Keychain. The owner asked to put the mechanism into RalfSkills if it fits there. The token goes to the container only as the environment variable `GH_TOKEN`, never in a file or a volume. The owner knows that `podman inspect` shows it while the container runs.

## Develop

`sdlc.mk` of `r-github-pipeline` has the targets `gh-token` and `gh-login`, the variable `GH_KEYRING_SERVICE`, and the recipe line `GH_TOKEN_FROM_KEYRING`. `gh-token` reads the keyring with `security` on macOS or `secret-tool` on Linux, so the host needs no `gh`. [R-187](../requirements/github-pipeline.md#r-187) states the rule. `tests/test_keyring_token.py` checks it with a fake `security` and a fake `secret-tool`. `references/makefile.md` names the targets. `apm.yml` has the version 0.29.0.

## Review

`make gates` passed in Podman mode in a cloud session on 7 December 2026. The tests use fake keyring tools, so no test ran against a real macOS Keychain. The change reads a secret: it prints the token only to stdout of `gh-token`, and `gh-login` never puts it in an argument.

## Release

Not invoked yet.
