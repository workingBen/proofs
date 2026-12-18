/* The board page (mode "board"): one row per working-log session, read live from the page's
   database. The builder inlines this file in place of engine.js for a board page.
   Collection "proofs-board", one document per session (review_page.py --board-row writes the
   shape). Row values are always set with textContent, never as markup, and only an https://
   url becomes a link. */
(function () {
  "use strict";
  var COLLECTION = "proofs-board";
  var WAIT_MS = 10000, TICK_MS = 30000, OLD_MS = 7 * 24 * 3600 * 1000;
  var S = JSON.parse(document.getElementById("rp-spec").textContent);
  var baseTitle = document.title;
  var statusEl = document.querySelector("[data-board-status]");
  var groups = {};
  Array.prototype.forEach.call(document.querySelectorAll("[data-group]"), function (g) {
    groups[g.getAttribute("data-group")] = {
      root: g, list: g.querySelector("[data-list]"), count: g.querySelector("[data-count]"),
      empty: g.querySelector("[data-empty]")
    };
  });
  var rows = [], db = null, settled = false, loaded = false, timer = null, tick = null;

  function say(text) { statusEl.textContent = text || ""; statusEl.hidden = !text; }

  /* ------------------------------------------------- row values */
  function text(v) { return typeof v === "string" ? v : v === null || v === undefined ? "" : String(v); }
  function count(v) { var n = Number(v); return isFinite(n) && n > 0 ? Math.floor(n) : 0; }
  function when(v) { var t = Date.parse(text(v)); return isNaN(t) ? null : t; }
  function httpsUrl(v) {
    try {
      var u = new URL(text(v));
      return u.protocol === "https:" && u.hostname ? u.href : "";
    } catch (e) { return ""; }
  }
  function normal(id, d) {
    d = d || {};
    var state = d.state === "waiting" || d.state === "done" ? d.state : "working";
    return { id: id, project: text(d.project), session: text(d.session) || id, repo: text(d.repo),
             url: httpsUrl(d.url), questions: count(d.questions), checks: count(d.checks), links: count(d.links),
             first: text(d.first), state: state, version: text(d.version), at: when(d.updated_at) };
  }
  function plural(n, one, many) { return n + " " + (n === 1 ? one : many); }
  function ago(ms) {
    var m = Math.floor(ms / 60000);
    if (m < 1) return "just now";
    if (m < 60) return m + " min";
    var h = Math.floor(m / 60);
    return h < 24 ? h + " h" : Math.floor(h / 24) + " d";
  }
  function ageText(r, now) {
    if (r.at === null) return "";
    var span = ago(Math.max(0, now - r.at));
    if (span === "just now") return r.state === "waiting" ? "waiting just now" : r.state === "done" ? "done just now" : "updated just now";
    return r.state === "waiting" ? "waiting " + span : r.state === "done" ? "done " + span + " ago" : "updated " + span + " ago";
  }

  /* ------------------------------------------------- drawing */
  function el(tag, cls, str) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (str !== undefined) e.textContent = str;
    return e;
  }
  function chip(str) { return el("span", "rp-bchip", str); }
  function rowEl(r, now) {
    var li = el("li", "rp-brow rp-brow-" + r.state);
    li.setAttribute("data-id", r.id);
    var main = el("div", "rp-brow-main");
    var head = el("div", "rp-brow-head");
    head.appendChild(el("b", "rp-brow-session", r.session));
    var where = [r.project, r.repo].filter(Boolean).join(" · ");
    if (where) head.appendChild(el("span", "rp-brow-where", where));
    main.appendChild(head);
    if (r.first) main.appendChild(el("p", "rp-brow-first", r.first));
    var meta = el("div", "rp-brow-meta");
    if (r.questions) meta.appendChild(chip(plural(r.questions, "question", "questions")));
    if (r.checks) meta.appendChild(chip(plural(r.checks, "check", "checks")));
    if (r.links) meta.appendChild(chip(plural(r.links, "page", "pages")));
    var age = el("span", "rp-brow-age", ageText(r, now));
    age.setAttribute("data-age", "");
    meta.appendChild(age);
    main.appendChild(meta);
    li.appendChild(main);
    var act = el("div", "rp-brow-act");
    if (r.url) {
      var a = el("a", "rp-bopen", "Open");
      a.href = r.url; a.target = "_blank"; a.rel = "noopener";
      a.setAttribute("aria-label", "Open " + r.session);
      act.appendChild(a);
    } else {
      act.appendChild(el("span", "rp-bnolink", "No link"));
    }
    if (r.state === "done" || (r.at !== null && now - r.at > OLD_MS)) {
      var b = el("button", "rp-bremove", "Remove");
      b.type = "button";
      b.setAttribute("data-remove", r.id);
      b.setAttribute("aria-label", "Remove " + r.session);
      act.appendChild(b);
    }
    li.appendChild(act);
    return li;
  }
  // Waiting: the one waiting longest first (oldest write). Working and done: newest first.
  function ordered(state) {
    var list = rows.filter(function (r) { return r.state === state; });
    var key = function (r) { return r.at === null ? (state === "waiting" ? Infinity : -Infinity) : r.at; };
    list.sort(function (a, b) { return state === "waiting" ? key(a) - key(b) : key(b) - key(a); });
    return list;
  }
  function draw() {
    var now = Date.now(), waiting = 0;
    ["waiting", "working", "done"].forEach(function (state) {
      var g = groups[state === "waiting" ? "needs" : state], list = ordered(state);
      if (state === "waiting") waiting = list.length;
      g.list.textContent = "";
      list.forEach(function (r) { g.list.appendChild(rowEl(r, now)); });
      g.count.textContent = list.length ? String(list.length) : "";
      if (g.empty) g.empty.hidden = list.length > 0 || !loaded;
      if (state === "done") g.root.hidden = !list.length;
    });
    document.title = (waiting ? "(" + waiting + ") " : "") + baseTitle;
    document.body.setAttribute("data-waiting", String(waiting));
  }
  function ages() {
    var now = Date.now();
    rows.forEach(function (r) {
      var li = document.querySelector('[data-id="' + (window.CSS && CSS.escape ? CSS.escape(r.id) : r.id) + '"] [data-age]');
      if (li) li.textContent = ageText(r, now);
    });
  }

  /* ------------------------------------------------- the database */
  function failed(why) {
    clearTimeout(timer);
    if (!rows.length) say(why);
  }
  function onDocs(snap) {
    settled = loaded = true;
    clearTimeout(timer);
    rows = [];
    (snap && snap.docs || []).forEach(function (d) {
      if (!d || d.exists === false) return;
      rows.push(normal(d.id, typeof d.data === "function" ? d.data() : {}));
    });
    say(rows.length ? "" : "No sessions have written to this board yet.");
    draw();
  }
  function listen(handle) {
    var col = handle && typeof handle.collection === "function" ? handle.collection(COLLECTION) : null;
    if (!col || typeof col.onSnapshot !== "function") { settled = true; say(NO_DB); return; }
    db = handle;
    timer = setTimeout(function () {
      if (!settled) say("Could not reach the board's database. Reload to try again.");
    }, WAIT_MS);
    col.onSnapshot(onDocs, function () {
      settled = true;
      failed("Could not read the board's database. Reload to try again.");
    });
  }
  var NO_DB = "The board fills in when this page is opened as a published claude.ai artifact.";
  function connect() {
    var c = window.claude;
    if (!c || typeof c.use !== "function") return false;
    Promise.resolve().then(function () { return c.use("db"); }).then(function (h) {
      if (h) listen(h); else { settled = true; say(NO_DB); }
    }, function () { settled = true; say(NO_DB); });
    return true;
  }
  say("Loading the board…");
  if (!connect()) {
    window.addEventListener("load", function () {
      if (!connect()) { settled = true; say(NO_DB); }
    }, { once: true });
  }

  document.addEventListener("click", function (e) {
    var b = e.target.closest ? e.target.closest("[data-remove]") : null;
    if (!b || !db) return;
    b.disabled = true;
    Promise.resolve().then(function () { return db.collection(COLLECTION).doc(b.getAttribute("data-remove")).delete(); })
      .then(function () { say(""); }, function () {
        b.disabled = false;
        say("Could not remove that row. Try again.");
      });
  });
  tick = setInterval(function () {
    // A full redraw also moves a row that has just passed seven days; skip it while a control has focus.
    var a = document.activeElement;
    if (a && a.closest && a.closest("[data-list]")) ages(); else draw();
  }, TICK_MS);
  draw();
  window.rpBoard = { rows: function () { return rows.slice(); }, redraw: draw };
})();
