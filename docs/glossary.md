# Glossary

Each row is one term that the user and the agents use for one thing. `r-record` writes each row. The communication contract says when an agent reads this file.

| Term | Meaning | Path |
| --- | --- | --- |
| ADR | An architecture decision record: one architecture or development rule of a product repository. | `docs/adr/` in a product repository |
| board | The documents under `docs/` that hold the work, the rules, the plans, and the history. | `docs/` |
| divergence | A difference between a project and the pipeline rules that the "Allowed" list of `references/contract.md` does not permit; the project records the rule, what differs, and why. | `docs/pipeline-rules.md` in a product repository |
| free host port | A port of the host that no project binds: 8080 and 8443. The owner keeps them for other projects in development and test. | `skills/r-github-pipeline/references/ports.md` |
| gate | One of the six Make targets that must pass before a change is done. | `skills/r-project-setup/rules.md` |
| glossary | This file: one row for each term that the user and the agents use. | `docs/glossary.md` |
| history file | The report of one open slice, with the sections Plan, Develop, and Review. The close moves its text into the pull request and deletes the file. | `docs/history/` |
| host target | A Make target of a project that runs a tool on the host, because a container cannot reach what it needs; `HOST_TARGETS` names it, and no CI job runs it. | `skills/r-project-setup/references/makefile.md` |
| launcher | The script that `make install` writes to `PREFIX/bin/IMAGE_NAME` (the name in lower case) when `INSTALL_LAUNCHER = 1`; it runs the image of the project. | `skills/r-github-pipeline/templates/launcher.sh` |
| local image | The image that `make image` builds and tags `localhost/NAME:local` only (NAME in lower case); only `publish-container` gives it the registry name. | `skills/r-github-pipeline/container.mk` |
| owner | The human who decides the direction and answers the questions of a project. | none |
| pod | The Podman pod `NAME-pod` that `make run` starts: the image of the project and the members of `POD_MEMBERS_CMD`, with one published port. | `skills/r-github-pipeline/container.mk` |
| pod test | The integration tests that `make pod-test` runs against the image and its members in the pod `NAME-test-pod`. `make integration` runs it when `POD_TEST_CMD` is set. | `skills/r-github-pipeline/container.mk` |
| proposal | The plan of one roadmap row, for work that waits. | `docs/proposals/` in a product repository |
| release note | The note of one tag of this collection: what changed, and what a project changes when it takes the tag. It is the text of the GitHub Release of the tag. | GitHub Releases of `rbe/ralfskills` |
| release pull request | The one pull request that raises `version` in `apm.yml` of this collection, with the release note as its description; an agent opens it only when the owner asks for a release. | `docs/requirements/collection.md` |
| report | A snapshot of one day about this collection or its projects, such as an adoption report, a token cost report, or a state report; a report skill writes it on request, and Git does not hold it. | `build/reports/` |
| requirement row | One rule or one piece of open work of this collection, with the status `in force` or `planned`. | `docs/requirements/` |
| roadmap row | One piece of work, one defect, or one open question of a product repository, in one file. | `docs/roadmap/` in a product repository |
| skill | One directory `skills/r-<name>/` with a `SKILL.md` that an agent loads for one kind of work. | `skills/` |
| slice | One change that ships on its own, from plan to release. | none |
| stage | One of the four skills `r-plan`, `r-develop`, `r-review`, and `r-release`, run in this order. | `skills/` |
| tool image | The one image `localhost/NAME-tools:CHECKSUM` (NAME in lower case) that `tool-image.mk` builds from `tools/Containerfile` for every language of a project. | `skills/r-project-setup/tool-image.mk` |
