# The review page builder: the board

Read `review-page.md` (the core) first; this file is the board page that
`working-log` keeps for every session.

### `board` mode

The board: one page that lists every working-log session, read live from the page's own
database. Spec: `{"mode": "board", "title": "Board", "project": {"name": ...}}` (`repo`,
`heading` and `intro_html` are optional; no sections, no answers). Built with no `--out`, it
goes to `.proofs/pages/<spec name>.html`. Publish it with `capabilities: {"db": {}}`: the
board saves and sends nothing. It runs its own script (`board.js`), not the answers engine.

The page subscribes to the `proofs-board` collection (one document per session) and
redraws on every change: **Needs you** (`state: waiting`, the longest wait first), **Working**
(newest write first) and **Done** (folded). A done row, and any row not written for seven
days, has a **Remove** button that deletes its document. The tab title leads with the
Needs-you count, `(2) Board`, and ages ("waiting 14 min") redraw every 30 seconds. Row text
is set as text, never markup, and only an `https://` `url` becomes the **Open** link.
With no database the page says it fills in when opened as a published artifact; with no
answer in 10 seconds it says it could not reach its database.

`review_page.py --board-row .proofs/session.json --url <session page URL> [--state done]`
prints the session's row as `{"id": ..., "data": {...}}`: `project`, `session`, `repo`,
`url`, the counts `questions`, `checks` and `links` (open links only, not in-page ones),
`first` (the first open question's `ask`, else the first check, else the first open link's
label, at most 140 characters), `state` (`waiting` when any count is above 0, else
`working`, or `done`), `version` and `updated_at` (UTC). The id is `<repo or project>.<session>`
with the answer-id sanitizing. A `--url` that is not `https://` exits 2. The `PROOFS_BOARD`
setting holds the board's URL; `examples/board.json` is a working spec.
