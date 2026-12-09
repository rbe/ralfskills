---
id: H-2026-12-09-pod-gradle-reports
title: Pod of a web image, Gradle tool image and module reports, Java rules, short state report glossary
status: started
adrs: [R-74, R-179, R-189, R-190, R-192, R-193, R-194, R-195, R-196]
skills: [r-develop, r-review, r-record, r-github-pipeline, r-jvm, r-system-state-report]
roadmap: []
proposals: [P-2]
---

# Pod of a web image, Gradle tool image and module reports, Java rules, short state report glossary

## Plan

`r-plan` was not invoked as a skill. The owner asked on 9 December 2026 for five changes. Two came as requests from the simplification report of odisee26: a Gradle tool image that `jvm.mk` owns, and section 8 of a state report as a link. The owner chose three more on decision cards: a pod in `container.mk` with Make variables (answers A, B, A of [P-2](../proposals/P-2.md)), one init script for the reports of a multi-module Gradle build, and the general Java and JUnit rules of erechnung in `r-jvm`.

Two choices were made by the agent without a card. CI keeps the tool image in the Actions cache, not in a registry, because only a human publishes an image. Section 8 of a state report is one link, because the communication contract already defines a new term at its first use.

## Develop

- [R-189](../requirements/github-pipeline.md#r-189) and [R-190](../requirements/github-pipeline.md#r-190): `run` of `container.mk` starts the image in the pod `POD`, and `POD_MEMBERS_CMD` adds containers. [R-179](../requirements/github-pipeline.md#r-179) names the pod.
- [R-192](../requirements/jvm.md#r-192) and [R-193](../requirements/github-pipeline.md#r-193): `jvm.mk` builds or loads the image of `gradle/Containerfile`, and the workflow template caches its tar between the jobs.
- [R-194](../requirements/jvm.md#r-194): `reports.gradle` adds `jacocoRepoReport` and `testRepoReport`, and the template `COVERAGE_CMD` uses them.
- [R-195](../requirements/jvm.md#r-195): `references/java.md` holds the Java and JUnit rules.
- [R-74](../requirements/system-state-report.md#r-74): section 8 links to `docs/glossary.md`.
- Sonnet agents wrote the pod and the Gradle changes. The orchestrator wrote the rows, the Java rules, and the state report change, and re-ran the tests.

## Review

The 424 unit tests passed on the host on 9 December 2026. A Sonnet agent ran `make run` and `make stop` with Podman 4.9.3 for one member and one missing image. It ran `reports.gradle` on a two-module project with Gradle 8.14 and 9.1.0: both reports held both modules.

The odisee26 rollout found a defect: `testRepoReport` called `configureEach` inside its register action, and Gradle refused that at configuration. It also read every `Test` task, so `make coverage` would start the container tests of odisee26. `testRepoReport` now reads only the task `test` of each project. The orchestrator re-ran the two-module project with an extra `Test` task on Gradle 8.14 and 9.1.0: both reports held both modules, and the extra task did not run.

## Release

Not invoked yet.

## Follow-up v0.31.1

The skills update of v0.31.0 opened bump pull requests in 8 projects. In 6 of them `workflow-sync` reported a conflict, because the template changed inside the Gradle blocks that these projects deleted. [R-196](../requirements/github-pipeline.md#r-196) makes `workflow-sync` drop such a block from both templates before the merge. The orchestrator ran the new target on the bump branch of dashboard: it merged without a conflict and added only the header lines and the report paths.
