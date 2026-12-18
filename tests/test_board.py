"""The board (Proofs 1.13.0): a `board` mode of the review-page builder, the --board-row CLI
that makes a session's row, and the PROOFS_BOARD setting (type `url`).

The page is driven in Chromium with a fake window.claude whose db has onSnapshot, so a row
can be pushed, sorted, removed and checked for markup safety without a real artifact.
"""
import datetime
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RP = ROOT / "plugin" / "shared" / "review_page"
BUILD = RP / "review_page.py"
EXAMPLE = RP / "examples" / "board.json"
sys.path.insert(0, str(RP))
sys.path.insert(0, str(ROOT / "plugin" / "shared"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import review_page  # noqa: E402
import settings  # noqa: E402
from test_review_page import NODE, playwright_dir  # noqa: E402


def run(*args, cwd=None):
    return subprocess.run([sys.executable, str(BUILD), *map(str, args)], capture_output=True, text=True, cwd=cwd)


def build_example(tmp):
    out = Path(tmp) / "board.html"
    r = run(EXAMPLE, "--out", out)
    assert r.returncode == 0, r.stdout + r.stderr
    return out


SESSION = {
    "mode": "session", "title": "billing", "project": {"name": "Acme", "session": "billing fix", "repo": "acme/app"},
    "version": "v4",
    "questions": [{"qid": "q1", "ask": "Which date format should the CSV export use?", "options": [{"label": "ISO"}]},
                  {"qid": "q2", "ask": "Push it?", "options": [{"label": "Yes"}]}],
    "qa": [{"qaid": "c1", "check": "Open the export file"}],
    "links": [{"label": "Design review", "url": "https://example.com/dr"},
              {"label": "Working", "url": "https://example.com/w", "state": "in-progress"},
              {"label": "Log", "url": "#log"}],
    "entries": [{"id": "M1", "title": "Started", "status": "Done", "lede": "x"}],
}


class BoardRow(unittest.TestCase):
    def row(self, spec=SESSION, url="https://claude.ai/a", *extra):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "session.json"
            p.write_text(json.dumps(spec))
            r = run("--board-row", p, "--url", url, *extra)
            return r, (json.loads(r.stdout) if r.returncode == 0 else None)

    def test_counts_first_state_and_id(self):
        r, row = self.row()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(row["id"], "acme_app.billing_fix~" + review_page.board_doc_id("acme/app.billing fix").split("~")[1])
        d = row["data"]
        self.assertEqual((d["questions"], d["checks"], d["links"]), (2, 1, 1))  # in-progress and in-page links do not count
        self.assertEqual(d["first"], "Which date format should the CSV export use?")
        self.assertEqual((d["state"], d["version"], d["url"]), ("waiting", "v4", "https://claude.ai/a"))
        self.assertEqual((d["project"], d["session"], d["repo"]), ("Acme", "billing fix", "acme/app"))
        stamp = datetime.datetime.strptime(d["updated_at"], "%Y-%m-%dT%H:%M:%SZ")
        self.assertLess(abs((datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) - stamp).total_seconds()), 120)

    def test_id_is_plain_when_nothing_needs_sanitizing(self):
        spec = json.loads(json.dumps(SESSION))
        spec["project"] = {"name": "Acme", "session": "billing-fix"}
        _, row = self.row(spec)
        self.assertEqual(row["id"], "Acme.billing-fix")

    def test_first_falls_back_to_a_check_then_a_link_then_empty(self):
        spec = json.loads(json.dumps(SESSION))
        spec["questions"] = []
        self.assertEqual(self.row(spec)[1]["data"]["first"], "Open the export file")
        spec["qa"] = []
        self.assertEqual(self.row(spec)[1]["data"]["first"], "Design review")
        spec["links"] = [{"label": "Working", "url": "https://example.com/w", "state": "in-progress"}]
        d = self.row(spec)[1]["data"]
        self.assertEqual((d["first"], d["state"], d["links"]), ("", "working", 0))

    def test_sections_form_counts_too(self):
        spec = {"mode": "session", "title": "t", "project": {"name": "A", "session": "s"},
                "sections": [{"kind": "questions", "items": [{"qid": "a", "ask": "One?", "options": [{"label": "x"}]}]},
                             {"kind": "qa", "items": [{"qaid": "b", "check": "Two"}, {"qaid": "c", "check": "Three"}]}]}
        d = self.row(spec)[1]["data"]
        self.assertEqual((d["questions"], d["checks"], d["links"], d["first"]), (1, 2, 0, "One?"))

    def test_first_is_cut_at_140_characters(self):
        spec = json.loads(json.dumps(SESSION))
        spec["questions"][0]["ask"] = "word " * 60
        first = self.row(spec)[1]["data"]["first"]
        self.assertLessEqual(len(first), 140)
        self.assertTrue(first.endswith("…"))

    def test_state_done(self):
        _, row = self.row(SESSION, "https://claude.ai/a", "--state", "done")
        self.assertEqual(row["data"]["state"], "done")
        self.assertEqual(row["data"]["questions"], 2)

    def test_refuses_a_url_that_is_not_https(self):
        for bad in ("http://claude.ai/a", "javascript:alert(1)", "claude.ai/a", "https://", "https://a b"):
            with self.subTest(url=bad):
                r, _ = self.row(SESSION, bad)
                self.assertEqual(r.returncode, 2)
                self.assertIn("https://", r.stderr)

    def test_needs_url_and_a_session_spec(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "s.json"
            p.write_text(json.dumps(SESSION))
            r = run("--board-row", p)
            self.assertEqual(r.returncode, 2)
            self.assertIn("--url", r.stderr)
            p.write_text(json.dumps(dict(SESSION, mode="questions", project={"name": "A", "stream": "s"})))
            r = run("--board-row", p, "--url", "https://claude.ai/a")
            self.assertEqual(r.returncode, 2)
            self.assertIn("session", r.stderr)

    def test_doc_id_matches_the_pages_answer_id_rule(self):
        # engine.js docIdFor: unsafe characters become _, with a base-36 hash of the raw text when any did
        self.assertEqual(review_page.board_doc_id("a.b"), "a.b")
        got = review_page.board_doc_id("acme/app.billing fix")
        self.assertTrue(got.startswith("acme_app.billing_fix~"))
        self.assertRegex(got, r"~[0-9a-z]+$")
        self.assertEqual(got, review_page.board_doc_id("acme/app.billing fix"))
        self.assertNotEqual(got, review_page.board_doc_id("acme/app.billing_fix"))


class BoardBuild(unittest.TestCase):
    def test_example_builds_checks_and_names_the_pill(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = build_example(tmp)
            text = out.read_text()
            self.assertIn(">working-log</span>", text)
            self.assertIn("proofs-board", text)
            self.assertNotIn("proofs-answers", text)  # its own script, not the answers engine
            r = run("--check", out)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_default_out_is_the_pages_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = run(EXAMPLE, cwd=tmp)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertTrue((Path(tmp) / ".proofs" / "pages" / "board.html").exists())
            self.assertIn('capabilities: {"db": {}}', r.stdout)

    def test_a_board_with_no_title_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "b.json"
            p.write_text(json.dumps({"mode": "board"}))
            self.assertEqual(run(p, "--out", Path(tmp) / "b.html").returncode, 1)


DRIVE = r"""
const { chromium } = require(process.argv[2]);
const { launchChromium } = require(process.argv[3]);
const file = "file://" + process.argv[4];
const scenario = process.argv[5];
const now = Date.now();
const iso = (min) => new Date(now - min * 60000).toISOString();
const row = (id, o) => Object.assign({ project: "Acme", repo: "", session: id, url: "https://claude.ai/" + id, questions: 0,
  checks: 0, links: 0, first: "", state: "working", version: "v1", updated_at: iso(1) }, o);
function install(seed) {
  window.__deleted = [];
  window.__docs = seed;
  const col = { onSnapshot: (ok, err) => { window.__ok = ok; window.__err = err;
      ok({ docs: window.__docs.map((d) => ({ id: d.id, exists: d.exists !== false, data: () => Object.freeze(Object.assign({}, d.data)) })) });
      return () => {}; },
    doc: (id) => ({ delete: async () => { window.__deleted.push(id); } }) };
  window.claude = { use: async (n) => (n === "db" ? { collection: (c) => { window.__coll = c; return col; } } : null) };
}
(async () => {
  const browser = await launchChromium(chromium, process.env);
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  const out = {};
  if (scenario === "nodb") {
    await page.goto(file); await page.waitForTimeout(300);
    out.status = await page.locator("[data-board-status]").innerText();
  } else if (scenario === "timeout") {
    await page.addInitScript(() => { window.claude = { use: async () => ({ collection: () => ({ onSnapshot: () => () => {} }) }) }; });
    await page.goto(file); await page.waitForTimeout(500);
    out.early = await page.locator("[data-board-status]").innerText();
    await page.waitForTimeout(10200);
    out.late = await page.locator("[data-board-status]").innerText();
  } else {
    const seed = [
      { id: "w-new", data: row("w-new", { state: "waiting", questions: 1, first: "Newer wait", updated_at: iso(5) }) },
      { id: "w-old", data: row("w-old", { state: "waiting", questions: 2, checks: 1, links: 1, first: "Older wait", updated_at: iso(14) }) },
      { id: "k-old", data: row("k-old", { state: "working", updated_at: iso(180) }) },
      { id: "k-new", data: row("k-new", { state: "working", updated_at: iso(2) }) },
      { id: "d-1", data: row("d-1", { state: "done", updated_at: iso(2880) }) },
      { id: "stale", data: row("stale", { state: "working", updated_at: iso(60 * 24 * 9) }) },
      { id: "http", data: row("http", { state: "working", url: "http://insecure.example/x" }) },
      { id: "js", data: row("js", { state: "working", url: "javascript:alert(1)" }) },
      { id: "xss", data: row("xss", { state: "working", session: "<img src=x onerror=window.__pwned=1>", first: "<b>bold</b>", project: "<i>p</i>" }) },
      { id: "gone", exists: false, data: row("gone", {}) },
    ];
    await page.addInitScript(install, seed);
    await page.goto(file); await page.waitForTimeout(300);
    const ids = (g) => page.locator(`[data-group="${g}"] .rp-brow`).evaluateAll((els) => els.map((e) => e.getAttribute("data-id")));
    await page.locator("details[data-group=done] summary").click();
    out.needs = await ids("needs");
    out.working = await ids("working");
    out.done = await ids("done");
    out.title = await page.title();
    out.collection = await page.evaluate(() => window.__coll);
    out.waitText = await page.locator('[data-id="w-old"]').innerText();
    out.firstOld = await page.locator('[data-id="w-old"] .rp-brow-first').innerText();
    out.chips = await page.locator('[data-id="w-old"] .rp-bchip').allInnerTexts();
    out.workText = await page.locator('[data-id="k-new"] .rp-brow-age').innerText();
    out.doneText = await page.locator('[data-id="d-1"] .rp-brow-age').innerText();
    out.hrefs = await page.locator(".rp-brow").evaluateAll((els) => Object.fromEntries(els.map((e) => [e.getAttribute("data-id"), (e.querySelector("a.rp-bopen") || {}).href || null])));
    out.removes = await page.locator("[data-remove]").evaluateAll((els) => els.map((e) => e.getAttribute("data-remove")).sort());
    out.imgs = await page.locator("img").count();
    out.pwned = await page.evaluate(() => window.__pwned || null);
    out.bold = await page.locator("b:not(.rp-brow-session)").count();
    out.xssText = await page.locator('[data-id="xss"]').innerText();
    // Remove deletes the document
    await page.locator('[data-remove="d-1"]').click(); await page.waitForTimeout(100);
    out.deleted = await page.evaluate(() => window.__deleted);
    // a new snapshot: the wait ends, the title count drops, the row moves
    await page.evaluate(() => { window.__docs = window.__docs.filter((d) => d.id !== "w-new" && d.id !== "w-old"); window.__ok({ docs: window.__docs.map((d) => ({ id: d.id, exists: true, data: () => d.data })) }); });
    out.titleAfter = await page.title();
    out.needsAfter = await ids("needs");
    out.emptyShown = await page.locator('[data-group="needs"] [data-empty]').isVisible();
    for (const w of [1280, 390]) {
      await page.setViewportSize({ width: w, height: 900 });
      out["over" + w] = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    }
  }
  out.errors = errors;
  await browser.close();
  console.log(JSON.stringify(out));
})().catch((e) => { console.log(JSON.stringify({ crash: String(e && e.stack || e) })); process.exit(1); });
"""


@unittest.skipUnless(NODE and playwright_dir(), "Playwright not found")
class BoardPage(unittest.TestCase):
    cache = {}

    def drive(self, scenario):
        if scenario not in self.cache:
            self.cache[scenario] = self.run_page(scenario)
        return self.cache[scenario]

    def run_page(self, scenario):
        with tempfile.TemporaryDirectory() as tmp:
            page = build_example(tmp)
            script = Path(tmp) / "drive.cjs"
            script.write_text(DRIVE)
            r = subprocess.run([NODE, str(script), playwright_dir(), str(RP / "launch.cjs"), str(page), scenario],
                               capture_output=True, text=True, timeout=240)
            res = json.loads(r.stdout.strip().splitlines()[-1])
            self.assertNotIn("crash", res, res)
            self.assertEqual(res["errors"], [], res)
            return res

    def test_no_database_says_it_fills_in_when_published(self):
        self.assertIn("published claude.ai artifact", self.drive("nodb")["status"])

    def test_no_answer_in_ten_seconds_says_it_could_not_reach_the_database(self):
        res = self.drive("timeout")
        self.assertIn("Loading", res["early"])
        self.assertIn("Could not reach", res["late"])

    def test_rows_sorted_into_groups_with_ages_chips_and_title(self):
        res = self.drive("rows")
        self.assertEqual(res["collection"], "proofs-board")
        self.assertEqual(res["needs"], ["w-old", "w-new"])             # the longest wait first
        w = res["working"]                                              # newest write first
        self.assertLess(w.index("k-new"), w.index("k-old"))
        self.assertLess(w.index("k-old"), w.index("stale"))
        self.assertIn("stale", res["working"])
        self.assertEqual(res["done"], ["d-1"])
        self.assertNotIn("gone", res["needs"] + res["working"] + res["done"])  # a snapshot doc that does not exist
        self.assertEqual(res["title"], "(2) Board")
        self.assertEqual(res["chips"], ["2 questions", "1 check", "1 page"])
        self.assertEqual(res["firstOld"], "Older wait")
        self.assertIn("waiting 14 min", res["waitText"])
        self.assertEqual(res["workText"], "updated 2 min ago")
        self.assertEqual(res["doneText"], "done 2 d ago")
        self.assertEqual(res["over1280"], 0)
        self.assertEqual(res["over390"], 0)

    def test_row_text_is_text_and_only_https_is_linked(self):
        res = self.drive("rows")
        self.assertEqual(res["imgs"], 0)
        self.assertIsNone(res["pwned"])
        self.assertEqual(res["bold"], 0)
        self.assertIn("<img src=x onerror=window.__pwned=1>", res["xssText"])
        self.assertEqual(res["hrefs"]["w-old"], "https://claude.ai/w-old")
        self.assertIsNone(res["hrefs"]["http"])
        self.assertIsNone(res["hrefs"]["js"])

    def test_remove_is_for_done_and_week_old_rows_and_deletes_the_document(self):
        res = self.drive("rows")
        self.assertEqual(res["removes"], ["d-1", "stale"])
        self.assertEqual(res["deleted"], ["d-1"])

    def test_a_new_snapshot_redraws_without_a_reload(self):
        res = self.drive("rows")
        self.assertEqual(res["titleAfter"], "Board")
        self.assertEqual(res["needsAfter"], [])
        self.assertTrue(res["emptyShown"])


@unittest.skipUnless(NODE and playwright_dir(), "Playwright not found")
class BoardSmoke(unittest.TestCase):
    def test_smoke_passes_on_the_example(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = run("--smoke", build_example(tmp))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(json.loads(r.stdout)["problems"], [])


class BoardSetting(unittest.TestCase):
    ROW = next(r for r in settings.load_table() if r["key"] == "PROOFS_BOARD")

    def test_row(self):
        self.assertEqual((self.ROW["type"], self.ROW["scope"], self.ROW["group"], self.ROW["default"]),
                         ("url", "user", "read", ""))
        self.assertEqual(self.ROW["label"], "Session board")

    def test_python_validation(self):
        self.assertEqual(settings.validate("PROOFS_BOARD", ""), "")
        self.assertEqual(settings.validate("PROOFS_BOARD", " https://claude.ai/artifacts/x "), "https://claude.ai/artifacts/x")
        for bad in ("http://claude.ai/x", "claude.ai/x", "https://", "https://a b/c", "ftp://x", "javascript:1"):
            with self.subTest(value=bad), self.assertRaises(settings.SettingError):
                settings.validate("PROOFS_BOARD", bad)

    def test_empty_removes_the_key_rather_than_writing_it(self):
        self.assertTrue(settings.removes_key("PROOFS_BOARD", ""))
        self.assertFalse(settings.removes_key("PROOFS_BOARD", "https://claude.ai/x"))

    @unittest.skipUnless(NODE, "node is not installed")
    def test_node_validation_agrees(self):
        probe = ("const s=require(process.argv[1]);const out={};"
                 "for(const v of JSON.parse(process.argv[2])){try{out[v]=s.validate('PROOFS_BOARD',v)}catch(e){out[v]='ERR:'+e.message}}"
                 "console.log(JSON.stringify(out))")
        values = ["", "https://claude.ai/x", "http://claude.ai/x", "https://", "https://a b/c", "nope"]
        r = subprocess.run([NODE, "-e", probe, str(ROOT / "plugin" / "shared" / "settings.cjs"), json.dumps(values)],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        got = json.loads(r.stdout)
        for v in values:
            try:
                want = settings.validate("PROOFS_BOARD", v)
            except settings.SettingError as e:
                want = "ERR:" + str(e)
            self.assertEqual(got[v], want, v)

    def test_settings_page_shows_a_text_box_and_refuses_a_bad_value(self):
        spec = json.loads(subprocess.run([sys.executable, str(ROOT / "plugin" / "shared" / "settings.py"), "--spec"],
                                         capture_output=True, text=True).stdout)
        with tempfile.TemporaryDirectory() as tmp:
            src, out = Path(tmp) / "s.json", Path(tmp) / "s.html"
            src.write_text(json.dumps(spec))
            self.assertEqual(run(src, "--out", out).returncode, 0)
            text = out.read_text()
            self.assertIn('data-set-in="PROOFS_BOARD"', text)
            self.assertIn(" must be empty, or an https:", text)


class BoardDocs(unittest.TestCase):
    def test_docs_and_skill_cover_the_board(self):
        core = (ROOT / "plugin" / "reference" / "review-page.md").read_text()
        self.assertRegex(core, r"`settings` or `board` \(the board: `review-page-board.md`\)")
        self.assertNotIn("### `board` mode", core)  # only working-log reads the board's docs
        ref = (ROOT / "plugin" / "reference" / "review-page-board.md").read_text()
        self.assertIn("### `board` mode", ref)
        skill = (ROOT / "plugin" / "skills" / "working-log" / "SKILL.md").read_text()
        for needle in ("## The board (optional)", "PROOFS_BOARD", "--board-row", "if_version", "--state done", "only the `db` capability"):
            self.assertIn(needle, skill)
        self.assertIn("proofs-board", skill)
        self.assertIn("../../reference/review-page-board.md", skill)
        log = (ROOT / "plugin" / "skills" / "working-log" / "CHANGELOG.md").read_text()
        self.assertTrue(log.splitlines()[2].startswith("- **1.15.0** (2026-12-17)"))
        self.assertTrue((RP / "examples" / "board.json").exists())
        self.assertIn("`PROOFS_BOARD`", (ROOT / "plugin" / "reference" / "settings.md").read_text())


if __name__ == "__main__":
    unittest.main()
