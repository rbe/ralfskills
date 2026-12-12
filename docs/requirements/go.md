# Requirements of go

The rows that the skill `r-go` owns. `collection.md` says what the status means.

| Id | Title | Status | Statement |
| --- | --- | --- | --- |
| <a id="r-118"></a>R-118 | Smoke check of a binary | in force | A project that ships a binary runs the built binary once, so a binary that does not start fails the build. A binary of another machine is not run. This applies to a product repository that installs `r-go`, and `r-go` owns this rule. |
