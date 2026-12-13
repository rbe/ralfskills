---
id: H-2026-12-13-free-host-ports
title: Host ports 8080 and 8443 stay free
status: started
adrs: [R-115]
skills: [r-develop, r-github-pipeline, r-record]
roadmap: []
proposals: []
---

# Host ports 8080 and 8443 stay free

## Plan

`r-plan` was not invoked. On 13 December 2026 the owner set the rule: no project binds host port 8080 or 8443, so these ports stay free to develop and test other projects.

## Develop

- [R-115](../requirements/github-pipeline.md#r-115): the port table gives no project host port 8080 or 8443. The owner chose on 2026-12-13 that this is a planning rule: no target checks it.
- `references/ports.md` states the rule. The odisee26 row is https on 8443 inside, as odisee26 serves since H-2026-12-13-https-only of odisee26. The erechnung row is 8449 inside and outside, because `java -jar --serve` on the host listened on 8080.
- The glossary has the row "free host port".
- The report `docs/reports/ghcr-launcher-2026-12-11.md` has a section for 13 December 2026 with the host ports of all 10 projects.

## Review

Not invoked yet.

## Release

Not invoked yet.
