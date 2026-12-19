// Print check: prints each page the way a browser's Print → Save as PDF does, draws every PDF
// page to a PNG, measures the pages and lays them out on contact sheets.
//
//   node <skill folder>/scripts/print.cjs pages.json [--out DIR] [--format Letter|A4|Legal] [--dpi 100] [--no-scroll]
//
// Takes the same pages file as capture.cjs (base, pages, states, actions, setup), so a signed-in
// page or an opened state prints too. Each page × state is opened in a 1280-wide desktop
// window, scrolled through (lazy images and reveal-on-scroll sections), every image set to load,
// then switched to print media and printed with the page's own CSS @page size when it sets one,
// else --format (default Letter), with backgrounds.
//
// Writes, per page × state, into --out (default: a "print" folder beside the pages file):
//   <name>-<state>.pdf                the printout
//   <name>-<state>-p-NN.png           each PDF page at --dpi (default 100: a Letter page is 850 × 1100 px)
//   <name>-<state>-sheet-N.png        contact sheets, 12 pages each, flagged pages outlined in red
// and print.json + print-summary.md for the whole run.
//
// Pages are drawn by poppler's pdftoppm when it is installed, else on macOS by pdf_pages.swift
// (PDFKit). With neither, the PDF is still written and the summary says to open it with the
// Read tool (it reads PDFs, 20 pages a call).
//
// Measured (each a finding to look at, not a verdict):
//   - page count;
//   - mostly empty pages: a page that is not the last whose content ends above 45% of its
//     height (a block pushed to the next page, an orphaned list tail), and blank pages;
//   - controls that print: buttons, sliders, form fields, tabs and video players still visible
//     under print media. On paper they do nothing; hide them in @media print or print their
//     current value as text.
// Not measured, so look for them on the sheets: a heading alone at the bottom of a page, a box,
// table row or figure split across pages, a caption parted from its figure, the site's header
// or running header repeated on the cover, tiny type, and links that print with no address.
//
// Exit codes: 0 done; 1 bad arguments or pages file; 2 Playwright or the plugin's shared files
// missing; 6 a page answered an error (not the page; nothing about it is proven).
const fs = require('fs');
const path = require('path');
const cp = require('child_process');

const capture = require(path.join(__dirname, 'capture.cjs'));
const { readPagesFile, PagesFileError, PageFailed, chooseBase, joinUrl, decodePng, loadPlaywright, launchChromium, openPage } = capture;

const FORMATS = ['Letter', 'A4', 'Legal'];
const SHEET_COLS = 4, SHEET_ROWS = 3, SHEET_THUMB = 300;
// Content ending above this share of a page's height, on a page that is not the last, makes it
// "mostly empty". The top and bottom MARGIN_BAND of the page are skipped: running headers,
// footers and page numbers live there, and they would make every page look full.
const EMPTY_BELOW = 0.45;
const MARGIN_BAND = 0.07;
// A pixel counts as ink when any channel is darker than this (paper white is 255; a pale tint
// background such as #f8fafc is not ink, so a tinted box with no text in it still reads empty).
const INK = 235;

// Where a page's content sits, from its decoded PNG: the first and last inked rows inside the
// margin bands, as shares of the page height, or null when nothing in that area is inked.
function pageFill(png) {
  const { width, height, bpp, rows } = png;
  const from = Math.floor(height * MARGIN_BAND), to = Math.ceil(height * (1 - MARGIN_BAND));
  let top = -1, bottom = -1;
  for (let y = from; y < to; y++) {
    const r = rows[y];
    let inked = false;
    for (let x = 0; x < width && !inked; x++) {
      const o = x * bpp;
      if (bpp === 4 && r[o + 3] < 16) continue; // transparent is paper
      if (r[o] < INK || r[o + 1] < INK || r[o + 2] < INK) inked = true;
    }
    if (inked) { if (top < 0) top = y; bottom = y; }
  }
  if (top < 0) return null;
  return { top: round2(top / height), bottom: round2((bottom + 1) / height) };
}

const round2 = (n) => Math.round(n * 100) / 100;

// The page findings for one printout, from each page's fill (null = blank).
function pageFindings(fills) {
  const out = [];
  fills.forEach((f, i) => {
    const n = i + 1, last = n === fills.length;
    if (!f) out.push({ page: n, kind: 'blank', text: `p. ${n}: blank page` });
    else if (!last && f.bottom < EMPTY_BELOW) {
      out.push({ page: n, kind: 'mostly empty', text: `p. ${n}: mostly empty (content ends at ${Math.round(f.bottom * 100)}% of the page); look at what moved to p. ${n + 1}` });
    }
  });
  return out;
}

// Runs in the page under print media: interactive controls still visible on paper.
function printedControls() {
  const sel = 'button, input:not([type=hidden]), select, textarea, video, audio, [role=button], [role=slider], [role=tab], [role=switch], [contenteditable=true]';
  const seen = [];
  for (const el of document.querySelectorAll(sel)) {
    if (el.closest('[aria-hidden=true]')) continue;
    const visible = typeof el.checkVisibility === 'function'
      ? el.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true })
      : !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
    if (!visible) continue;
    const box = el.getBoundingClientRect();
    if (box.width < 2 || box.height < 2) continue;
    const label = (el.getAttribute('aria-label') || el.innerText || el.value || el.getAttribute('title') || '').replace(/\s+/g, ' ').trim().slice(0, 40);
    const type = el.tagName === 'INPUT' ? `input[type=${el.type}]` : (el.getAttribute('role') ? `[role=${el.getAttribute('role')}]` : el.tagName.toLowerCase());
    seen.push({ type, label });
  }
  // Group the same control: a gallery prints the same "Next" button 30 times.
  const groups = new Map();
  for (const s of seen) {
    const k = `${s.type}|${s.label}`;
    groups.set(k, { ...s, count: (groups.has(k) ? groups.get(k).count : 0) + 1 });
  }
  return [...groups.values()];
}

// Draws every page of `pdf` to <out>/<stem>-p-NN.png. Returns { renderer, files } or { renderer: null, note }.
function renderPages(pdf, out, stem, dpi) {
  const clear = () => fs.readdirSync(out).filter((f) => f.startsWith(`${stem}-p-`) && f.endsWith('.png'))
    .forEach((f) => fs.unlinkSync(path.join(out, f)));
  const list = () => fs.readdirSync(out).filter((f) => new RegExp(`^${escapeRe(stem)}-p-\\d+\\.png$`).test(f)).sort();
  clear();
  const tried = [];
  try {
    cp.execFileSync('pdftoppm', ['-r', String(dpi), '-png', pdf, path.join(out, `${stem}-p`)], { stdio: ['ignore', 'pipe', 'pipe'], timeout: 300000 });
    // pdftoppm numbers pages with as many digits as the count needs (-1, -01 or -001): make them two or more.
    for (const f of fs.readdirSync(out)) {
      const m = f.match(new RegExp(`^${escapeRe(stem)}-p-(\\d+)\\.png$`));
      if (m) {
        const name = `${stem}-p-${String(Number(m[1])).padStart(2, '0')}.png`;
        if (name !== f) fs.renameSync(path.join(out, f), path.join(out, name));
      }
    }
    return { renderer: 'pdftoppm', files: list() };
  } catch (e) {
    tried.push(e.code === 'ENOENT' ? 'pdftoppm is not installed' : `pdftoppm failed (${firstLine(e)})`);
  }
  if (process.platform === 'darwin') {
    try {
      cp.execFileSync('swift', [path.join(__dirname, 'pdf_pages.swift'), pdf, out, stem, String(dpi)], { stdio: ['ignore', 'pipe', 'pipe'], timeout: 300000 });
      return { renderer: 'pdfkit', files: list() };
    } catch (e) {
      tried.push(e.code === 'ENOENT' ? 'swift is not installed (xcode-select --install)' : `swift failed (${firstLine(e)})`);
    }
  }
  clear();
  return { renderer: null, files: [], note: `pages not drawn: ${tried.join('; ')}. Open the PDF with the Read tool instead (pages "1-20", then "21-40").` };
}

const escapeRe = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const firstLine = (e) => String((e.stderr && e.stderr.toString()) || e.message || e).trim().split('\n')[0].slice(0, 160);

// Contact sheets: SHEET_COLS × SHEET_ROWS pages each, numbered, flagged pages outlined in red.
async function contactSheets(browser, out, stem, files, flagged) {
  const per = SHEET_COLS * SHEET_ROWS;
  const sheets = [];
  const page = await browser.newPage({ viewport: { width: SHEET_COLS * (SHEET_THUMB + 24) + 24, height: 600 } });
  try {
    for (let s = 0; s * per < files.length; s++) {
      const cells = files.slice(s * per, (s + 1) * per).map((f, i) => {
        const n = s * per + i + 1;
        const src = 'data:image/png;base64,' + fs.readFileSync(path.join(out, f)).toString('base64');
        const bad = flagged.has(n);
        return `<figure${bad ? ' class="bad"' : ''}><img src="${src}"><figcaption>p. ${n}${bad ? ' ⚑' : ''}</figcaption></figure>`;
      }).join('');
      await page.setContent(`<!doctype html><style>
        body{margin:0;padding:12px;background:#64748b;font:600 15px system-ui,sans-serif}
        main{display:grid;grid-template-columns:repeat(${SHEET_COLS},${SHEET_THUMB}px);gap:24px 24px;padding:12px}
        figure{margin:0}img{display:block;width:${SHEET_THUMB}px;background:#fff;outline:1px solid #334155}
        .bad img{outline:4px solid #dc2626}figcaption{color:#fff;text-align:center;padding-top:4px}
        .bad figcaption{color:#fecaca}</style><main>${cells}</main>`, { waitUntil: 'load' });
      const file = `${stem}-sheet-${s + 1}.png`;
      await page.screenshot({ path: path.join(out, file), fullPage: true });
      sheets.push(file);
    }
  } finally {
    await page.close();
  }
  return sheets;
}

function usage() {
  console.error('usage: print.cjs pages.json [--out DIR] [--format Letter|A4|Legal] [--dpi 100] [--no-scroll]');
  process.exit(1);
}

async function main() {
  const argv = process.argv.slice(2);
  const opt = (name) => { const i = argv.indexOf(name); return i >= 0 ? argv[i + 1] : undefined; };
  const cfgPath = argv[0];
  if (!cfgPath || cfgPath.startsWith('--')) usage();
  const format = opt('--format') || 'Letter';
  if (!FORMATS.includes(format)) { console.error(`--format ${format}: use one of ${FORMATS.join(', ')}`); process.exit(1); }
  const dpi = Number(opt('--dpi') || 100);
  if (!(dpi >= 50 && dpi <= 300)) { console.error(`--dpi ${opt('--dpi')}: use a number from 50 to 300`); process.exit(1); }
  let cfg;
  try {
    cfg = readPagesFile(cfgPath, process.env.PROOFS_BASE_URL);
  } catch (e) {
    if (!(e instanceof PagesFileError)) throw e;
    console.error(e.message);
    process.exit(1);
  }
  const out = opt('--out') || path.join(path.dirname(cfgPath), 'print');
  const scroll = !argv.includes('--no-scroll');
  const base = chooseBase(process.env.PROOFS_BASE_URL, cfg.base);
  fs.mkdirSync(out, { recursive: true });
  const setup = cfg.setup ? require(path.resolve(path.dirname(cfgPath), cfg.setup)) : null;

  const { chromium } = loadPlaywright();
  const browser = await launchChromium(chromium, process.env);
  const results = [], failures = [], errors = [];
  try {
    const context = await browser.newContext({ viewport: { width: 1280, height: 800 } });
    const page = await context.newPage();
    page.on('pageerror', (e) => errors.push(e.message));
    if (setup) await setup(page, base);
    for (const p of cfg.pages) {
      const state = p.state || 'default';
      const stem = `${p.name}-${state}`;
      const url = joinUrl(base, p.path);
      try {
        await page.emulateMedia({ media: 'screen' });
        await openPage(page, base, p, scroll);
        await page.evaluate(async () => {
          document.querySelectorAll('img[loading="lazy"]').forEach((i) => { i.loading = 'eager'; });
          const wait = [...document.images].filter((i) => !i.complete)
            .map((i) => new Promise((r) => { i.addEventListener('load', r, { once: true }); i.addEventListener('error', r, { once: true }); }));
          await Promise.race([Promise.all(wait), new Promise((r) => setTimeout(r, 10000))]);
        });
        await page.emulateMedia({ media: 'print' });
        await page.waitForTimeout(300);
        const controls = await page.evaluate(printedControls);
        const pdf = path.join(out, `${stem}.pdf`);
        await page.pdf({ path: pdf, format, preferCSSPageSize: true, printBackground: true });
        const drawn = renderPages(pdf, out, stem, dpi);
        const fills = drawn.files.map((f) => { const png = decodePng(path.join(out, f)); return png ? pageFill(png) : { top: 0, bottom: 1 }; });
        const pages = pageFindings(fills);
        const sheets = drawn.files.length ? await contactSheets(browser, out, stem, drawn.files, new Set(pages.map((x) => x.page))) : [];
        results.push({ page: p.name, state, url, pdf: path.basename(pdf), pageCount: drawn.files.length || null,
          renderer: drawn.renderer, note: drawn.note || null, files: drawn.files, sheets, fills, findings: pages, controls });
      } catch (e) {
        if (!(e instanceof PageFailed)) throw e;
        failures.push({ page: p.name, state, error: e.message });
      }
    }
    await context.close();
  } finally {
    await browser.close();
  }

  fs.writeFileSync(path.join(out, 'print.json'), JSON.stringify({ format, dpi, results, failures, errors }, null, 2) + '\n');
  const lines = [`# Print check (${format}, ${dpi} dpi)`, ''];
  for (const r of results) {
    lines.push(`## ${r.page} ${r.state}: ${r.pageCount ? `${r.pageCount} pages` : 'pages not counted'} (${r.pdf})`);
    if (r.note) lines.push(`- ${r.note}`);
    for (const f of r.findings) lines.push(`- ${f.text}`);
    if (r.controls.length) {
      lines.push(`- controls that print (${r.controls.reduce((n, c) => n + c.count, 0)}): `
        + r.controls.slice(0, 8).map((c) => `${c.type}${c.label ? ` "${c.label}"` : ''}${c.count > 1 ? ` ×${c.count}` : ''}`).join(', ')
        + (r.controls.length > 8 ? `, and ${r.controls.length - 8} more in print.json` : ''));
    }
    if (!r.findings.length && !r.controls.length && r.pageCount) lines.push('- nothing measured; look at the sheets');
    if (r.sheets.length) lines.push(`- sheets: ${r.sheets.join(', ')}`);
    lines.push('');
  }
  lines.push('Not measured, so look on the sheets and open the flagged pages: a heading alone at a page bottom, a box or figure split across pages, a caption parted from its figure, a header repeated on the cover, tiny type, links with no address.');
  if (errors.length) lines.push('', 'Page errors:', ...errors.map((e) => `- ${e}`));
  fs.writeFileSync(path.join(out, 'print-summary.md'), lines.join('\n') + '\n');
  console.log(lines.join('\n'));
  console.log(`\nPDFs, page PNGs, sheets and print.json in ${out}`);
  if (failures.length) {
    console.error(`print FAILED: ${failures.length} page(s) are not the page, so this run proves nothing about them:`);
    for (const f of failures) console.error(`- ${f.page} ${f.state}: ${f.error}`);
    process.exit(6);
  }
}

if (require.main === module) {
  main().catch((e) => {
    console.error(e && e.stack ? e.stack : String(e));
    process.exit(1);
  });
}

module.exports = { pageFill, pageFindings, printedControls, renderPages, EMPTY_BELOW, MARGIN_BAND };
