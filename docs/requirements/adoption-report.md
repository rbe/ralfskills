# Requirements of r-adoption-report

The rows that the skill `r-adoption-report` owns. `collection.md` says what the status means.

| Id | Title | Status | Statement |
| --- | --- | --- | --- |
| <a id="r-2026-12-13-dn7"></a>R-2026-12-13-dn7 | Adoption report in build | in force | `r-adoption-report` writes the adoption report of this collection only when the owner asks for it. For each project in `DISPATCH_REPOS`, the report gives the pinned tag, the CI state of the default branch, the open pull requests, the host port, and the divergences that stay. Two projects with one host port, or a host port that [R-115](github-pipeline.md#r-115) forbids, is an open item. It saves the report as `build/reports/adoption-YYYY-MM-DD.md`, and Git does not hold it. It changes no project and no other file. The reason is that on 13 December 2026 the owner chose a skill for each report and a report in `build/`, because a report is a snapshot of one day. This applies to this collection, and `r-adoption-report` owns the report. |
