"""The visual-qa print check (print.cjs): page fill math, page findings, and a real printout."""
import functools
import http.server
import json
import os
import shutil
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "plugin" / "skills" / "visual-qa" / "scripts"
PRINT = SCRIPTS / "print.cjs"
NODE = shutil.which("node")
FIXTURES = ROOT / "tests" / "fixtures" / "capture"


def playwright_dir():
    for c in (os.environ.get("PROOFS_PLAYWRIGHT"),
              str(Path.home() / ".cache" / "proofs-playwright" / "node_modules" / "playwright")):
        if c and Path(c).is_dir():
            return c
    return None


def node_eval(js):
    """Runs `js` with print.cjs loaded as `P` and returns what it prints as JSON."""
    code = f"const P = require({json.dumps(str(PRINT))});\n{js}"
    r = subprocess.run([NODE, "-e", code], capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise AssertionError(r.stdout + r.stderr)
    return json.loads(r.stdout)


# A fake decoded PNG: `height` rows of `width` white RGB pixels, with ink rows given.
FAKE_PNG = """
function fake(width, height, inkRows, rgb = [0, 0, 0]) {
  const rows = [];
  for (let y = 0; y < height; y++) {
    const r = Buffer.alloc(width * 3, 255);
    if (inkRows.includes(y)) { r[30] = rgb[0]; r[31] = rgb[1]; r[32] = rgb[2]; }
    rows.push(r);
  }
  return { width, height, bpp: 3, rows };
}
"""


@unittest.skipUnless(NODE, "node not found")
class PageMath(unittest.TestCase):
    def test_fill_reports_first_and_last_inked_rows_as_shares(self):
        out = node_eval(FAKE_PNG + "console.log(JSON.stringify(P.pageFill(fake(40, 100, [20, 30]))));")
        self.assertEqual(out, {"top": 0.2, "bottom": 0.31})

    def test_ink_in_the_margin_bands_is_ignored(self):
        # A running footer at 96% and a header at 3% are not content.
        out = node_eval(FAKE_PNG + "console.log(JSON.stringify(P.pageFill(fake(40, 100, [3, 96]))));")
        self.assertIsNone(out)

    def test_a_pale_tint_is_not_ink(self):
        out = node_eval(FAKE_PNG + "console.log(JSON.stringify(P.pageFill(fake(40, 100, [50], [248, 250, 252]))));")
        self.assertIsNone(out)

    def test_findings_flag_mostly_empty_and_blank_pages_but_not_the_last(self):
        out = node_eval("console.log(JSON.stringify(P.pageFindings(["
                        "{top: 0.1, bottom: 0.9}, {top: 0.1, bottom: 0.2}, null, {top: 0.1, bottom: 0.15}])));")
        self.assertEqual([(f["page"], f["kind"]) for f in out], [(2, "mostly empty"), (3, "blank")])
        self.assertIn("content ends at 20% of the page", out[0]["text"])


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


@unittest.skipUnless(NODE and playwright_dir(), "Playwright not found: set PROOFS_PLAYWRIGHT or install it in ~/.cache/proofs-playwright")
class RealPrintout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = functools.partial(Quiet, directory=str(FIXTURES))
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def run_print(self, tmp, path, *extra):
        cfg = Path(tmp) / "pages.json"
        cfg.write_text(json.dumps({"base": self.base, "pages": [{"name": "r", "path": path}]}))
        out = Path(tmp) / "out"
        env = dict(os.environ, PROOFS_PLAYWRIGHT=playwright_dir())
        r = subprocess.run([NODE, str(PRINT), str(cfg), "--out", str(out), "--dpi", "50", *extra],
                           env=env, capture_output=True, text=True, timeout=300)
        return r, out

    def test_prints_measures_and_lists_controls_that_print(self):
        with tempfile.TemporaryDirectory() as tmp:
            r, out = self.run_print(tmp, "/print-report.html")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertTrue((out / "r-default.pdf").read_bytes().startswith(b"%PDF"))
            data = json.loads((out / "print.json").read_text())
            res = data["results"][0]
            labels = {(c["type"], c["label"]) for c in res["controls"]}
            self.assertIn(("button", "Show more"), labels)
            self.assertIn(("input[type=range]", "Pick a month"), labels)
            self.assertNotIn(("button", "Hidden on paper"), labels)
            if res["renderer"]:
                self.assertEqual(res["pageCount"], 3)
                self.assertEqual([(f["page"], f["kind"]) for f in res["findings"]], [(1, "mostly empty")])
                self.assertEqual(res["sheets"], ["r-default-sheet-1.png"])
                self.assertTrue((out / "r-default-p-01.png").is_file())
            else:
                self.assertIn("Read tool", res["note"])
            self.assertIn("controls that print", (out / "print-summary.md").read_text())

    def test_an_error_page_fails_the_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            r, _ = self.run_print(tmp, "/no-such-page.html")
            self.assertEqual(r.returncode, 6, r.stdout + r.stderr)
            self.assertIn("print FAILED", r.stderr)

    def test_rejects_an_unknown_format(self):
        with tempfile.TemporaryDirectory() as tmp:
            r, _ = self.run_print(tmp, "/print-report.html", "--format", "Tabloid")
            self.assertEqual(r.returncode, 1)
            self.assertIn("--format Tabloid", r.stderr)


if __name__ == "__main__":
    unittest.main()
