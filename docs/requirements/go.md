# Requirements of go

The rows that the skill `r-go` owns. `collection.md` says what the status means.

| Id | Title | Status | Statement |
| --- | --- | --- | --- |
| <a id="r-68"></a>R-68 | Go | in force | `r-go` applies the Go rules when it is installed and the files are Go. Go runs only in Podman, so the host needs no Go toolchain. A Go test file carries its `id:` line as [R-63](project-report.md#r-63) says. This applies to a product repository that installs `r-go`, and `r-go` owns these rules. |
| <a id="r-118"></a>R-118 | Smoke check of a binary | in force | A project that ships a binary runs the built binary once, so a binary that does not start fails the build. A binary of another machine is not run. This applies to a product repository that installs `r-go`, and `r-go` owns this rule. |
| <a id="r-174"></a>R-174 | Extra arguments of the Go runner | in force | `go.mk` has the hook variable `GO_RUN_ARGS`, empty by default. `$(GO_RUN)` places `$(PODMAN_NET_ARGS)` and then `GO_RUN_ARGS` after `GO_OPTS` and before the image, so a later `-e` replaces an earlier one, and go reaches the network behind a proxy. Host mode ignores `GO_RUN_ARGS`. The `run` target of the Go template uses the same arguments. The reason is that gh-sweep copied the whole `podman run` line to add `CGO_ENABLED=0`, and that copy did not carry `PODMAN_NET_ARGS`. This applies to a product repository that installs `r-go`, and `r-go` owns this rule. |
