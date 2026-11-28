/* BIG DOGMA package configurator for the private pitch pages. No libraries.
   Loaded as <script defer id="bd-offer-js" src="…/configurator.js" data-api="/api/offer">. If this file or the API cannot load,
   the page keeps its "I WANT IT!" mailto buttons (wantfix-js). If the offer cannot be submitted, a mailto with the selection opens. */
(function () {
  "use strict";
  var me = document.getElementById("bd-offer-js") || document.currentScript;
  var API = ((me && me.getAttribute("data-api")) || "/api/offer").replace(/\/$/, "");
  var LANGS = ["mk", "sr", "sq", "sl", "en", "zh"];
  var lang = (document.documentElement.getAttribute("lang") || "en").slice(0, 2).toLowerCase();
  if (LANGS.indexOf(lang) < 0) lang = "en";
  var MAIL = "inf.unit@bigdogma.tech";
  var CAT = null, U = null, st = null, dlg = null, lastFocus = null;

  function money(n) { var s = Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, (lang === "en" || lang === "zh") ? "," : "."); return "€" + s; }
  function r10(x) { return Math.round(x / 10) * 10; }
  function el(tag, attrs, kids) {
    var e = document.createElement(tag);
    if (attrs) for (var k in attrs) { if (k === "text") e.textContent = attrs[k]; else if (k === "html") e.innerHTML = attrs[k]; else if (k.slice(0, 2) === "on") e.addEventListener(k.slice(2), attrs[k]); else if (attrs[k] !== null && attrs[k] !== undefined && attrs[k] !== false) e.setAttribute(k, attrs[k] === true ? "" : attrs[k]); }
    (kids || []).forEach(function (c) { if (c) e.appendChild(typeof c === "string" ? document.createTextNode(c) : c); });
    return e;
  }
  function rangeOf(s) { var m = (s || "").match(/([\d.,]+)\s*[–-]\s*([\d.,]+)/); return m ? [parseInt(m[1].replace(/[.,]/g, ""), 10), parseInt(m[2].replace(/[.,]/g, ""), 10)] : null; }
  function company() {
    var nav = document.querySelector("nav .btn.want"), m = nav && (nav.getAttribute("data-mail") || "").match(/subject=([^&]*)/);
    var h = document.querySelector("#splash .for em, h1 em"); return h ? h.textContent.trim() : "";
  }

  // ------------------------------------------------------------ pricing (mirror of catalog.price; the server recomputes)
  function compute() {
    var pk = st.pk, units = pk.units ? st.units : 1, lines = [], pct = 0;
    if (!pk.custom) lines.push({ d: pk.name, a: pk.base * units });
    pk.options.forEach(function (o) {
      var v = st.opts[o.id], mult = o.once ? 1 : units;
      if (!v) return;
      if (o.type === "toggle") lines.push({ d: o.label, a: o.price * mult });
      else if (o.type === "qty") lines.push({ d: o.label + " ×" + v, a: o.price * v * mult });
      else if (o.type === "choice") { var c = o.choices.filter(function (c) { return c.id === v; })[0]; if (c && c.price) lines.push({ d: o.label + ": " + c.label, a: c.price * mult }); }
      else if (o.type === "pct") pct = o.pct;
    });
    var sub = lines.reduce(function (s, l) { return s + l.a; }, 0);
    if (pct) lines.push({ d: (pk.options.filter(function (o) { return o.type === "pct"; })[0] || {}).label, a: r10(sub * pct / 100) });
    var total = lines.reduce(function (s, l) { return s + l.a; }, 0);
    var floor = pk.custom ? pk.min : pk.min * units;
    return { lines: lines, total: total, floor: floor, ok: st.quote ? !!(st.brief || "").trim() : total >= floor };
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
      var f = Array.prototype.filter.call(dlg.querySelectorAll("button,input,textarea,select,a[href]"), function (x) { return !x.disabled && x.offsetParent !== null && x.tabIndex >= 0; });
      if (!f.length) return; var a = f[0], z = f[f.length - 1];
      if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); } else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
    }
  }
  function open(pid, quote) {
    if (!CAT || !CAT.packages[pid]) return false;
    var pk = CAT.packages[pid];
    st = { pk: pk, pid: pid, units: pk.units ? pk.units.min : 1, opts: {}, tags: {}, step: 1, quote: !!quote, brief: "", preset: "min", client: st && st.client || {} };
    lastFocus = document.activeElement;
    dlg = el("div", { "class": "bdo-ov", role: "presentation", onclick: function (e) { if (e.target === dlg) close(); } });
    var box = el("div", { "class": "bdo-box", role: "dialog", "aria-modal": "true", "aria-labelledby": "bdo-title" });
    dlg.appendChild(box); document.body.appendChild(dlg); document.documentElement.classList.add("bdo-lock");
    document.addEventListener("keydown", onKey, true);
    render(); return true;
  }
  function preset(name) {
    var p = st.pk.presets[name] || {}; st.opts = {}; st.preset = name;
    for (var k in p) st.opts[k] = p[k];
    if (st.pk.units) st.units = st.pk.units.min;
  }
  function render(focusSel) {
    var box = dlg.querySelector(".bdo-box"); box.innerHTML = ""; var pk = st.pk;
    var head = el("div", { "class": "bdo-head" }, [
      el("div", {}, [el("div", { "class": "bdo-eb", text: st.step === 1 ? U.step1 : st.step === 2 ? U.step2 : U.num }),
        el("h2", { id: "bdo-title", text: pk.name }), pk.range ? el("div", { "class": "bdo-rng", text: pk.range + (pk.units ? " / " + pk.units.unit : "") }) : null]),
      el("button", { type: "button", "class": "bdo-x", "aria-label": U.close, onclick: close, text: "×" })]);
    box.appendChild(head);
    var body = el("div", { "class": "bdo-body" }); box.appendChild(body);
    var foot = el("div", { "class": "bdo-foot" }); box.appendChild(foot);
    if (st.step === 1) step1(body, foot); else if (st.step === 2) step2(body, foot); else step3(body, foot);
    var f = focusSel && box.querySelector(focusSel); (f || box.querySelector(".bdo-x")).focus();
  }
  function totalBar(foot, btn) {
    var c = compute();
    var t = el("div", { "class": "bdo-tot", "aria-live": "polite" }, [el("span", { text: U.total }),
      el("b", { text: st.quote ? "—" : money(c.total) }),
      st.quote ? el("small", { text: U.nopriceq }) : (!st.pk.custom && st.pk.max && c.total > st.pk.max * (st.pk.units ? st.units : 1)) ? el("small", { text: U.above }) :
        (st.pk.custom && !c.ok) ? el("small", { "class": "bdo-warn", text: U.minorder + ": " + money(c.floor) }) : el("small", { text: U.vatnote })]);
    foot.appendChild(t); if (btn) foot.appendChild(btn); return c;
  }
  function rerender(id) { render(id ? '[data-f="' + id + '"]' : null); }

  function stepper(id, val, min, max, label, onset) {
    var inp = el("input", { type: "number", inputmode: "numeric", min: min, max: max, value: val, "data-f": id + "-n", "aria-label": label,
      onchange: function () { var v = parseInt(inp.value, 10); if (isNaN(v)) v = min; onset(Math.max(min, Math.min(max, v))); rerender(id + "-n"); } });
    return el("div", { "class": "bdo-step" }, [
      el("button", { type: "button", "aria-label": label + " −", "data-f": id + "-m", disabled: val <= min, onclick: function () { onset(val - 1); rerender(id + "-m"); }, text: "−" }),
      inp,
      el("button", { type: "button", "aria-label": label + " +", "data-f": id + "-p", disabled: val >= max, onclick: function () { onset(val + 1); rerender(id + "-p"); }, text: "+" })]);
  }
  function step1(body, foot) {
    var pk = st.pk;
    if (!pk.custom) {
      var pr = el("div", { "class": "bdo-pre", role: "group", "aria-label": U.opts });
      [["min", U.min], ["rec", U.rec], ["full", U.full]].forEach(function (p) {
        pr.appendChild(el("button", { type: "button", "class": st.preset === p[0] ? "on" : "", "aria-pressed": st.preset === p[0] ? "true" : "false", "data-f": "pre-" + p[0],
          onclick: function () { preset(p[0]); rerender("pre-" + p[0]); }, text: p[1] }));
      });
      body.appendChild(pr);
      body.appendChild(el("div", { "class": "bdo-inc" }, [el("b", { text: U.inc + " · " + money(pk.base) + (pk.units ? " / " + pk.units.unit : "") }),
        el("ul", {}, pk.include.map(function (i) { return el("li", { text: i }); })), el("small", { text: "🔒 " + U.locked })]));
    } else {
      body.appendChild(el("p", { "class": "bdo-lead", text: U.custom_d }));
      var qid = "bdo-quote";
      body.appendChild(el("label", { "class": "bdo-row bdo-qt", "for": qid }, [
        el("input", { type: "checkbox", id: qid, "data-f": "quote", checked: st.quote, onchange: function (e) { st.quote = e.target.checked; rerender("quote"); } }),
        el("span", {}, [el("b", { text: U.quote }), el("small", { text: U.quote_d })])]));
      var ta = el("textarea", { id: "bdo-brief", rows: 3, maxlength: 3000, "data-f": "brief", required: st.quote, oninput: function () { st.brief = ta.value; upd(); } });
      ta.value = st.brief;
      body.appendChild(el("label", { "class": "bdo-fld", "for": "bdo-brief" }, [el("span", { text: U.brief + (st.quote ? " *" : "") }), ta]));
    }
    if (pk.units) {
      body.appendChild(el("div", { "class": "bdo-row" }, [el("span", { "class": "bdo-l", text: pk.units.label }),
        stepper("units", st.units, pk.units.min, pk.units.max, pk.units.label, function (v) { st.units = v; st.preset = ""; })]));
    }
    var list = el("div", { "class": "bdo-opts" + (st.quote ? " bdo-dim" : "") }); body.appendChild(el("h3", { text: U.opts })); body.appendChild(list);
    pk.options.forEach(function (o) {
      var v = st.opts[o.id], id = "bdo-o-" + o.id, pr = o.type === "pct" ? "+" + o.pct + " %" : o.type === "choice" ? "" : "+" + money(o.price);
      var row;
      if (o.type === "toggle" || o.type === "pct") {
        row = el("label", { "class": "bdo-row", "for": id }, [el("input", { type: "checkbox", id: id, "data-f": o.id, checked: !!v, onchange: function (e) { if (e.target.checked) st.opts[o.id] = 1; else delete st.opts[o.id]; st.preset = ""; rerender(o.id); } }),
          el("span", { "class": "bdo-l", text: o.label }), el("span", { "class": "bdo-p", text: pr })]);
      } else if (o.type === "qty") {
        row = el("div", { "class": "bdo-row" }, [el("span", { "class": "bdo-l", text: o.label }), el("span", { "class": "bdo-p", text: pr }),
          stepper(o.id, v || 0, o.min || 0, o.max, o.label, function (n) { if (n) st.opts[o.id] = n; else delete st.opts[o.id]; st.preset = ""; })]);
        if (o.tags && v) {
          var chips = el("div", { "class": "bdo-chips", role: "group", "aria-label": U.occ });
          o.tags.forEach(function (t) {
            var on = (st.tags[o.id] || []).indexOf(t.id) >= 0;
            chips.appendChild(el("button", { type: "button", "class": on ? "on" : "", "aria-pressed": on ? "true" : "false", "data-f": "t-" + o.id + "-" + t.id, text: t.label,
              onclick: function () { var a = st.tags[o.id] = st.tags[o.id] || [], i = a.indexOf(t.id); if (i >= 0) a.splice(i, 1); else a.push(t.id); rerender("t-" + o.id + "-" + t.id); } }));
          });
          row = el("div", {}, [row, chips]);
        }
      } else if (o.type === "choice") {
        var g = el("div", { "class": "bdo-chips", role: "radiogroup", "aria-label": o.label }), cur = v || o.choices[0].id;
        o.choices.forEach(function (c) {
          g.appendChild(el("button", { type: "button", role: "radio", "aria-checked": cur === c.id ? "true" : "false", "class": cur === c.id ? "on" : "", "data-f": "c-" + o.id + "-" + c.id,
            text: c.label + (c.price ? " +" + money(c.price) : ""), onclick: function () { if (c.price) st.opts[o.id] = c.id; else if (c.id === o.choices[0].id) delete st.opts[o.id]; else st.opts[o.id] = c.id; st.preset = ""; rerender("c-" + o.id + "-" + c.id); } }));
        });
        row = el("div", { "class": "bdo-row bdo-col" }, [el("span", { "class": "bdo-l", text: o.label }), g]);
      }
      list.appendChild(row);
    });
    var next = el("button", { type: "button", "class": "bdo-go", "data-f": "next", text: U.next, onclick: function () { if (!compute().ok) return; st.step = 2; render("#bdo-company"); } });
    var c = totalBar(foot, next); next.disabled = !c.ok;
    function upd() { var c2 = compute(); next.disabled = !c2.ok; }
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
    form.appendChild(el("label", { "class": "bdo-row", "for": "bdo-ok" }, [el("input", { type: "checkbox", id: "bdo-ok", required: true }), el("span", { "class": "bdo-l", text: U.consent })]));
    body.appendChild(form);
    var c = compute();
    body.appendChild(el("div", { "class": "bdo-sum" }, [el("b", { text: st.pk.name }), el("ul", {}, c.lines.map(function (l) { return el("li", {}, [el("span", { text: l.d }), el("span", { text: st.quote ? "" : money(l.a) })]); }))]));
    var back = el("button", { type: "button", "class": "bdo-back", text: U.back, onclick: function () { st.step = 1; render("[data-f=next]"); } });
    var go = el("button", { type: "button", "class": "bdo-go", "data-f": "submit", text: U.submit, onclick: function () { submit(form); } });
    foot.appendChild(back); totalBar(foot, go);
  }
  function selection() {
    var o = {}; for (var k in st.opts) o[k] = st.opts[k];
    var tags = {}; for (var t in st.tags) if (st.opts[t] && st.tags[t].length) tags[t] = st.tags[t];
    return { pkg: st.pid, units: st.units, opts: o, tags: tags, brief: st.brief, quote_only: st.quote };
  }
  function submit(form) {
    var bad = null;
    FIELDS.forEach(function (f) {
      var i = form.querySelector("#bdo-" + f[0]), e = form.querySelector("#bdo-" + f[0] + "-e"), v = (i.value || "").trim();
      var err = f[2] && !v ? U.req : (f[0] === "email" && v && !/^[^@\s<>]+@[^@\s<>]+\.[A-Za-z]{2,}$/.test(v)) ? U.req : "";
      e.textContent = err; i.setAttribute("aria-invalid", err ? "true" : "false"); if (err && !bad) bad = i;
    });
    var ok = form.querySelector("#bdo-ok"); if (!ok.checked && !bad) { bad = ok; }
    ok.setAttribute("aria-invalid", ok.checked ? "false" : "true");
    if (bad) { bad.focus(); return; }
    var btn = dlg.querySelector("[data-f=submit]"); btn.disabled = true; btn.textContent = U.sending;
    var payload = { lang: lang, page: location.href.split("#")[0], sel: selection(), client: st.client, hp: form.querySelector("[name=website]").value };
    fetch(API, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok || !j.number) throw new Error(j.error || r.status); return j; }); })
      .then(function (j) { st.res = j; st.step = 3; render(".bdo-dl"); download(j); })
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
    var body = [st.pk.name + (st.pk.units ? " × " + st.units + " " + st.pk.units.unit : "")].concat(c.lines.map(function (l) { return "- " + l.d + (st.quote ? "" : "  " + money(l.a)); }))
      .concat(["", U.total + ": " + (st.quote ? "—" : money(c.total)), st.brief ? "\n" + st.brief : "", "", [cl.company, cl.name, cl.email, cl.country, cl.address, cl.vat, cl.phone].filter(Boolean).join("\n"), cl.notes || "", "", location.href.split("#")[0]]).join("\n");
    location.href = "mailto:" + MAIL + "?subject=" + encodeURIComponent((co ? co + " - " : "") + st.pk.name) + "&body=" + encodeURIComponent(body.slice(0, 1800));
  }

  // ------------------------------------------------------------ wire the offer section
  function detect(card) {
    if (card.getAttribute("data-pkg")) return card.getAttribute("data-pkg");
    var r = rangeOf((card.querySelector(".amt") || {}).textContent); if (!r) return null;
    for (var k in CAT.packages) { var p = CAT.packages[k]; if (p.range) { var q = rangeOf(p.range); if (q && q[0] === r[0] && q[1] === r[1]) return k; } }
    return null;
  }
  function wire() {
    var cards = document.querySelectorAll("#offer .card");
    Array.prototype.forEach.call(cards, function (card) {
      if (card.id === "bdcust" || card.closest("#bdcust")) return;
      var pid = detect(card); if (!pid) return;
      card.setAttribute("data-pkg", pid);
      var b = card.querySelector(".btn.want") || card.querySelector(".btn");
      if (!b) { var h = card.querySelector("h3"); if (!h) return; b = el("a", { "class": "btn a want", href: "mailto:" + MAIL + "?subject=" + encodeURIComponent(h.textContent.trim()), text: "I WANT IT!" }); card.appendChild(b); }
      b.setAttribute("aria-haspopup", "dialog");
      b.addEventListener("click", function (e) { if (open(pid)) e.preventDefault(); });
    });
    Array.prototype.forEach.call(document.querySelectorAll("#bdcust [data-bd]"), function (b) {
      b.setAttribute("aria-haspopup", "dialog");
      b.addEventListener("click", function (e) { if (open("custom", b.getAttribute("data-bd") === "quote")) e.preventDefault(); });
    });
    window.BDOffer = { open: open, close: close };
  }
  function start() {
    fetch(API + "/catalog/" + lang + ".json").then(function (r) { if (!r.ok) throw 0; return r.json(); })
      .then(function (j) { CAT = j; U = j.ui; wire(); document.documentElement.classList.add("bdo-ready"); })
      .catch(function () { /* keep the mailto buttons */ });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
