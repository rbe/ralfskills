# Requirements of node

The rows that the skill `r-node` owns. `collection.md` says what the status means.

| Id | Title | Status | Statement |
| --- | --- | --- | --- |
| <a id="r-150"></a>R-150 | Checklist for a new package | in force | Before `r-node` adds a package, it checks `package.json` for an overlap, a clear licence, and maintenance. It applies `r-security` and `r-performance` for a risky area. It runs the audit after the add. The reason is that each package is code that nobody reviewed. This applies to a product repository that installs `r-node`, and `r-node` owns this rule. |
| <a id="r-151"></a>R-151 | Vitest facts | in force | `r-node` states three Vitest facts in `references/coverage.md`. An agent run hides the console output of passing tests until `--reporter=default`. A client test sets an environment variable with `vi.stubEnv` and restores it with `vi.unstubAllEnvs`. A test that reads CSS runs under Node, because jsdom replaces each stylesheet with an empty string. This applies to a product repository that installs `r-node`, and `r-node` owns this rule. |
| <a id="r-197"></a>R-197 | TypeScript typecheck in make lint | in force | `make lint` of a TypeScript project runs `tsc --noEmit` once for each tsconfig file in `TYPECHECK_PROJECTS`, after ESLint. `node.mk` sets the shell command `NODE_TYPECHECK` and the default list `tsconfig.json` when it exists. `LINT_CMD` of `templates/Makefile.node` runs `NODE_TYPECHECK`. `make test` runs no typecheck. The reason is that the typecheck is a static check of the source, as ESLint is, and one target owns it in every project. This applies to a product repository that installs `r-node`, and `r-node` owns this rule. |
