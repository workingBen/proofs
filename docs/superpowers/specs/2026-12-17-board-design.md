# The board: which session needs me

Date: 2026-12-17. Status: approved to build (the owner asked for the whole plan built
and merged in one unattended run; every call below was made without him and is listed
on the run's decisions page).

## Problem

A person running 3 to 5 Claude Code sessions has one working-log session page per
session, each at its own URL. Nothing shows all of them at once, so a session that
has been waiting on a question for an hour looks the same as one that is busy. The
idea came from the DeepSeek Harness kanban client, which shows only the sessions that
are running or waiting and marks the one that needs you.

## Shape

An add-on to `working-log`, not a new skill (no new description in every session's
context). One extra page, **the board**: a published artifact whose database holds one
row per session. Each session writes only its own row, every time it republishes its
session page. The board page listens to its database and redraws live.

### Rows: collection `proofs-board`, one document per session

| Field | Meaning |
|---|---|
| `project`, `session`, `repo` | from the session spec's `project` |
| `url` | the session page's published URL (`https://` only; the board links to it) |
| `questions`, `checks`, `links` | counts of open questions, checks and `open` links (in-progress links do not count) |
| `first` | the first open question's `ask`, else the first check, else the first open link's label; at most 140 characters; `""` when nothing is open |
| `state` | `waiting` when any count is above 0, else `working`; `done` when the session has finished (written at cleanup) |
| `version` | the session page's `version` |
| `updated_at` | when the session wrote the row (ISO 8601, UTC) |

Document id: `<repo or project>.<session>` with the same sanitizing as answer ids
(`row_id` in the builder), so one session always writes the same document.

The builder makes the row from the spec, so the counting rule lives in one place:
`review_page.py --board-row .proofs/session.json --url <session page URL>` prints
`{"id": ..., "data": {...}}`. With `--state done` it writes `state: "done"`.

### Writing the row (the session)

Only when the `PROOFS_BOARD` setting holds the board's URL. After every publish of the
session page: run `--board-row`, read the document (`ArtifactData` `get`) for its
version, write it whole (`set`, with that version as `if_version`; no version when it
does not exist yet). A refused write (the version moved) is read again and resent
once. A failure never blocks the session page: say it once in the log and carry on.
At cleanup, write the row once more with `--state done` instead of deleting it; the
reader removes done rows from the board.

### The board page (`"mode": "board"`)

Spec: `{"mode": "board", "title": "Board", "project": {"name": ...}}`, built like every
page, published with `capabilities: {"db": {}}` (no comments: the board has nothing to
send).

- **Needs you**: rows with `state: waiting`, the one waiting longest first. Each row:
  session name (accented), project and repo, the `first` line, chips with the counts
  ("2 questions", "1 check", "1 page"), "waiting 14 min", and **Open** linking to `url`.
- **Working**: `state: working`, most recently updated first, the same row muted, "updated 3 min ago".
- **Done**: folded, with a **Remove** button per row (deletes the document). Rows of any
  state not updated for 7 days also get Remove.
- The tab title leads with the Needs-you count, `(2) Board · Proofs`, so a pinned tab
  shows it. Ages redraw every 30 s. The database is read with `onSnapshot` (one
  subscription), so rows appear without a reload.
- With no database (a local file, signed out) the page says the board fills in when
  opened as a published claude.ai artifact; no answer in 10 s says it could not reach
  its database. Row values are text, never markup; a `url` not starting `https://` is
  shown without a link.
- Same chrome as every Proofs page: header with the `working-log` pill, light and dark
  tokens, one column on a phone.

### Setting

`PROOFS_BOARD`: user scope, group `read`, type `url` (empty, or an `https://` URL),
default empty (off). Label "Session board", help "The board page that lists every
session waiting on you. Empty turns it off." The settings page shows it as a text box.

### Setting it up

When the user asks for the board ("set up the board", "which session needs me"):
build `{"mode": "board", ...}`, publish it with `capabilities: {"db": {}}`, set
`PROOFS_BOARD` to its URL with `settings.py --set` (user scope, so every project's
sessions write to it), then write this session's row. Other sessions start writing
after their next publish (they read the setting when they publish).

## Not in this version

Notifications and a favicon badge, rows from sessions without a session page, rows
for other machines (every session writes, wherever it runs, as long as it has the
setting), any write by the board to a session.
