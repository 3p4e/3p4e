/* BIG DOGMA offer configurator v4 (pitch pages + bigdogma.tech). No libraries.
   <script defer id="bd-offer-js" src="…/configurator.js" data-api="/api/offer" [data-region="rs"] [data-site="1"]>
   One item list for every rank and for EMPEROR: all catalogue items, the package items preset to their included quantity.
   Pricing (mirrors catalog.price; the server recomputes): all package items at/above the included quantity -> package price +
   extras at list price; any package item lowered -> everything a la carte (package saving removed, "Restore package").
   Pitch pages: region fixed per page (data-region). Public site (data-site): the server picks the region from the visitor's IP.
   If this file or the API cannot load, the page keeps its mailto buttons; if a submit fails, a mailto with the selection opens. */
(function () {
  "use strict";
  var me = document.getElementById("bd-offer-js") || document.currentScript;
  var API = ((me && me.getAttribute("data-api")) || "/api/offer").replace(/\/$/, "");
  var SITE = !!(me && me.getAttribute("data-site"));
  var LANGS = ["mk", "sr", "sq", "sl", "en", "zh", "hr", "bg", "fr"], MAPL = { bs: "sr", me: "sr" };
  function pageLang() { var l = (document.documentElement.getAttribute("lang") || "en").slice(0, 2).toLowerCase(); l = MAPL[l] || l; return LANGS.indexOf(l) < 0 ? "en" : l; }
  var lang = pageLang();
  var MAIL = "inf.unit@bigdogma.tech";
  var C = null, R = null, T = null, U = null, region = null, st = null, dlg = null, lastFocus = null;

  function money(n) { var neg = n < 0, fr = lang === "fr", s = Math.abs(Math.round(n)).toString().replace(/\B(?=(\d{3})+(?!\d))/g, fr ? "\u202f" : (lang === "en" || lang === "zh") ? "," : "."); return (neg ? "−" : "") + (fr ? s + " €" : "€" + s); }
  function r10(x) { return Math.round(x / 10) * 10; }
  function el(tag, attrs, kids) {
    var e = document.createElement(tag);
    if (attrs) for (var k in attrs) { var v = attrs[k]; if (v === null || v === undefined || v === false) continue;
      if (k === "text") e.textContent = v; else if (k.slice(0, 2) === "on") e.addEventListener(k.slice(2), v); else if (v === true) e.setAttribute(k, ""); else e.setAttribute(k, v); }
    (kids || []).forEach(function (c) { if (c) e.appendChild(typeof c === "string" ? document.createTextNode(c) : c); });
    return e;
  }
  function company() { var h = document.querySelector("#splash .for em, h1 em"); return h ? h.textContent.trim() : ""; }

  // ------------------------------------------------------------ pricing (mirror of catalog.price)
  function base() { var pk = R.packages[st.pkg]; return pk ? ((st.alt && pk.alt_comps) ? pk.alt_comps : pk.comps) : {}; }
  function inPackage() { var b = base(); for (var k in b) if ((st.items[k] || 0) < b[k]) return false; return true; }
  function compute() {
    var pk = R.packages[st.pkg], units = pk && pk.per ? st.units : 1, b = base(), lines = [], saving = 0, extra = {};
    var mode = pk && inPackage() ? "package" : "alacarte";
    if (mode === "package") {
      var unit = (st.alt && pk.alt_price) ? pk.alt_price : pk.price;
      lines.push({ d: title(), q: units, a: unit * units, k: "base" });
      var ala = 0; for (var c in b) ala += R.addons[c].price * b[c]; saving = (ala - unit) * units;
      if (pk.per) { var mo = 0; C.months_off.forEach(function (m) { if (!mo && units >= m[0]) mo = m[1]; });
        if (mo) lines.push({ d: U.disc_months + " (−" + mo + " %)", a: -r10(unit * units * mo / 100), k: "disc" }); }
      for (var k in st.items) if (st.items[k] > (b[k] || 0)) extra[k] = st.items[k] - (b[k] || 0);
    } else extra = st.items;
    var asum = 0;
    Object.keys(extra).forEach(function (k) { var n = extra[k]; if (!n) return; var a = R.addons[k].price * n * units; asum += a;
      lines.push({ d: T.addons[k] + (n * units > 1 ? " × " + n * units : ""), a: a, k: "addon" }); });
    var off = 0; R.volume.forEach(function (v) { if (!off && asum >= v[0]) off = v[1]; });
    if (mode === "package" && asum) { var rel = 0, bu = ((st.alt && pk.alt_price) ? pk.alt_price : pk.price) * units;
      (C.rel || []).forEach(function (r) { if (!rel && asum * 100 >= r[0] * bu) rel = r[1]; }); off = Math.max(off, rel); }
    if (off) lines.push({ d: U.disc_volume + " (−" + off + " %)", a: -r10(asum * off / 100), k: "disc" });
    if (mode === "alacarte" && pk) {   // monotone: removing an item never makes the selection dearer than the package it came from
      var un = (st.alt && pk.alt_price) ? pk.alt_price : pk.price, esum = 0;
      for (var q in st.items) if (st.items[q] > (b[q] || 0)) esum += R.addons[q].price * (st.items[q] - (b[q] || 0)) * units;
      var eoff = 0; R.volume.forEach(function (v) { if (!eoff && esum >= v[0]) eoff = v[1]; });
      var mo2 = 0; if (pk.per) C.months_off.forEach(function (m) { if (!mo2 && units >= m[0]) mo2 = m[1]; });
      var cap = (un - Math.max(10, r10(un * (C.cap_pct || 2) / 100))) * units - (mo2 ? r10(un * units * mo2 / 100) : 0) + esum - (eoff ? r10(esum * eoff / 100) : 0);
      var cur = lines.reduce(function (s2, l) { return s2 + l.a; }, 0);
      if (cur > cap) lines.push({ d: U.cap, a: cap - cur, k: "disc" });
    }
    if (mode === "package") lines.forEach(function (l) { if (l.k === "disc" && l.a < 0 && l.d.indexOf(U.disc_months) !== 0) saving += -l.a; });
    var net = lines.reduce(function (s, l) { return s + l.a; }, 0), sx = 0;
    if (SLOPC && !(st.quote && st.pkg === "custom") && net > 0) {   // "find the slop" credit (the server decides; this only shows it)
      sx = -Math.max(1, Math.round(net * SLOPC / 100)); lines.push({ d: U.slop + " (−" + SLOPC + " %)", a: sx, k: "slop" }); net += sx; }
    C.pct.forEach(function (p) { if (st[p[0]]) lines.push({ d: T.pct[p[0]] + " (+" + p[1] + " %)", a: r10(net * p[1] / 100), k: p[0] }); });
    var total = lines.reduce(function (s, l) { return s + l.a; }, 0);
    return { lines: lines, total: total, mode: mode, saving: saving, floor: R.min_order, ok: st.quote ? !!(st.brief || "").trim() : total - sx >= R.min_order };
  }

  // ------------------------------------------------------------ dialog
  function close() {
    if (!dlg) return; dlg.remove(); dlg = null; document.documentElement.classList.remove("bdo-lock");
    document.removeEventListener("keydown", onKey, true); if (lastFocus) try { lastFocus.focus(); } catch (e) {}
  }
  function onKey(e) {
    if (!dlg) return;
    if (e.key === "Escape") { e.preventDefault(); close(); return; }
    if (e.key === "Tab") {
      var f = Array.prototype.filter.call(dlg.querySelectorAll("button,input,textarea,select,summary,a[href]"), function (x) { return !x.disabled && x.offsetParent !== null && x.tabIndex >= 0; });
      if (!f.length) return; var a = f[0], z = f[f.length - 1];
      if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); } else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
    }
  }
  function reset() { st.items = {}; var b = base(); for (var k in b) st.items[k] = b[k]; }
  /* open(<rank id>|"custom"|"quote"|<legacy p1..b6>, quoteOnly) */
  function open(id, quote) {
    if (!C) return false;
    if (id === "quote") { id = "custom"; quote = true; }
    id = C.legacy[id] || id;
    if (id !== "custom" && !R.packages[id]) return false;
    st = { pkg: id, alt: false, items: {}, units: R.packages[id] && R.packages[id].per ? R.packages[id].min_units : 1, express: false, rights: false,
           step: 1, quote: !!quote, brief: "", showAll: false, client: (st && st.client) || {} };
    reset();
    lastFocus = document.activeElement;
    dlg = el("div", { "class": "bdo-ov", role: "presentation", onclick: function (e) { if (e.target === dlg) close(); } });
    dlg.appendChild(el("div", { "class": "bdo-box", role: "dialog", "aria-modal": "true", "aria-labelledby": "bdo-title" }));
    document.body.appendChild(dlg); document.documentElement.classList.add("bdo-lock");
    document.addEventListener("keydown", onKey, true);
    render(); return true;
  }
  function rk(id) { return C.rank[id] + " · "; }
  function title() { return st.pkg === "custom" ? rk("custom") + U.custom : rk(st.pkg) + T.packages[st.pkg][st.alt ? "altname" : "name"]; }
  function render(focusSel) {
    var box = dlg.querySelector(".bdo-box"), old = box.querySelector(".bdo-body"), keep = old ? old.scrollTop : 0; box.innerHTML = "";
    box.appendChild(el("div", { "class": "bdo-head" }, [
      el("div", {}, [el("div", { "class": "bdo-eb", text: st.step === 1 ? U.step1 : st.step === 2 ? U.step2 : U.num }), el("h2", { id: "bdo-title", text: title() })]),
      el("button", { type: "button", "class": "bdo-x", "aria-label": U.close, onclick: close, text: "×" })]));
    var body = el("div", { "class": "bdo-body" }), foot = el("div", { "class": "bdo-foot" });
    box.appendChild(body); box.appendChild(foot);
    if (st.step === 1) step1(body, foot); else if (st.step === 2) step2(body, foot); else step3(body, foot);
    if (focusSel) body.scrollTop = keep;
    var f = focusSel && box.querySelector(focusSel); (f || box.querySelector(".bdo-x")).focus({ preventScroll: true });
  }
  function rerender(id) { render(id ? '[data-f="' + id + '"]' : null); }
  function totalBar(foot, btn) {
    var c = compute();
    if (!st.quote) foot.appendChild(slopNote());
    foot.appendChild(el("div", { "class": "bdo-tot", "aria-live": "polite" }, [el("span", { text: U.total }),
      el("b", { text: st.quote ? "—" : money(c.total) }),
      st.quote ? el("small", { text: U.nopriceq }) : !c.ok ? el("small", { "class": "bdo-warn", text: U.below + " (" + U.minorder + ": " + money(c.floor) + ")" })
        : c.mode === "package" && c.saving > 0 ? el("small", { "class": "bdo-save", text: U.saving + ": " + money(c.saving) + " · " + U.vatnote }) : el("small", { text: U.vatnote })]));
    if (btn) foot.appendChild(btn); return c;
  }
  function stepper(id, val, min, max, label, onset) {
    var inp = el("input", { type: "number", inputmode: "numeric", min: min, max: max, value: val, "data-f": id + "-n", "aria-label": label,
      onchange: function () { var v = parseInt(inp.value, 10); if (isNaN(v)) v = min; onset(Math.max(min, Math.min(max, v))); rerender(id + "-n"); } });
    return el("div", { "class": "bdo-step" }, [
      el("button", { type: "button", "aria-label": label + " −", "data-f": id + "-m", disabled: val <= min, onclick: function () { onset(val - 1); rerender(id + "-m"); }, text: "−" }), inp,
      el("button", { type: "button", "aria-label": label + " +", "data-f": id + "-p", disabled: val >= max, onclick: function () { onset(val + 1); rerender(id + "-p"); }, text: "+" })]);
  }
  function itemRow(k, b) {
    var a = R.addons[k]; if (!a) return null;
    var v = st.items[k] || 0, inc = b[k] || 0, max = Math.max(a.max, inc);
    var low = inc && v < inc, line = a.price * v;
    return el("div", { "class": "bdo-item" + (inc ? " bdo-inpkg" : "") + (low ? " bdo-low" : ""), "data-item": k }, [
      el("div", { "class": "bdo-il" }, [el("span", { text: T.addons[k] }),
        inc ? el("small", { "class": "bdo-tag", text: U.inpkg + " × " + inc }) : null,
        el("small", { "class": "bdo-up", text: money(a.price) + " " + U.each })]),
      stepper(k, v, 0, max, T.addons[k], function (n) { if (n) st.items[k] = n; else delete st.items[k]; }),
      el("b", { "class": "bdo-lt", text: v ? money(line) : "—" })]);
  }
  function step1(body, foot) {
    var pk = R.packages[st.pkg], b = base();
    // rank switcher + Package reset
    var bar = el("div", { "class": "bdo-rankbar" });
    var tabs = el("div", { "class": "bdo-ranks2", role: "radiogroup", "aria-label": U.opts });
    var ids = C.ladder_ids.slice(); if (pk && pk.variant) ids.splice(ids.indexOf(String(C.rank[st.pkg] || "KING").toLowerCase()) + 1, 0, st.pkg); ids.push("custom");
    ids.forEach(function (p) {
      var on = st.pkg === p;
      tabs.appendChild(el("button", { type: "button", role: "radio", "aria-checked": on ? "true" : "false", "class": on ? "on" : "", "data-f": "pk-" + p, title: p === "custom" ? U.custom : T.packages[p].name,
        onclick: function () { st.pkg = p; st.alt = false; if (p !== "custom") st.quote = false; if (R.packages[p] && R.packages[p].per) st.units = R.packages[p].min_units; reset(); rerender("pk-" + p); } },
        [el("b", { text: C.rank[p] }), el("small", { text: p === "custom" ? U.from_ + " " + money(R.min_order) : money(R.packages[p].price) + (R.packages[p].per ? "/" + T.units.unit : "") })]));
    });
    bar.appendChild(tabs);
    if (pk) bar.appendChild(el("button", { type: "button", "class": "bdo-reset", "data-f": "reset", disabled: inPackage() && Object.keys(st.items).length === Object.keys(b).length && Object.keys(b).every(function (k) { return st.items[k] === b[k]; }),
      onclick: function () { reset(); rerender("reset"); }, text: U.pkgbtn }));
    body.appendChild(bar);
    if (pk) {
      if (pk.alt_comps) {   // KNIGHT: 5 apartments or 3 interiors (two item lines, preset by the choice)
        var ch = el("div", { "class": "bdo-chips", role: "radiogroup", "aria-label": T.packages[st.pkg].name });
        [[false, T.packages[st.pkg].name], [true, T.packages[st.pkg].altname]].forEach(function (c) {
          ch.appendChild(el("button", { type: "button", role: "radio", "aria-checked": st.alt === c[0] ? "true" : "false", "class": st.alt === c[0] ? "on" : "", "data-f": "alt-" + (c[0] ? 1 : 0), text: c[1],
            onclick: function () { st.alt = c[0]; reset(); rerender("alt-" + (c[0] ? 1 : 0)); } }));
        });
        body.appendChild(ch);
      }
      if (pk.per) body.appendChild(el("div", { "class": "bdo-row" }, [el("span", { "class": "bdo-l", text: T.units.label }),
        stepper("units", st.units, pk.min_units, pk.max_units, T.units.label, function (v) { st.units = v; })]));
      if (!inPackage()) body.appendChild(el("div", { "class": "bdo-notice", role: "status" }, [el("span", { text: U.lowered }),
        el("button", { type: "button", "class": "bdo-go bdo-restore", "data-f": "restore", onclick: function () { var bb = base(); for (var k in bb) if ((st.items[k] || 0) < bb[k]) st.items[k] = bb[k]; rerender("restore"); }, text: U.restore })]));
    } else {
      body.appendChild(el("p", { "class": "bdo-lead", text: U.custom_d }));
      body.appendChild(el("label", { "class": "bdo-row bdo-qt", "for": "bdo-quote" }, [
        el("input", { type: "checkbox", id: "bdo-quote", "data-f": "quote", checked: st.quote, onchange: function (e) { st.quote = e.target.checked; rerender("quote"); } }),
        el("span", {}, [el("b", { text: U.quote }), el("small", { text: U.quote_d })])]));
      var ta = el("textarea", { id: "bdo-brief", rows: 3, maxlength: 3000, "data-f": "brief", required: st.quote, oninput: function () { st.brief = ta.value; upd(); } }); ta.value = st.brief;
      body.appendChild(el("label", { "class": "bdo-fld", "for": "bdo-brief" }, [el("span", { text: U.brief + (st.quote ? " *" : "") }), ta]));
    }
    var wrap = el("div", { "class": st.quote ? "bdo-dim" : "" }); body.appendChild(wrap);
    var shown = {}, first = [];
    Object.keys(b).concat(C.popular, Object.keys(st.items)).forEach(function (k) { if (!shown[k]) { shown[k] = 1; first.push(k); } });
    wrap.appendChild(el("h3", { text: U.items }));
    first.forEach(function (k) { var r = itemRow(k, b); if (r) wrap.appendChild(r); });
    var det = el("details", { "class": "bdo-more", open: st.showAll, ontoggle: function () { st.showAll = det.open; } }, [el("summary", { "data-f": "more", text: U.more })]);
    [["film", U.g_film], ["sector", U.g_sector], ["ver", U.g_ver]].forEach(function (g) {
      var ks = Object.keys(R.addons).filter(function (k) { return R.addons[k].group === g[0] && !shown[k]; }); if (!ks.length) return;
      det.appendChild(el("h4", { text: g[1] })); ks.forEach(function (k) { var r = itemRow(k, b); if (r) det.appendChild(r); });
    });
    wrap.appendChild(det);
    [["express", U.express], ["rights", U.rights]].forEach(function (p) {
      wrap.appendChild(el("label", { "class": "bdo-row", "for": "bdo-" + p[0] }, [el("input", { type: "checkbox", id: "bdo-" + p[0], "data-f": p[0], checked: st[p[0]],
        onchange: function (e) { st[p[0]] = e.target.checked; rerender(p[0]); } }), el("span", { "class": "bdo-l", text: p[1] })]));
    });
    var std = (T.packages.squire.include || []).slice(-1)[0];
    if (std) wrap.appendChild(el("p", { "class": "bdo-note", text: std }));
    var c = compute();
    if (!st.quote && c.lines.length) body.appendChild(summary(c));
    var next = el("button", { type: "button", "class": "bdo-go", "data-f": "next", text: U.next, onclick: function () { if (!compute().ok) return; st.step = 2; render("#bdo-company"); } });
    totalBar(foot, next); next.disabled = !c.ok;
    function upd() { next.disabled = !compute().ok; }
  }
  function summary(c) {
    var li = c.lines.map(function (l) { return el("li", { "class": l.k === "disc" ? "bdo-disc" : "" }, [el("span", { text: l.d }), el("span", { text: st.quote ? "" : money(l.a) })]); });
    if (c.mode === "package" && c.saving > 0 && !st.quote) li.push(el("li", { "class": "bdo-disc" }, [el("span", { text: U.saving }), el("span", { text: money(c.saving) })]));
    return el("div", { "class": "bdo-sum" }, [el("ul", {}, li)]);
  }
  var FIELDS = [["company", "text", 1, "organization"], ["name", "text", 1, "name"], ["email", "email", 1, "email"], ["country", "text", 1, "country-name"],
                ["address", "text", 0, "street-address"], ["vat", "text", 0, "off"], ["phone", "tel", 0, "tel"], ["notes", "textarea", 0, "off"]];
  function step2(body, foot) {
    var form = el("form", { "class": "bdo-form", novalidate: true, onsubmit: function (e) { e.preventDefault(); submit(form); } });
    FIELDS.forEach(function (f) {
      var id = "bdo-" + f[0], lab = U[f[0]] + (f[2] ? " *" : "");
      var inp = f[1] === "textarea" ? el("textarea", { id: id, name: f[0], rows: 3, maxlength: 2000 }) : el("input", { id: id, name: f[0], type: f[1], required: !!f[2], autocomplete: f[3], maxlength: f[0] === "email" ? 200 : 160 });
      inp.value = st.client[f[0]] || ""; inp.addEventListener("input", function () { st.client[f[0]] = inp.value; });
      form.appendChild(el("label", { "class": "bdo-fld", "for": id }, [el("span", { text: lab }), inp, el("em", { "class": "bdo-err", id: id + "-e", "aria-live": "polite" })]));
    });
    form.appendChild(el("div", { "class": "bdo-hp", "aria-hidden": "true" }, [el("label", {}, ["Website", el("input", { name: "website", tabindex: "-1", autocomplete: "off" })])]));
    form.appendChild(el("label", { "class": "bdo-row", "for": "bdo-ok" }, [el("input", { type: "checkbox", id: "bdo-ok", required: true, "aria-describedby": "bdo-priv" }), el("span", { "class": "bdo-l", text: U.consent + " *" })]));
    form.appendChild(el("p", { "class": "bdo-priv", id: "bdo-priv", text: U.privacy }));
    body.appendChild(form);
    body.appendChild(summary(compute()));
    var back = el("button", { type: "button", "class": "bdo-back", text: U.back, onclick: function () { st.step = 1; render("[data-f=next]"); } });
    var go = el("button", { type: "button", "class": "bdo-go", "data-f": "submit", text: U.submit, onclick: function () { submit(form); } });
    foot.appendChild(back); totalBar(foot, go);
  }
  function selection() {
    return { pkg: st.pkg, alt: st.alt, units: st.units, items: JSON.parse(JSON.stringify(st.items)), express: st.express, rights: st.rights, brief: st.brief, quote_only: st.quote };
  }
  function submit(form) {
    var bad = null;
    FIELDS.forEach(function (f) {
      var i = form.querySelector("#bdo-" + f[0]), e = form.querySelector("#bdo-" + f[0] + "-e"), v = (i.value || "").trim();
      var err = f[2] && !v ? U.req : (f[0] === "email" && v && !/^[^@\s<>]+@[^@\s<>]+\.[A-Za-z]{2,}$/.test(v)) ? U.req : "";
      e.textContent = err; i.setAttribute("aria-invalid", err ? "true" : "false"); if (err && !bad) bad = i;
    });
    var ok = form.querySelector("#bdo-ok"); if (!ok.checked && !bad) bad = ok;
    ok.setAttribute("aria-invalid", ok.checked ? "false" : "true");
    if (bad) { bad.focus(); return; }
    var btn = dlg.querySelector("[data-f=submit]"); btn.disabled = true; btn.textContent = U.sending;
    var payload = { lang: lang, region: SITE ? "" : region, page: location.href.split("#")[0], sel: selection(), client: st.client, consent: true, hp: form.querySelector("[name=website]").value };
    fetch(API, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok || !j.number) throw new Error(j.error || r.status); return j; }); })
      .then(function (j) { st.res = j; st.step = 3; render(".bdo-dl"); download(j); if (j.slop) credit(); })
      .catch(function () { btn.disabled = false; btn.textContent = U.submit; alert(U.err); mailto(); });
  }
  function pdfUrl(j) { return /^https?:/.test(j.pdf_url) ? j.pdf_url : API.replace(/\/api\/offer$/, "") + j.pdf_url; }
  function download(j) { try { var a = el("a", { href: pdfUrl(j), download: j.number + ".pdf", style: "display:none" }); document.body.appendChild(a); a.click(); a.remove(); } catch (e) {} }
  function step3(body, foot) {
    var j = st.res;
    body.appendChild(el("div", { "class": "bdo-done" }, [el("div", { "class": "bdo-ok", "aria-hidden": "true", text: "✓" }), el("h3", { text: U.done }),
      el("p", {}, [U.num + ": ", el("b", { "class": "bdo-num", text: j.number })]),
      el("a", { "class": "bdo-go bdo-dl", href: pdfUrl(j), download: j.number + ".pdf", text: U.dl }), el("small", { text: U.vatnote })]));
    foot.appendChild(el("button", { type: "button", "class": "bdo-back", text: U.close, onclick: close }));
  }
  function mailto() {
    var c = compute(), cl = st.client || {}, co = company();
    var body = [title()].concat(c.lines.map(function (l) { return "- " + l.d + (st.quote ? "" : "  " + money(l.a)); }))
      .concat(["", U.total + ": " + (st.quote ? "—" : money(c.total)), st.brief ? "\n" + st.brief : "", "", [cl.company, cl.name, cl.email, cl.country, cl.address, cl.vat, cl.phone].filter(Boolean).join("\n"), cl.notes || "", "", location.href.split("#")[0]]).join("\n");
    location.href = "mailto:" + MAIL + "?subject=" + encodeURIComponent((co ? co + " - " : "") + title()) + "&body=" + encodeURIComponent(body.slice(0, 1800));
  }

  // ------------------------------------------------------------ wire the offer section
  function wire() {
    Array.prototype.forEach.call(document.querySelectorAll("#offer [data-pkg], #pricing [data-pkg]"), function (card) {
      if (card.closest("#bdcust")) return;
      var pid = card.getAttribute("data-pkg");
      var b = card.querySelector(".btn.want") || card.querySelector(".btn");
      if (!b) { var h = card.querySelector("h3"); if (!h) return; b = el("a", { "class": "btn a want", href: "mailto:" + MAIL + "?subject=" + encodeURIComponent(h.textContent.trim()), text: lang === "zh" ? "我要！" : lang === "fr" ? "JE LE VEUX !" : "I WANT IT!" }); card.appendChild(b); }
      b.setAttribute("aria-haspopup", "dialog");
      b.addEventListener("click", function (e) { if (open(pid)) e.preventDefault(); });
    });
    Array.prototype.forEach.call(document.querySelectorAll("#bdcust [data-bd]"), function (b) {
      b.setAttribute("aria-haspopup", "dialog");
      b.addEventListener("click", function (e) { if (open("custom", b.getAttribute("data-bd") === "quote")) e.preventDefault(); });
    });
    window.BDOffer = { open: open, close: close, region: function () { return region; } };
  }
  // public site: fill the rank cards with the prices of the visitor's market ([data-price-for=<rank id>], [data-bd-market])
  function fillSite() {
    if (!SITE) return;
    Array.prototype.forEach.call(document.querySelectorAll("[data-price-for]"), function (e) {
      var p = e.getAttribute("data-price-for"), pk = R.packages[p];
      e.textContent = p === "custom" ? U.from_ + " " + money(R.min_order) : pk ? (pk.per ? U.from_ + " " : "") + money(pk.price) + (pk.per ? " / " + T.units.unit : "") : "";
    });
    Array.prototype.forEach.call(document.querySelectorAll("[data-bd-market]"), function (e) { e.textContent = U.market + (C.market ? " · " + C.market : ""); });
    // v4: the rank cards' name and contents come from the live catalogue too (the site build bakes the strings of its own day)
    Array.prototype.forEach.call(document.querySelectorAll("article.rk[data-pkg]"), function (card) {
      var p = card.getAttribute("data-pkg"), P = T.packages[p]; if (!P || p === "custom") return;
      var nm = card.querySelector(".rks"); if (nm) { nm.removeAttribute("@"); nm.removeAttribute("data-i"); nm.textContent = P.name; }
      var ul = card.querySelector("ul"), li0 = ul && ul.querySelector("li"); if (!li0) return;
      var tpl = li0.cloneNode(true); while (ul.firstChild) ul.removeChild(ul.firstChild);
      P.include.slice(0, -1).forEach(function (x) {
        var li = tpl.cloneNode(true), sp = li.querySelector("span"); if (sp) { sp.removeAttribute("@"); sp.removeAttribute("data-i"); sp.textContent = x; } else li.textContent = x; ul.appendChild(li);
      });
    });
  }
  // pitch pages carry static rank cards (price + contents written when the page was built): refresh them from the catalogue so a bundle change reaches every live page
  var V3NAMES = ["两部影片", "Dva filma", "Dy filma", "Film kryesor + set", "Glavni film + paket", "Glavni film + set", "Hero film + set", "Pilot + key frames", "Pilot + klipe të shkurtra", "Pilot + ključni kadri", "Pilot + ključni kadrovi", "Pilot + kratki klipovi", "Pilot + kratki posnetki", "Pilot + kuadro kryesore", "Pilot + spin-offovi", "Pilot + spin-offs", "Two films", "Главен филм + комплект", "Главен филм + сет", "Два филма", "Пилот + клучни кадри", "Пилот + ключови кадри", "Пилот + кратки клипови", "Пилот + спин-офи", "主片 + 套装", "双影片", "试点 + 关键画面", "试点 + 衍生短片"];
  function fillCards() {
    if (SITE) return;
    Array.prototype.forEach.call(document.querySelectorAll(".card[data-pkg]"), function (c) {
      var p = c.getAttribute("data-pkg"), pk = R.packages[p], P = T.packages[p]; if (!pk || !P) return;
      var amt = c.querySelector(".amt"), txt = c.querySelector("p"), m = money(pk.price), u = T.units.unit;
      if (amt) amt.textContent = pk.per ? (lang === "zh" ? m + " / " + u + U.from_ : U.from_ + " " + m + " / " + u) : m;
      if (txt) txt.textContent = P.include.slice(0, -1).join(" · ");
      var sub = c.querySelector(".bdo-sub");   // v4: a card still titled with its v3 default name gets the new name (custom page titles stay)
      if (sub && V3NAMES.indexOf(sub.textContent.trim()) >= 0) sub.textContent = P.name;
    });
  }
  var wired = false, SLOPC = 0, LOGGED = false;
  // Slop Hunt note above the total (owner 2026-11-29: the discount line alone was not noticed)
  var SN = { en: ["Your Slop Hunt discount ({p} %) is applied to this offer.", "Found an AI mistake in Slop Hunt? Log in and the discount is applied here.", "Log in", "Play Slop Hunt"],
    mk: ["Вашиот попуст од Лов на грешки ({p} %) е вклучен во оваа понуда.", "Најдовте АИ грешка во Лов на грешки? Најавете се и попустот се пресметува тука.", "Најава", "Играј Лов на грешки"],
    sr: ["Vaš popust iz Lova na greške ({p} %) je uračunat u ovu ponudu.", "Pronašli ste AI grešku u Lovu na greške? Prijavite se i popust se računa ovde.", "Prijava", "Igraj Lov na greške"],
    hr: ["Vaš popust iz Lova na greške ({p} %) uračunat je u ovu ponudu.", "Pronašli ste AI grešku u Lovu na greške? Prijavite se i popust se računa ovdje.", "Prijava", "Igraj Lov na greške"],
    sl: ["Vaš popust iz Lova na napake ({p} %) je upoštevan v tej ponudbi.", "Ste v Lovu na napake našli napako AI? Prijavite se in popust se upošteva tukaj.", "Prijava", "Igraj Lov na napake"],
    sq: ["Zbritja juaj nga Gjuetia e gabimeve ({p} %) është përfshirë në këtë ofertë.", "Gjetët një gabim të AI në Gjuetinë e gabimeve? Hyni dhe zbritja llogaritet këtu.", "Hyr", "Luaj Gjuetinë e gabimeve"],
    bg: ["Вашата отстъпка от Лов на грешки ({p} %) е включена в тази оферта.", "Открихте грешка на ИИ в Лов на грешки? Влезте и отстъпката се прилага тук.", "Вход", "Играй Лов на грешки"],
    zh: ["您的找瑕疵优惠（{p} %）已计入本报价。", "在找瑕疵中发现了 AI 瑕疵？登录后优惠将在此自动计入。", "登录", "玩找瑕疵"],
    fr: ["Votre remise Chasse aux défauts ({p} %) est appliquée à cette offre.", "Vous avez repéré un défaut de l’IA dans la Chasse aux défauts ? Connectez-vous pour appliquer la remise ici.", "Se connecter", "Jouer à la Chasse aux défauts"] };
  function slopNote() {
    var t = SN[lang] || SN.en, base = (SITE ? "" : "https://bigdogma.tech/"), lq = "?lang=" + lang;
    if (SLOPC) return el("p", { "class": "bdo-slop on" }, [t[0].replace("{p}", SLOPC)]);
    return el("p", { "class": "bdo-slop" }, [t[1] + " ", LOGGED ? el("a", { href: base + "slophunt.html" + lq, target: "_blank", rel: "noopener", text: t[3] })
      : el("a", { href: base + "account.html" + lq, target: "_blank", rel: "noopener", text: t[2] })]);
  }
  function credit() {   // logged-in visitor with an unused slop find -> the find's % line (cookie is HttpOnly; the server answers)
    if (!window.fetch) return;
    fetch(API + "/acct/me", { credentials: "same-origin" }).then(function (r) { return r.ok ? r.json() : {}; })
      .then(function (j) { var c = j.credit_pct || 0, lg = !!j.email; if (c !== SLOPC || lg !== LOGGED) { SLOPC = c; LOGGED = lg; if (dlg) render(); } }).catch(function () {});
  }
  window.addEventListener("focus", function () { if (dlg) credit(); });   // back from logging in on another tab
  window.addEventListener("bd-acct", credit);
  function load(cb) {
    var want = SITE ? "" : ((me && me.getAttribute("data-region")) || "");   // the public site never asks for a region: the server decides
    fetch(API + "/catalog/" + lang + ".json" + (want ? "?r=" + encodeURIComponent(want) : "") + (SITE ? (want ? "&" : "?") + "site=1" : ""), { credentials: "omit" })
      .then(function (r) { if (!r.ok) throw 0; return r.json(); })
      .then(function (j) { C = j; T = j.lang; U = T.ui; region = j.region; R = j.regions[region]; fillSite(); fillCards(); if (!wired) { wired = true; wire(); } document.documentElement.classList.add("bdo-ready"); if (cb) cb(); })
      .catch(function () { /* keep the mailto buttons / "prices on request" */ });
  }
  function start() {
    load(); credit();
    // the public site switches language in place (site.js sets <html lang>): reload the strings, keep the region
    if (window.MutationObserver) new MutationObserver(function () { var l = pageLang(); if (l !== lang) { lang = l; load(function () { if (dlg) render(); }); } })
      .observe(document.documentElement, { attributes: true, attributeFilter: ["lang"] });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
