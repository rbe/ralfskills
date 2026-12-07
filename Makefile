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
UNIT_TESTS = skills/r-record/scripts/test_record.py skills/r-project-report/scripts/test_project_report.py skills/r-board-merge-report/scripts/test_board_numbers.py skills/r-project-setup/scripts/test_check_docs.py skills/r-project-setup/scripts/test_render_docs.py tests/test_hooks.py tests/test_gates.py tests/test_run_arguments.py tests/test_artifact_cleanup.py tests/test_skills_bump.py tests/test_skills_update_ci.py tests/test_test_changed.py tests/test_container_targets.py tests/test_ci_template.py tests/test_release_tag.py tests/test_workflow_sync.py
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

# release-tag belongs to this collection only. It is no skill. The CI job
# release-tag runs it on a push to main. The merge of the pull request that
# raises version in apm.yml (R-173) therefore creates the tag vX.Y.Z, and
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
	newest=$$(git tag -l 'v[0-9]*' | sed -n 's/^v\([0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*\)$$/\1/p' | sort -t. -k1,1n -k2,2n -k3,3n | tail -n 1); \
	if [ -n "$$newest" ]; then \
	  top=$$(printf '%s\n%s\n' "$$newest" "$$version" | sort -t. -k1,1n -k2,2n -k3,3n | tail -n 1); \
	  if [ "$$top" != "$$version" ]; then printf '%s\n' "release-tag: version $$version of apm.yml is not higher than the newest tag v$$newest. Nothing tagged."; exit 0; fi; \
	fi; \
	name=$$(git config user.name || true); email=$$(git config user.email || true); \
	if [ -z "$$name" ]; then name='github-actions[bot]'; fi; \
	if [ -z "$$email" ]; then email='41898282+github-actions[bot]@users.noreply.github.com'; fi; \
	git -c user.name="$$name" -c user.email="$$email" tag -a "$$tag" -m "RalfSkills $$tag" HEAD; \
	git push "$(RELEASE_REMOTE)" "refs/tags/$$tag"; \
	printf '%s\n' "release-tag: created and pushed $$tag."

.DEFAULT_GOAL := help
