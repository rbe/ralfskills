# Requirements of shell

The rows that the skill `r-shell` owns. `collection.md` says what the status means.

| Id | Title | Status | Statement |
| --- | --- | --- | --- |
| <a id="r-163"></a>R-163 | Shell project | in force | `r-shell` applies when the code of a project is a shell script. It has the template `templates/Makefile.shell` and the file `shell.mk`. shfmt is the formatter, shellcheck is the linter, bats runs the tests, and kcov measures coverage. Each tool runs in a pinned Podman image, so the host needs no shell tool. `SHELL_FILES` names the scripts, because a script may have no file extension. The template has `install` and `uninstall`, which copy the scripts to `$(PREFIX)/bin`. This applies to a product repository that installs `r-shell`, and `r-shell` owns these rules. |
| <a id="r-211"></a>R-211 | kcov output in a log file | in force | The coverage recipe `SHELL_COVERAGE` of `shell.mk` writes the output of each kcov run to `build/logs/kcov-<file>.log`. It prints that log only when kcov fails, and then stops. `make test` already showed the bats output. The reason is that the `make coverage` step of a project printed 32,566 tokens of script output in CI, and the owner accepted proposal P9 on 13 December 2026. `r-shell` owns this rule. |
