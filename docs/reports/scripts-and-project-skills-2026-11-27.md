# Scripts and project skills in the RalfSkills projects (2026-11-27)

Read-only review. Nothing is deleted yet. Source: the `main`/`master` checkouts of each repository, read with `git ls-files` and `git grep`.

## Project state

| Project | RalfSkills ref | Own skills | Own scripts |
| --- | --- | --- | --- |
| gh-sweep | v0.9.0 | none | none |
| dashboard | v0.9.0 | none | none |
| reelbox | v0.9.0 | none | none |
| erechnung | v0.9.0 | none | 2 |
| ernaehrung | v0.9.0 | none | 3 (+ product entry `bin/ernaehrung.mjs`) |
| odisee26 | v0.9.0 | none | 1 (+ `bin/odidev`, `gradle/odisee-containers.sh`) |
| finanzdesk | v0.9.0 | design, orgme-api | 1 |
| emailtodisk | v0.8.0 | corpus-pipeline, corpus-measure | 5 |
| cloudsync | not on RalfSkills | none | none (no apm.yml, no skills, own Makefile) |

## Project skills

| Skill | Verdict | Reason |
| --- | --- | --- |
| finanzdesk `design` | Keep (project-specific) | Lists the OrgMe tokens and components. ADR-0026 decision 9 keeps it until the views move to the design package. Reviewed in finanzdesk#107. |
| finanzdesk `orgme-api` | Keep (project-specific) | The route list. `test/skill-code-drift.test.mjs` reads it. Later candidate: replace it with a `shared/openapi.json`. |
| emailtodisk `corpus-measure` | Keep (project-specific) | Measurement procedure for prompt, schema, and model changes with `scripts/bench_prompt.py`. No RalfSkills skill has it. `r-performance` asks for a measure, but not this instrument. |
| emailtodisk `corpus-pipeline` | Shrink: merge into ADRs, remove RalfSkills repeats, keep `reference.md` | See below. |

### corpus-pipeline, rule by rule

- Repeats an ADR (the rule cites it): `PipelineSettings` (ADR-0010), `cli.COMMANDS` (ADR-0010), analysis unit (ADR-0005), staleness axes and `prompt_id` (ADR-0007), time zone (ADR-0012), no `urlopen` and no hosted fallback (ADR-0001), no real mailbox (ADR-0002). Verdict: remove from the skill. Add `corpus-pipeline` or the stage names to the `skills` frontmatter of these ADRs so the stages read them.
- Project rule without an ADR: raw versus reviewed reader of `analysis.json`, `shown_path` / `relative_to_root`, domain-neutral words, the test rules (no network, `settings_for`, `synthetic_mailbox`, markers `extraction_facts`, `relation_facts`, `ocr`, `tests/test_cli.py`). Verdict: move into one new ADR (or ADR-0013). `CLAUDE.md` already states `shown_path` and the domain-neutral rule a second time.
- Repeats RalfSkills: Edit or Write instead of an inline Python script (hook `block-python-file-write.sh`), stage each path by name (hook `block-bare-git-add.sh`), check each agent report yourself (Agents section of `rules.md`), see the test fail first ([R-144](../requirements/develop.md#r-144)). Verdict: remove.
- `reference.md` (3,031 words: acquisition, diagnostics, long runs, index and query, prompts): operating manual of `corpus`. Verdict: keep, it is project-specific.
- After this, `corpus-pipeline` holds only the 4 steps that point to `reference.md`, `corpus-measure`, ADR-0001, and `docs/artifacts.md`.

## Scripts

| Script | Caller | Verdict |
| --- | --- | --- |
| finanzdesk `scripts/build-bundle.mjs` | `Containerfile` | Keep. Product build of the server bundle. |
| emailtodisk `scripts/bench_prompt.py` | `corpus-measure` | Keep. |
| emailtodisk `scripts/probe` | `make probe` | Keep. Project dev helper. |
| emailtodisk `scripts/restamp_prompt_hash.py` | `tests/test_restamp.py` | Keep. |
| emailtodisk `scripts/pytest_contract.py` | `make coverage`, `make test-changed` | Merge into `r-python`. It runs pytest in the formats of `r-project-report`, which today runs only `unittest`. Every pytest project needs this. |
| emailtodisk `scripts/fix-omlx-xgrammar.sh` | none | Remove, unless you still repair a Homebrew oMLX install with it. Nothing calls it. |
| odisee26 `scripts/jacoco_repo_paths.py` | `make coverage` | Merge into `r-jvm`. It makes diff-cover find the sources of a multi-module Gradle build. `r-jvm` has no JaCoCo helper. |
| erechnung `scripts/jacoco-coverage.py` | `make report` | Merge into `r-jvm` (or `r-project-report`). It writes `build/summaries/coverage.md` from JaCoCo XML. |
| erechnung `scripts/container-entrypoint.sh` | image build | Keep. Product image. |
| odisee26 `bin/odidev`, `gradle/odisee-containers.sh` | tests, `build.gradle.kts` | Keep. Product tools. |
| ernaehrung `bin/ernaehrung.mjs` | `Containerfile`, `package.json` | Keep. Product entry. |
| ernaehrung `scripts/pack-list.test.mjs` | `make test` | Keep. Test of the package contents. |
| ernaehrung `scripts/client-release.mjs` (+ test) | `publish-client.yml` | Merge into `r-github-pipeline`. dashboard, reelbox, and ernaehrung each check the `client-v*` tag of the client publish in a different way: two inline in the workflow, one as a script. |
