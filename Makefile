# Collection checks. Python runs in Podman on this machine.
# `make` prints help. `make test` runs the full suite.
# `make test-changed` runs the tests that cover the diff.
# `make project-report` writes the generated report.
# Ruff is the formatter and the linter. editorconfig-checker reads
# .editorconfig. diff-cover writes the lines this change touched.

# The full image has make and git, which tests/test_gates.py runs.
PYTHON_IMAGE = docker.io/library/python:3.13
# No install step. Ruff and editorconfig-checker are container images.
SETUP_CMD = true
BUILD_CMD = true
UNIT_TESTS = skills/r-record/scripts/test_record.py skills/r-project-report/scripts/test_project_report.py skills/r-board-merge-report/scripts/test_board_numbers.py skills/r-project-setup/scripts/test_check_docs.py skills/r-project-setup/scripts/test_render_docs.py tests/test_hooks.py tests/test_gates.py tests/test_run_arguments.py tests/test_artifact_cleanup.py tests/test_skills_bump.py tests/test_skills_update_ci.py tests/test_test_changed.py tests/test_container_targets.py tests/test_tool_image.py tests/test_gradle_reports.py tests/test_ci_template.py tests/test_release_tag.py tests/test_release_check.py tests/test_release_dispatch.py tests/test_workflow_sync.py tests/test_keyring_token.py tests/test_typecheck.py tests/test_target_logs.py tests/test_pull_request.py
TEST_CMD = $(PYTHON) -m unittest $(UNIT_TESTS)
TEST_CHANGED_CMD = $(PYTHON) skills/r-project-report/scripts/changed_tests.py
FORMAT_CMD = $(RUFF) format --check
FORMAT_FIX_CMD = $(RUFF) format
LINT_CMD = $(RUFF) check
# No integration entry. The unit tests cover the scripts.
INTEGRATION_CMD = true
COVERAGE_CMD = set -eu; \
	$(COVERAGE_PYTHON) skills/r-project-report/scripts/cover_tests.py $(UNIT_TESTS); \
	REPORT=build/coverage/coverage.xml $(DIFF_COVER)

# report.mk comes before project.mk, so it owns project-report, as in a
# product, and adds test-ids to board-check.
include skills/r-project-report/report.mk
include skills/r-project-setup/project.mk
# This collection is not installed under .claude/skills, so the index
# target is included from the skill source. A product Makefile includes
# project.mk, which includes the installed copy.
include skills/r-record/index.mk
include skills/r-board-merge-report/merge-report.mk
# GH and gh-image for release-dispatch, and pull-request, which closes the
# task of the branch before it opens the pull request (R-162). Without the
# rest of the pipeline. OWNER/NAME is the repository of pull-request.
OWNER ?= rbe
include skills/r-github-pipeline/gh.mk

# release-tag belongs to this collection only. It is no skill. The CI job
# release-tag runs it on a push to main. The merge of the release pull
# request, which raises version in apm.yml (R-205), creates the tag vX.Y.Z, and
# the owner no longer tags by hand. A tag pushed with the token of the
# workflow starts no other workflow. RELEASE_REMOTE is the remote that
# receives the tag.
RELEASE_REMOTE ?= origin

.PHONY: release-tag

# help-group: Delivery
release-tag: ## Tag HEAD with v<version> of apm.yml when that version is higher than the newest v* tag, and push the tag
	@set -eu; \
	version=$$(sed -n 's/^version:[[:space:]]*\([0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*\)[[:space:]]*$$/\1/p' apm.yml | head -n 1); \
	if [ -z "$$version" ]; then printf '%s\n' "release-tag: apm.yml has no version of the form MAJOR.MINOR.PATCH." >&2; exit 1; fi; \
	tag="v$$version"; \
	if git rev-parse -q --verify "refs/tags/$$tag" >/dev/null; then printf '%s\n' "release-tag: the tag $$tag exists. Nothing tagged."; exit 0; fi; \
	newest=$$(git tag -l 'v[0-9]*' | sed -n 's/^v\([0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*\)$$/\1/p' | $(SEMVER_MAX)); \
	if [ -n "$$newest" ]; then \
	  top=$$(printf '%s\n%s\n' "$$newest" "$$version" | $(SEMVER_MAX)); \
	  if [ "$$top" != "$$version" ]; then printf '%s\n' "release-tag: version $$version of apm.yml is not higher than the newest tag v$$newest. Nothing tagged."; exit 0; fi; \
	fi; \
	name=$$(git config user.name || printf '%s' '$(BOT_NAME)'); email=$$(git config user.email || printf '%s' '$(BOT_EMAIL)'); \
	git -c user.name="$$name" -c user.email="$$email" tag -a "$$tag" -m "RalfSkills $$tag" HEAD; \
	git push "$(RELEASE_REMOTE)" "refs/tags/$$tag"; \
	printf '%s\n' "release-tag: created and pushed $$tag."

# release-check belongs to this collection only (R-205). A pull request
# of a change leaves version in apm.yml as it is. Only the release pull
# request changes it, together with docs/releases/ and nothing else. The
# target compares HEAD with DIFF_BASE of tools.mk, the merge base with
# the default branch. On main after the merge, that base is HEAD, so the
# diff is empty.

.PHONY: release-check

# help-group: Delivery
release-check: ## Fail when the branch changes version in apm.yml and also a file other than apm.yml and docs/releases/
	@set -eu; \
	read_version() { sed -n 's/^version:[[:space:]]*\([0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*\)[[:space:]]*$$/\1/p' | head -n 1; }; \
	base=$$($(DIFF_BASE)); \
	old=$$(git show "$$base:apm.yml" 2>/dev/null | read_version || true); \
	new=$$(git show HEAD:apm.yml | read_version); \
	if [ "$$old" = "$$new" ]; then printf '%s\n' "release-check: version $$new is unchanged. This is no release pull request."; exit 0; fi; \
	others=$$(git diff --name-only "$$base" HEAD -- . ':(exclude)apm.yml' ':(exclude)docs/releases/'); \
	if [ -n "$$others" ]; then \
	  printf '%s\n' "release-check: the branch changes version from $$old to $$new and also these files:" $$others "Only the release pull request changes version, and it changes only apm.yml and docs/releases/ (R-205)." >&2; \
	  exit 1; \
	fi; \
	printf '%s\n' "release-check: release pull request from $$old to $$new."

# release-dispatch belongs to this collection only, as release-tag does
# (R-188). The CI job release-tag runs it after release-tag. When HEAD
# carries the tag v<version> of apm.yml, it starts the job skills-update
# of ci.yml on the default branch of each repository in DISPATCH_REPOS
# (owner/name, separated by spaces or lines; it drops the carriage
# returns of a variable edited on the GitHub web page). So a project takes a new tag within
# minutes and does not wait for its nightly run. GH_TOKEN needs the
# permission Actions read and write on those repositories. This
# collection is public and its CI log too: the target prints positions,
# never a repository name. Without DISPATCH_REPOS or GH_TOKEN it starts
# nothing and says so. It tries every repository and fails at the end
# when one dispatch failed.
.PHONY: release-dispatch

# help-group: Delivery
release-dispatch: ## Start skills-update in each repository of DISPATCH_REPOS when HEAD carries the tag of apm.yml
	@set -eu; \
	version=$$(sed -n 's/^version:[[:space:]]*\([0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*\)[[:space:]]*$$/\1/p' apm.yml | head -n 1); \
	tag="v$$version"; \
	if ! git tag --points-at HEAD | grep -qx "$$tag"; then printf '%s\n' "release-dispatch: HEAD does not carry $$tag. Nothing started."; exit 0; fi; \
	if [ -z "$${DISPATCH_REPOS:-}" ]; then printf '%s\n' "release-dispatch: DISPATCH_REPOS is empty. Nothing started. The nightly skills-update takes $$tag."; exit 0; fi; \
	if [ -z "$${GH_TOKEN:-}" ]; then printf '%s\n' "release-dispatch: GH_TOKEN is empty. Nothing started. The nightly skills-update takes $$tag."; exit 0; fi; \
	$(THIS_MAKE) --no-print-directory gh-image; \
	repos=$$(printf '%s\n' "$$DISPATCH_REPOS" | tr -d '\r'); \
	total=$$(printf '%s\n' $$repos | grep -c .); n=0; failed=0; \
	for repo in $$repos; do \
	  n=$$((n + 1)); \
	  if def=$$($(GH) api "repos/$$repo" --jq .default_branch 2>/dev/null) \
	    && $(GH) api -X POST "repos/$$repo/actions/workflows/ci.yml/dispatches" -f ref="$$def" -f 'inputs[job]=skills-update' >/dev/null 2>&1; then \
	    printf '%s\n' "release-dispatch: repository $$n of $$total: started skills-update."; \
	  else \
	    failed=$$((failed + 1)); \
	    printf '%s\n' "release-dispatch: repository $$n of $$total: the dispatch failed." >&2; \
	  fi; \
	done; \
	if [ "$$failed" -gt 0 ]; then printf '%s\n' "release-dispatch: $$failed of $$total dispatches failed for $$tag." >&2; exit 1; fi; \
	printf '%s\n' "release-dispatch: started skills-update in $$total repositories for $$tag."

.DEFAULT_GOAL := help
