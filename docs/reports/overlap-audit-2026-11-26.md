# RalfSkills overlap audit (v0.3.0, 2026-11-26)

A Sonnet agent compared the skills of rbe/ralfskills at v0.3.0 (commit 2c28e37). Paths are under `skills/`. "CT" is `project-setup/templates/CLAUDE.md`. (a) = the same rule stated twice. (b) = the same action done by two skills. Pointers ("invoke X") are not counted. Two findings were checked by hand: finding 1 holds; finding 3 is partly wrong (the exact sentence is in CT once, plan twice, record twice; develop and review do not contain it in that wording). Treat the list as candidates.

1. (a) system-state-report/SKILL.md:24, 45, 48-50 restates the communication contract (CT:53-68): status words ran/read/said, abbreviations, judging words. It says 20 words per sentence; CT says 25.
2. (a) Test `id:` line: CT:40, project-setup/SKILL.md:56, record/SKILL.md:47-49, review/SKILL.md:16, develop/SKILL.md:26.
3. (a) "If the repository keeps `docs/requirements/` and no `docs/adr/`": CT:32, plan/SKILL.md:33 and :41, record/SKILL.md:17 and :40 (agent also named develop:21 and review:14).
4. (a) One line per check row: CT:33, plan/SKILL.md:19, review/SKILL.md:13, record/SKILL.md:21.
5. (a) Include rule for project.mk and sdlc.mk: project-setup/SKILL.md:18, github-pipeline/SKILL.md:44; the `make -f` fallback in project-setup/SKILL.md:68 and record/SKILL.md:14.
6. (a) Podman only: CT:19, project-setup/SKILL.md:69, github-pipeline/SKILL.md:49, python/SKILL.md:22, go/SKILL.md:23, jvm/SKILL.md:21.
7. (a) No second target name, no shell wrapper: github-pipeline/SKILL.md:49-50, project-setup/SKILL.md:32, :66, :70.
8. (a) A `run:` step that is not `make <target>`: review/SKILL.md:22, github-pipeline/SKILL.md:16 and :45, github-pipeline/references/contract.md:22.
9. (b) project-setup and github-pipeline both write the Makefile and .gitignore, run make setup/build/test, read .DEFAULT_GOAL: project-setup/SKILL.md:16-21, 28, 41, 65; github-pipeline/SKILL.md:16, 19, 20, 34; both contract-report.md templates.
10. (a) Secret or personal data in a fixture: CT:41, security/SKILL.md:22, privacy/SKILL.md:21.
11. (a) One method one job: CT:42, develop/SKILL.md:41, review/SKILL.md:17, python/SKILL.md:28, go/SKILL.md:29.
12. (a) Formatter scope and coverage: project-setup/SKILL.md:50 and :54, python/SKILL.md:23-24.
13. (a) Open question or defect is a roadmap row: plan/SKILL.md:23, record/SKILL.md:40-42, system-state-report/SKILL.md:37, review/SKILL.md:11, migrate-docs/SKILL.md:22-23, onboard/SKILL.md:27.
14. (a) Do not weaken a test: CT:41, board-merge/SKILL.md:35.
15. (a/b) History file rules and make toon / board-numbers: board-merge-report/SKILL.md:19, 31-32; board-merge/SKILL.md:19, 33.
16. (a/b) Gates lint and test: CT:39, develop/SKILL.md:32, review/SKILL.md:15, release/SKILL.md:19.
17. (a) Report mode writes nothing: CT:21, project-setup/SKILL.md:44, github-pipeline/SKILL.md:37, system-state-report/SKILL.md:52. make old-board: CT:25, onboard/SKILL.md:17, migrate-docs/SKILL.md:13.
18. (a) Tag rule: release/SKILL.md:30, github-pipeline/SKILL.md:25 and :46, github-pipeline/references/workflow.md:53-57, onboard/SKILL.md:34.
19. (a) Library interface: plan/SKILL.md:31-32, api-design/SKILL.md:27-29; "a storage format ... is an ADR" in plan/SKILL.md:31 and record/references/adr.md.
20. (a) Divergence handling: release/SKILL.md:32, review/SKILL.md:30-31, github-pipeline/SKILL.md:21, github-pipeline/references/contract.md.

Not fully read by the agent: record/references/*, project-setup/references/*, board-merge references.
