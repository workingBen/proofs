---
name: qa-checklist
version: 1.3.1
allowed-tools:
  - Read(/${CLAUDE_PLUGIN_ROOT}/**)
  - Bash(python3 ${CLAUDE_PLUGIN_ROOT}/shared/review_page/review_page.py *)
description: "Use when shipped work needs checks only the user can run — a real phone, production data, a service you cannot reach — as a PASS / FAIL / COULDN'T TEST list ordered by consequence, with its own export. Checks only: decisions go to questions, visual options to design-review, and working-log hosts the list on its session page."
---

# QA Checklist

A run sheet for the checks you could not do yourself, answered on a page instead of
in chat, where a list of "please verify" items scrolls away for exactly the reason
questions do.

**Results first.** Nothing matters more than a result the user wants. Save tokens by cutting waste, never by cutting a check, an option or a revise pass the result needs (full text: `../../reference/house-rules.md`).

## When it starts on its own

**The first time shipped work has a check only the user can run, put it on a page —
do not wait to be asked.** Chat gets a short copy with the link.

- **The project uses working-log's session page:** add the checks to that page's
  **Checks for you** section (it sits directly under Waiting on you) and republish
  the same URL. The `working-log` skill owns that page; this skill owns how the
  checks on it are written.
- **Otherwise:** publish a standalone checklist page (below).

Not for: decisions or confirmations (the `questions` skill), choosing between
mockups (the `design-review` skill), or checks already green in automated tests.

**Do not post a checklist before the work ships.** An unrunnable list teaches the
user to ignore the section.

## Building it

**Needs the whole plugin.** This skill reads shared files at `../../reference/` and `../../shared/`, relative to its folder. If they are missing, the skill was copied on its own: install the whole plugin (`/plugin install proofs@proofs`) rather than recreating them.

Read `../../reference/review-page.md` and `review-page-answers.md` first. Do not hand-write the page's JavaScript.

- **On the session page:** the `qa` list in working-log's session spec.
- **Standalone:** `"mode": "questions"` with only a `qa` list, built with
  `python3 ${CLAUDE_PLUGIN_ROOT}/shared/review_page/review_page.py .proofs/checks.json --out .proofs/pages/checks.html`.
  `../../shared/review_page/examples/qa-checklist.json` is a working example. Fill `project` with `name`, `session` and `repo`, taking
  the session name the way the `working-log` skill does: the page's header shows the proofs
  mark, a `qa-checklist` pill, the project and the session, so the user can tell which
  session the checks belong to. A page
  with checks and no questions exports as `[qa-checklist v1.0 — results]`; set
  `copy_label` to "Copy my results".

If the same standalone page also asks questions, the questions render first (the
`questions` skill's questions-first rule) and the checks follow.

## Each check carries

- a stable `qaid`, assigned once and never renumbered
- **what to do** (`check`), as an action the user performs, not a feature name
- **what "pass" looks like**, stated explicitly in `why_html`. "Expected: it deletes
  cleanly" is checkable; "verify deletion works" is not
- **why it is on the list**, usually the failure it used to produce, so the user can
  judge severity when it fails
- a notes prompt (`notes_label`) asking for the specific evidence you need. "Paste the
  image URL if it failed" beats "notes"

The page answers each with PASS / FAIL / COULDN'T TEST (the honest answer for a check
blocked by an earlier failure) and counts checks in their own tally (`QA 2 of 7`, or
`checks 2 of 7` on the session page), so they never inflate the open-questions number.

## Rules that matter

- **Order by consequence.** A crash or data-loss check goes first.
- **Say plainly which items you could not verify yourself, and why.** A check you
  were structurally unable to run (no WebKit in the sandbox, no production
  credentials, an egress-blocked image host) is the whole reason the list exists.
  Mark those explicitly.
- **Name the expected non-bugs.** If shipped behavior will look broken but is simply
  not in scope yet, say so on the page, or it comes back as a regression report.
- **State dependencies between items.** "Depends on qa-photos passing first" saves a
  confusing FAIL.
- **Clear what is done.** When results come back, passed checks leave the list
  (onto the session page's Decided list, or the standalone page's settled notes);
  a FAIL stays until its fix ships and is checked again.

## Export format

Results export in their own block. `(NOT CHECKED)` marks an item the user has not
reached, deliberately distinct from a question's `(UNANSWERED)`:

```
[qa-checklist v1.0 — results]
project: acme-app
stream:  attachments release
round:   1
artifact: <the page's published URL>
sent:    2026-07-27T21:58Z

--- QA results ---

QA qa-delete-item | Delete an item that has an attachment
  -> PASS

QA qa-photos | Do inspection photos appear at all — thumbnail and zoom
  -> FAIL
  note: still a broken glyph. URL: https://cdn.example.com/photos/abc123
```

On the session page the same `--- QA results ---` block arrives inside
working-log's export, after the questions.

**Read answers from the page first.** A published page saves every answer in its own database when you publish it with `capabilities: {"db": {}, "comments": {}}` (a republish that leaves `capabilities` out keeps both; the first publish of an older page must name both, and never pass `{}`). Before you ask for a paste, and whenever the user says they ran the checks, read them: `ArtifactData` `list` of `proofs-answers` with `out_dir`, then `review_page.py --answers <page> --rows <out_dir>` prints the same text as the Copy export. The database comes first and a pasted export second; if they differ, the newer (`updated_at` against the export's stamp) wins, and say so. Anyone the page is shared with can write answers; pages are private by default. Details: "Answers without Copy" in `../../reference/review-page-answers.md`. The page's bar says **Saved**, **Saving…** or **Not saved yet**; if the user says it shows Not saved yet, ask for the Copy export, which always has everything.

## Sent to Claude: what the session does

The page's bar has **Send to Claude** beside Copy (the page must be published with `capabilities: {"db": {}, "comments": {}}`). A tap saves the answers, then posts a short comment ("<session> page vN: answered q1, q2 (2 of 3). Read proofs-answers on this artifact.") that wakes this session. It arrives as a `<task-notification>` of type `artifact-auto-react` naming the artifact and the thread, after the harness has already posted an automatic reply there.

1. **Republish the page first, before any other work.** Read `proofs-answers` with `ArtifactData` `list` and `review_page.py --answers`, apply them exactly as you would a paste (answered questions move to Decided, a log entry "Got your answers"), and republish to the same file path. That republish is the user's confirmation: open views reload by themselves and the bar says "Claude picked up your answers". The page cannot read the comment thread, so a reply there alone looks like nothing happened.
2. **Never post a second reply** in the thread: the harness already replied.
3. Do the work the answers ask for, then resolve the thread with `ArtifactComments`.

**Limits.** It works only while the session that published the page is open and its watch on the page is armed (every publish arms it). After `/clear`, a closed terminal or a new session, the button says the session isn't listening and Copy is the way; a new session re-arms it by watching the URL the user gives it. Editors only: a reviewer the page is shared with uses Copy. The automatic reply is posted by the harness, not by the page or the session.

## Verifying

The build runs its own check.
Run `--smoke`. If it reports Playwright missing, run the one-line install it prints (it uses your installed Google Chrome and downloads no browser), then run `--smoke` again; if it still cannot run, say on the page and in chat that the self-check did not run.
Then look at one screenshot at a desktop and a phone width. Publish with `capabilities: {"db": {}, "comments": {}}`, and republish to the same file path so
the URL never changes.

## Where the page goes

Before you publish or save the page, read `../../reference/where-the-page-goes.md` (the path is relative to this skill's folder). The project's `PROOFS_PAGES` setting picks artifact, file or wifi, and that file says what each means and how copy buttons must fall back.
