# AGENTS.md

Proofs is a Claude Code plugin of 13 skills. Each skill builds a review page (design options, visual QA, copy edits, decision lists) that the user clicks through and pastes back to Claude. The skills are markdown with Python and JavaScript helpers.

## Setup

- Install Python 3.12 and Node 22.
- Run `bin/install-hooks` once. The pre-commit hook runs the privacy scan, the skill checks and the version bump.
- Install ImageMagick and Playwright to run the full test suite, as in `.github/workflows/tests.yml`.

## Commands

- Run the tests with `python3 -m unittest discover -s tests`.
- Run one test file with `python3 -m unittest tests.test_check_skills`.
- Check every skill with `bin/check-skills`.
- Scan for private terms with `bin/privacy-scan --staged` (needs a deny list; the hook supplies it).
- Bump the plugin version with `bin/bump-version` (the pre-commit hook runs it).

## Layout

- `skills/<name>/SKILL.md` holds one skill; its `CHANGELOG.md` lists its versions.
- `shared/` holds the helpers the skills call (review page, capture, settings).
- `reference/` holds the docs that skills link to.
- `hooks/hooks.json` holds the plugin hooks.
- `.claude-plugin/` holds `plugin.json` and `marketplace.json`.
- `tests/` holds the unit tests, `evals/` the trigger evals, `docs/` and `site-src/` the showcase site.

## Conventions

- Write American English in code, comments and docs.
- Add the newest entry first in a skill's `CHANGELOG.md` and match the version in its `SKILL.md` frontmatter.
- Reference plugin files through `${CLAUDE_PLUGIN_ROOT}`.
- Write one-line imperative rules in skill text.
- Keep personal names, emails and local paths out of every file.
- Add or update a test for every behavior change.

## Pull requests

- Branch from the latest `main` and keep one concern per PR.
- Run the unit tests and `bin/check-skills` before opening a PR.
- Let the pre-commit hook bump `.claude-plugin/plugin.json` when files under `skills/`, `shared/`, `reference/` or `hooks/` change.
- CI runs the tests on request (Actions, Run workflow) and weekly, not on every push.
- Leave changes to `AGENTS.md`, `CLAUDE.md` and `.claude/` for the code owner to review.
