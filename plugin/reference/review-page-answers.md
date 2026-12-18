# The review page builder: answers

Read `review-page.md` (the core) first; this file is how a published page saves
answers and wakes the session.

## Answers without Copy: the page's database

On a published claude.ai artifact, the page saves every answer, note and read tick in
the artifact's own small database. You read them there yourself, so the reader does
not have to copy and paste. Copy my replies still works exactly as before and stays
the fallback.

**Publish with the `db` and `comments` capabilities.** On the first publish, pass
`capabilities: {"db": {}, "comments": {}}` to the `Artifact` tool (the build prints
this line). A republish to the same file path (or `url`) that leaves `capabilities`
out keeps them; never pass `capabilities: {}`, which removes them. A non-empty object
replaces the stored set, so the first publish that adds `comments` to an older page
must name `db` too. Nothing else is needed: no access rules and no `user` capability.
A page built before Proofs 1.6.8 has no database code, and one built before 1.8.0 has
no Send to Claude button; rebuild it.

**What the page saves.** One document per card in the collection `proofs-answers`,
read back when the page opens, so a second device shows the same answers. Opening the
page writes nothing. Typing is saved about 0.8 s after the reader pauses
(`DB_DEBOUNCE_MS`); a tap (an option, a decision, a variant, a read tick) is saved at
once; and leaving a text box, switching apps or leaving the page (`blur`,
`visibilitychange`, `pagehide`) sends whatever is still waiting. The document id is `<section id>.<item id>` (`s1.filter-placement`);
characters other than letters, digits and `_ - . ~ : @ +` become `_`, plus a short hash.

| Field | Meaning |
|---|---|
| `id`, `section` | the card's id (`qid`, `qaid`, entry id or review item id) and its section's id |
| `kind` | `question`, `qa`, `log`, `review`, or `extra` (the "Anything else" box: document `_page.extra`) |
| `answer` | question: the option's `value`, the typed text on a text-box-only question, or `null`; qa: `PASS`, `FAIL`, `COULDN'T TEST` or `null`; log: `{group: option}`; review: the decision state (`accept`, `deny`, ...) or `null` |
| `note` | the typed text: a note or a review comment. A text-box-only question (`options: []`) stores what was typed in `answer` instead; rows written before 1.6.9 carry it in `note`, and the page and `--answers` still read them |
| `read` | the read tick (log entries, review items) |
| `variant`, `works_as_designed` | review items only: the picked variant key, and the deny checkbox |
| `updated_at` | when the reader's browser wrote it (ISO 8601, UTC) |
| `page_version`, `page` | which build of the page (the spec's `version`, else a hash of it) and its storage key |
| `rev`, `round` | review items only: the item's fingerprint and round the answer was given on |
| `earlier` | review items only: the reader's answers from earlier rounds of this item, `[{round, answer, note, variant}]`, oldest first |

A cleared answer is written as a document with `answer: null` and an empty `note`,
not deleted. Rows outlive republishes: a card kept on the next version keeps its
answer, so on questions, checks and log pages reuse an id only for the same question.
A card you drop stays in the database, but the page and `--answers` ignore it.
A review item's answer is kept only while the item is unchanged: see **Follow-up
rounds** in `review-page-review.md`.

**Read the answers.** Read the database first, and a pasted Copy export second:

1. `ArtifactData` with `action: "list"`, `url: <the page's URL>`,
   `collection: "proofs-answers"`, `out_dir: ".proofs/answers/<name>"` (each document
   is saved as `<out_dir>/proofs-answers/<id>.json`). A page with more than 100 cards:
   add `query: {"limit": 1000}`.
2. `python3 <plugin root>/shared/review_page/review_page.py --answers .proofs/pages/<name>.html --rows .proofs/answers/<name>`
   prints them as the same text the page's Copy button makes, from the page's own
   engine, so you handle both the same way. Its `sent:` (or `exported:`) line is the
   newest `updated_at`.
3. An empty list means nobody has answered on the published page yet (or they are
   on an older build): ask for the Copy export as before.

**When both arrive and differ**, compare card by card: the newer wins (`updated_at`
for a row, the export's `sent:` / `exported:` stamp for a paste), and say in chat which
one you used and why.

**The sync indicator.** **Saved**: every change is in the store. **Saving…**: a write
is out, or typing is waiting out the 0.8 s pause. **Not saved yet**: a change has not
reached the store; the page keeps retrying with backoff (1 s, doubling, up to 30 s,
and at once when the device comes back online), and Copy stays the way out. On a phone
the bar stays one line: Saved and Saving… show the icon alone (the word is still read
out), and Not saved takes the tally's place until it lands. A change the page never got
to send (the tab closed mid-write) is kept in `localStorage`; on the next load the
indicator says Not saved yet and the page pushes it, unless the stored row is newer.

**When the page cannot save** (a local file, `wifi` mode, an older viewer, a signed-out
viewer, or a viewer who may not write), it keeps working from `localStorage` and Copy
alone, and never blocks or breaks Copy. A refused write stops the saving and leaves the
indicator at Not saved yet. The page's `<body>` carries `data-answers-db`: `on`,
`off`, `unreachable` (no answer in 10 s) or `error`.

**Privacy.** Anyone the page is shared with at Contributor level or above can write
answers, and anyone who can open it can read them. Pages are private by default; share
one only with the people who should answer it, and never ask for a password, key or
other secret on one.

## Send to Claude

A database write starts no turn, so answers saved on the page used to sit unread until
the reader pasted the Copy export anyway. **Send to Claude**, beside Copy in the bar,
posts a short comment with the `comments` capability's `sendToClaude`, which wakes the
session that published the page. Copy stays the fallback.

**When it is on.** The button is enabled only while `canSendToClaude()` answers
`available`, checked when the page opens and again whenever it is shown (switching
back to the tab or app). Otherwise it stays visible but off, with one line under the
bar saying why:

| `canSendToClaude()` | The line |
|---|---|
| `no_session` | This page's Claude session isn't listening; use Copy |
| `writers_only` | Only editors can send; use Copy |
| `off`, anything else | Not available here; use Copy |

**What a tap does.** It saves first: pending answers are sent to the database at once
and the send waits (up to 5 s) for the bar to say **Saved**. If they do not land, it
sends nothing and says "Nothing was sent: your answers are not saved on the page yet.
Use Copy." Then it calls `sendToClaude({anchor, text})`, anchored on the button, where
`text` (under 4 KiB) is a pointer to the rows, not the export:
`<session> page <version>: answered <ids> (<n> of <total>). Read proofs-answers on this artifact.`,
plus `Anything else: <the box>` when it is filled (cut to fit; the database holds
everything). **Sent** shows only after the promise resolves, and nothing ever retries
by itself.

| Result | The line | The button |
|---|---|---|
| sent | Sent. This page updates when Claude has read your answers (usually under a minute). The reply is also in the comments. | on |
| `consent_required` | Not sent. Allow commenting when asked, then tap again. | on |
| `claude_unavailable` | Nothing was sent; use Copy. | rechecked |
| `rate_limited` | Not sent: too many sends just now. Wait a minute, then tap again. | off for a minute |
| `forbidden`, `not_granted`, `capability_*` | Not sent: this view can't send to Claude. Use Copy. | off |
| anything else | Not sent (`code`). Tap again, or use Copy. | on |

**Closing the loop.** The `comments` capability is write-only: the page cannot read
the reply in the thread. So the confirmation is a republish. After a send the page
keeps `{sentAt, fromVersion}` in `localStorage` (under `<storage key>:sent`). On the
next load, a page whose version differs says, in green, "Claude picked up your answers
(sent 9:01 PM, now v14)" and forgets the send; the same version longer than the Send wait setting (`PROOFS_SEND_WAIT_MIN`, default 5 minutes)
later says "Not picked up yet. The session may be busy or closed; Copy still works."

### Sent to Claude: what the session does

The send arrives as a `<task-notification>` of type `artifact-auto-react` naming the
artifact and the thread, after the harness has already posted an automatic reply.

1. **Republish the page first, before any other work.** Read the rows (`ArtifactData`
   `list` of `proofs-answers`, then `review_page.py --answers`), apply them exactly as a
   paste (answered questions to Decided, a log entry "Got your answers"), and republish
   to the same file path. Open views reload by themselves; that is what the reader sees.
2. **Never post a second reply** in the thread.
3. Do the work, then resolve the thread with `ArtifactComments`.

**Limits.** It works only while the publishing session is open and its watch on the
page is armed (every publish arms it). After `/clear`, a closed terminal or a new
session, the button reports `no_session` and Copy is the way; a new session re-arms it
by watching the URL the user gives it. Editors only: a reviewer the page is shared with
uses Copy. The automatic reply is posted by the harness, not by the page or the
session.
