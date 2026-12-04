# Requirements of shell

The rows that the skill `r-shell` owns. `collection.md` says what the status means.

| Id | Title | Status | Statement |
| --- | --- | --- | --- |
| <a id="r-38"></a>R-38 | POSIX shell in Make | in force | `r-shell` applies when it is installed and the change is a recipe or a shell command. The shell is POSIX `sh`, and a bash feature needs `CLAUDE.md` to name bash as a requirement row. Recipe rules stay in `r-project-setup`, as [R-44](project-setup.md#r-44) says. This applies to both, and `r-shell` owns these rules. |
| <a id="r-163"></a>R-163 | Shell project | in force | `r-shell` applies when the code of a project is a shell script. It has the template `templates/Makefile.shell` and the file `shell.mk`. shfmt is the formatter, shellcheck is the linter, bats runs the tests, and kcov measures coverage. Each tool runs in a pinned Podman image, so the host needs no shell tool. `SHELL_FILES` names the scripts, because a script may have no file extension. The template has `install` and `uninstall`, which copy the scripts to `$(PREFIX)/bin`. This applies to a product repository that installs `r-shell`, and `r-shell` owns these rules. |
| <a id="r-164"></a>R-164 | Shell coverage and test ids | in force | A bats file carries its `# id:` line as [R-63](project-report.md#r-63) says. `make coverage` runs kcov once for each bats file, with the bats of the bats image, and `shell_cover_map.py` maps each bats file to the scripts it ran. `make test-changed` then selects bats files from that map. This applies to a product repository that installs `r-shell`, and `r-shell` owns these rules. |
