#!/bin/sh
# SessionStart hook: the open-PR reminder (pr-qa). It stays silent unless
# PROOFS_PR_REMINDER is on; see skills/pr-qa/scripts/open_prs_session_start.py.
exec python3 "$CLAUDE_PLUGIN_ROOT/skills/pr-qa/scripts/open_prs_session_start.py"
