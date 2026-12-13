# Requirements of r-token-cost-report

The rows that the skill `r-token-cost-report` owns. `collection.md` says what the status means.

| Id | Title | Status | Statement |
| --- | --- | --- | --- |
| <a id="r-2026-12-13-93f"></a>R-2026-12-13-93f | Token cost report in build | in force | `r-token-cost-report` writes the token cost report of a repository only when the owner asks for it. The report counts the tokens of the text that an agent loads and reads and of the tool output that it sees, ranks the costs, and gives proposals with ids. It names its tokenizer and says how it got each number. It saves the report as `build/reports/token-cost-YYYY-MM-DD.md`, and Git does not hold it. It changes no other file. The reason is that on 13 December 2026 the owner chose a skill for each report and a report in `build/`, because a report is a snapshot of one day. This applies to this collection and to a product repository, and `r-token-cost-report` owns the report. |
