---
id: H-2026-12-12-releases-and-reports
title: Release notes, reports, and diagrams in the repository
status: started
adrs: [R-204, R-101]
skills: [r-develop, r-review, r-record]
roadmap: []
proposals: []
---

# Release notes, reports, and diagrams in the repository

## Plan

`r-plan` was not invoked. On 12 December 2026 the owner asked to update all documents, diagrams, and reports to v0.35.1, and to keep them in the repository too. Before, the release notes, the adoption audits, and the reviews were only pages and files outside the repository.

## Develop

`docs/releases/` holds 17 release notes and an index with one row for each of the 47 tags. `docs/reports/` holds 19 reports as Markdown, with an index: 9 adoption audits, the GHCR and launcher report, 8 reviews, and the overlap audit. The adoption audit version 18 is new. R-204 states where these files stand, and a unit test checks it. The README section on images and the glossary rows of the launcher and the local image now match v0.35.1. The collection map names the image registry, not releases, and the port table.

## Review

No Review section was written before the merge. The owner merged ralfskills#96 on 12 December 2026.

## Release

The merge of ralfskills#96 into `main` shipped this slice.
