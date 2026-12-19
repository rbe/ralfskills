---
name: r-adoption-report
description: Writes the adoption report of this skill collection into build/. It shows which tag each project pins, the CI state, the open pull requests, and the divergences that stay. Use only when the owner asks for an adoption report.
---

The general rules in `CLAUDE.md` apply.

<purpose>
The adoption report shows the owner how far each project follows this collection, on one day. The owner reads it once and decides the open items. The report is a snapshot: it is a file in `build/`, and Git does not hold it.
</purpose>

<inputs>
- The projects are the repositories in the repository variable `DISPATCH_REPOS` of this collection. If the agent cannot read the variable, the owner names the projects.
- The newest tag of this collection, the pull requests merged since that tag, and `version` in `apm.yml` on the default branch.
- The previous adoption report, if the owner gives it or it is still in `build/reports/`.
</inputs>

<steps>
1. Read the newest `v*` tag of this collection and the pull requests merged after it.
2. For each project, read through the GitHub API: the tag that `apm.yml` pins on the default branch, the field `private`, the newest 3 CI runs on the default branch, and the open pull requests without Dependabot.
3. For each failed run, read the failed step and the end of its log. Name the cause only if the log shows it.
4. Read `docs/pipeline-rules.md` of each project for the divergences that stay. If you did not read it again, copy the table of the previous report and say so.
5. Read the host port of each project: `HOST_PORT` or `RUN_HOST_PORT` in its `Makefile`. If both are empty, take the host port that its `docs/pipeline-rules.md` or its `README.md` names, or write `none`. Check the port rules of `r-github-pipeline` (`skills/r-github-pipeline/references/ports.md`): two projects with one host port, a host port of 1024 or lower, or host port 8080 or 8443 is an open item.
6. Write the report as the output says. Save it as `build/reports/adoption-YYYY-MM-DD.md`. If that file exists, add `-2`, `-3`, and so on.
7. In the chat, give the summary, the open items, and the path of the report. Do not repeat the full report.
</steps>

<rules>
- Change no project and no file of this collection. Write only the report.
- Write each pull request and each run as `repository#number` or with its run id, so the owner can find it.
- A statement says how you know it: you read it through the API, you ran it, or another person or agent said it.
- Write times in the time zone of the owner when you know it.
- The report is not committed. A copy outside the repository, such as a page on claude.ai, is made only when the owner asks for it.
</rules>

<output>
- Title `RalfSkills adoption audit`, the date and time, the tag, and the number of projects.
- Summary: at most 5 bold lead sentences, each with one fact.
- `What changed since the previous report`, if there is a previous report.
- `Projects`: one table row for each project: project, pin, CI of the newest run on the default branch, open pull requests, host port.
- One section for each fault that a log shows.
- `Divergences that stay, and why`: project, divergence, reason.
- `Open items for the owner`: each item with the choices and one recommendation.
- `Not verified` and `How I checked`.
</output>
