---
id: H-2026-11-28-projects-do-not-test-the-collection
title: A project does not test the collection
status: closed
adrs: [R-160]
skills: [r-record, r-develop, r-review]
roadmap: []
proposals: []
---

# A project does not test the collection

## Plan

`r-plan` was not invoked. On 28 November 2026, the upgrades to v0.11.0 and v0.12.0 broke tests in odisee26 and erechnung. These tests checked `ci.yml`, `sdlc.mk`, and the targets of `make help`. The owner ruled that a project does not test what the collection installs.

## Develop

The rules of `r-develop` state the rule, and the new row is [R-160](../requirements/develop.md#r-160). A test checks the sentence and the list of owned files. The project repositories delete their tests of the collection in their own changes.

## Review

`TOOLS=host make gates` passed in the cloud session, and 280 tests passed.

## Release

Ships with the merge of the pull request by the owner and a tag.
