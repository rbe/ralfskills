---
name: r-token-cost-report
description: Writes the token cost report of a repository into build/. It counts the tokens that an agent reads in a task, ranks the largest costs, and proposes changes. Use only when the owner asks for a token cost report.
---

The general rules in `CLAUDE.md` apply.

<purpose>
The token cost report shows the owner which text and which tool output an agent reads, and how many tokens each costs. The owner reads it once and chooses proposals by id. The report is a snapshot: it is a file in `build/`, and Git does not hold it.
</purpose>

<inputs>
- The repository and the projects that the owner names. If the owner names none, measure this repository.
- `CLAUDE.md`, the imported `rules.md`, each `SKILL.md`, each reference, and each file that a step of a skill reads.
- The output of the Make targets that an agent runs, and the logs of the newest green CI run on the default branch.
- The previous token cost report, if the owner gives it or it is still in `build/reports/`.
</inputs>

<steps>
1. Choose a tokenizer. Name it and its limits in the report. If the agent cannot count tokens, count bytes and say so.
2. Count what the agent loads before the first message: `CLAUDE.md`, `rules.md`, and the name and description of each skill.
3. Count each skill body and each reference. Read each `SKILL.md` to find which file each step reads.
4. Run the Make targets that write only `build/`, such as `make project-gaps`, and count their output and the files that a skill reads. Run no target that changes data or an external system.
5. Read the logs of the newest green CI run on the default branch through the GitHub API. Remove the time stamps. Count the part after the first `make` step, and name the largest part of each job.
6. Rank the costs. For each large cost, name the step that reads it and the file or target that makes it.
7. Write proposals. Each has an id `P1`, `P2`, and so on, the change, the place, and the saving as an estimate.
8. Write the report as the output says. Save it as `build/reports/token-cost-YYYY-MM-DD.md`. If that file exists, add `-2`, `-3`, and so on.
9. In the chat, give the ranking, the proposals, and the path of the report. Do not repeat the full report.
</steps>

<rules>
- Change no file other than the report. A proposal that the owner chooses is a task for `r-plan`.
- Each number says how you got it: you counted it, you estimated it from a step of a skill, or you took it from a document.
- Do not mix tokenizers in one table.
- A price comes from a source with its date. If you did not check a price, say so.
- The report is not committed. A copy outside the repository, such as a page on claude.ai, is made only when the owner asks for it.
</rules>

<output>
- Title `Token cost report`, the date, the commit or tag, and the repositories measured.
- `Summary`: a table with rank, cost, tokens for one read, and who reads it.
- `How I measured`: the tokenizer, the targets that ran, and the logs that were read.
- One section for each kind of cost: generated reports, Make output, what loads before the first message, skill bodies and references, indexes, subagents and models.
- `Proposals`: a table with id, change, place, and saving.
- If there is a previous report, `What changed since the previous report`, with the numbers before and after.
</output>
