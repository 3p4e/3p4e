/* BIG DOGMA v3 shell, shared by v3.html and every page in v3/ (see docs/DESIGN_v3_command_deck.md).
   Builds the command bar and the footer (one template for all pages), and owns: language (same keys and the same localStorage
   entry as the live site, so a visitor keeps one language everywhere), the two lamps (colour schemes), the login state shown in
   the bar, the authentication terminal (a dialog on top of the same /api/offer/acct/* endpoints the live account page uses) and
   the small Slop Hunt launcher. No API changes: everything here calls what account.html and huntfab.js already call.
   Sub-pages set <base href="/">, the home page does not, so all paths below are written from the site root. */
(function () {
  'use strict';
  var D = document, H = D.documentElement, W = window, API = '/api/offer';
  var LANGS = ['mk', 'en', 'sq', 'sr', 'hr', 'sl', 'bg', 'zh'];
  var meta = function (n, d) { var m = D.querySelector('meta[name="' + n + '"]'); return (m && m.content) || d; };
  var HOME = meta('bd3-home', 'v3.html'), P = 'v3/', PAGE = D.body.getAttribute('data-page') || '', onHome = PAGE === 'home';
  var hp = onHome ? '' : HOME;                    // on the home page the menu scrolls, elsewhere it leads back to it
  var LOCKUP = '<svg class="bdlk" aria-hidden="true" focusable="false" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 792" role="img" aria-label="BIG DOGMA AI STUDIO | MK"><path fill="#F2F0EA" transform="translate(-33.90,395.48) scale(0.56497)" d="M60 -700H460Q558 -700 604.0 -655.5Q650 -611 650 -520Q650 -460 624.0 -422.5Q598 -385 560 -370Q641 -348 670 -262Q680 -231 680 -190Q680 -92 634.0 -46.0Q588 0 490 0H60ZM500 -220Q500 -280 440 -280H240V-140H440Q500 -140 500 -200ZM470 -500Q470 -560 410 -560H240V-420H410Q470 -420 470 -480ZM1120.0 0H760.0V-140H850.0V-560H760.0V-700H1120.0V-560H1030.0V-140H1120.0ZM1830.0 -15Q1596.0 10 1400.0 10Q1302.0 10 1256.0 -36.0Q1210.0 -82 1210.0 -180V-500Q1210.0 -605 1257.5 -652.5Q1305.0 -700 1410.0 -700H1770.0V-560H1450.0Q1390.0 -560 1390.0 -500V-180Q1390.0 -157 1403.5 -143.5Q1417.0 -130 1440.0 -130Q1555.0 -130 1650.0 -135V-280H1520.0V-400H1830.0Z"/><path fill="#F2F0EA" transform="translate(-15.04,650.57) scale(0.25063)" d="M450 -700Q563 -700 621.5 -641.5Q680 -583 680 -470V-230Q680 -117 621.5 -58.5Q563 0 450 0H60V-700ZM500 -470Q500 -560 410 -560H240V-140H410Q500 -140 500 -230ZM1300.0 -510Q1300.0 -570 1240.0 -570H1070.0Q1010.0 -570 1010.0 -510V-190Q1010.0 -130 1070.0 -130H1240.0Q1300.0 -130 1300.0 -190ZM1480.0 -190Q1480.0 -85 1432.5 -37.5Q1385.0 10 1280.0 10H1030.0Q925.0 10 877.5 -37.5Q830.0 -85 830.0 -190V-510Q830.0 -615 877.5 -662.5Q925.0 -710 1030.0 -710H1280.0Q1385.0 -710 1432.5 -662.5Q1480.0 -615 1480.0 -510ZM2250.0 -15Q2016.0 10 1820.0 10Q1722.0 10 1676.0 -36.0Q1630.0 -82 1630.0 -180V-500Q1630.0 -605 1677.5 -652.5Q1725.0 -700 1830.0 -700H2190.0V-560H1870.0Q1810.0 -560 1810.0 -500V-180Q1810.0 -157 1823.5 -143.5Q1837.0 -130 1860.0 -130Q1975.0 -130 2070.0 -135V-280H1940.0V-400H2250.0ZM3020.0 -390 2880.0 -140H2740.0L2600.0 -390V0H2420.0V-700H2610.0L2810.0 -330L3010.0 -700H3200.0V0H3020.0ZM3515.0 0H3320.0L3585.0 -700H3785.0L4050.0 0H3855.0L3810.0 -125H3560.0ZM3605.0 -255H3765.0L3685.0 -490Z"/><path fill="#F2C14E" transform="translate(0.89,776.44) scale(0.08924)" d="M185 0H-10L255 -700H455L720 0H525L480 -125H230ZM275 -255H435L355 -490ZM1360.0 0H1000.0V-140H1090.0V-560H1000.0V-700H1360.0V-560H1270.0V-140H1360.0ZM2249.0 -145Q2523.0 -130 2620.0 -130Q2643.0 -130 2656.5 -143.5Q2670.0 -157 2670.0 -180V-270H2440.0Q2335.0 -270 2287.5 -317.5Q2240.0 -365 2240.0 -470V-500Q2240.0 -605 2287.5 -652.5Q2335.0 -700 2440.0 -700H2791.0V-560H2480.0Q2420.0 -560 2420.0 -500V-480Q2420.0 -420 2480.0 -420H2660.0Q2758.0 -420 2804.0 -374.0Q2850.0 -328 2850.0 -230V-180Q2850.0 -82 2804.0 -36.0Q2758.0 10 2660.0 10Q2609.0 10 2552.0 8L2460.0 4Q2358.0 -1 2249.0 -10ZM3540.0 0H3360.0V-560H3150.0V-700H3750.0V-560H3540.0ZM4530.0 -700H4710.0V-190Q4710.0 -85 4662.5 -37.5Q4615.0 10 4510.0 10H4280.0Q4175.0 10 4127.5 -37.5Q4080.0 -85 4080.0 -190V-700H4260.0V-190Q4260.0 -130 4320.0 -130H4470.0Q4530.0 -130 4530.0 -190ZM5480.0 -700Q5593.0 -700 5651.5 -641.5Q5710.0 -583 5710.0 -470V-230Q5710.0 -117 5651.5 -58.5Q5593.0 0 5480.0 0H5090.0V-700ZM5530.0 -470Q5530.0 -560 5440.0 -560H5270.0V-140H5440.0Q5530.0 -140 5530.0 -230ZM6400.0 0H6040.0V-140H6130.0V-560H6040.0V-700H6400.0V-560H6310.0V-140H6400.0ZM7200.0 -510Q7200.0 -570 7140.0 -570H6970.0Q6910.0 -570 6910.0 -510V-190Q6910.0 -130 6970.0 -130H7140.0Q7200.0 -130 7200.0 -190ZM7380.0 -190Q7380.0 -85 7332.5 -37.5Q7285.0 10 7180.0 10H6930.0Q6825.0 10 6777.5 -37.5Q6730.0 -85 6730.0 -190V-510Q6730.0 -615 6777.5 -662.5Q6825.0 -710 6930.0 -710H7180.0Q7285.0 -710 7332.5 -662.5Q7380.0 -615 7380.0 -510ZM8480.0 170H8300.0V-700H8480.0ZM10020.0 -390 9880.0 -140H9740.0L9600.0 -390V0H9420.0V-700H9610.0L9810.0 -330L10010.0 -700H10200.0V0H10020.0ZM10760.0 0H10580.0V-700H10760.0V-425H10850.0L11006.0 -700H11196.0L11000.0 -355L11195.0 0H11005.0L10850.0 -285H10760.0Z"/></svg>';   // brand/lockup_stack.svg (BIG / DOGMA / AI STUDIO | MK), the same vector the live header uses

  function each(l, f) { Array.prototype.forEach.call(l, f); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) {} return null; }

  // ---------- language
  var lang = (function () { var l = null; try { l = new URLSearchParams(location.search).get('lang'); } catch (e) {} l = l || store('bd_lang'); return LANGS.indexOf(l) >= 0 ? l : 'mk'; })();
  var hooks = [];
  function t(k, l) {
    l = l || lang;
    var a = (W.BD3_I18N || {})[l] || {}, b = (W.BD_I18N || {})[l] || {}, v = a[k] != null ? a[k] : b[k];
    if (v == null && l !== 'en') return t(k, 'en');
    return v == null ? '' : v;
  }
  function apply(root) {
    root = root || D;
    each(root.querySelectorAll('[data-i]'), function (e) { var v = t(e.getAttribute('data-i')); if (v) e.textContent = v; });
    each(root.querySelectorAll('[data-ia]'), function (e) {
      e.getAttribute('data-ia').split(';').forEach(function (p) { var i = p.indexOf(':'); if (i < 0) return; var v = t(p.slice(i + 1)); if (v) e.setAttribute(p.slice(0, i), v); });
    });
  }
  function setLang(l, silent) {
    if (LANGS.indexOf(l) < 0) return;
    lang = l; H.lang = l; store('bd_lang', l);
    try { var u = new URL(location.href); if (u.searchParams.has('lang')) { u.searchParams.set('lang', l); history.replaceState(null, '', u); } } catch (e) {}
    each(D.querySelectorAll('.langsel'), function (s) { s.value = l; });
    apply(); paintPilot(); paintFab();
    if (!silent) hooks.forEach(function (f) { try { f(l); } catch (e) {} });
  }

  // ---------- lamps
  function setLamp(v) {
    v = v === 'xenon' ? 'xenon' : 'tungsten';
    H.setAttribute('data-lamp', v); store('bd_lamp', v);
    each(D.querySelectorAll('.lamp button'), function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-l') === v)); });
    var m = D.querySelector('meta[name="theme-color"]'); if (m) m.content = v === 'xenon' ? '#060913' : '#0F1113';
  }

  // ---------- command bar + footer
  var NAV = [['showreel', 'nav.reel', 'Шоурил'], ['films', 'nav.work', 'Филмови'], ['industries', 'nav.gal', 'Видео галерија'], ['process', 'nav.how', 'Процес'],
    ['pricing', 'nav.price', 'Цени'], ['faq', 'nav.faq', 'Прашања'], ['contact', 'nav.contact', 'Контакт']];
  function navLinks() { return NAV.map(function (n) { return '<a href="' + hp + '#' + n[0] + '" data-i="' + n[1] + '">' + n[2] + '</a>'; }).join(''); }
  var bar = D.getElementById('bar');
  if (bar) {
    bar.innerHTML = '<div class="wrap">' +
      '<a class="brand" href="' + (onHome ? '#top' : HOME) + '" aria-label="BIG DOGMA, на почеток" data-ia="aria-label:nav.home"><span class="lfx" aria-hidden="true"><span class="lfx-in"></span><img src="media/bd_mark.svg" alt="" width="52" height="32"></span>' + LOCKUP + '</a>' +
      '<nav class="links" id="menu" aria-label="Мени" data-ia="aria-label:nav.menu">' + navLinks() +
      '<a href="' + P + 'slophunt.html" data-i="nav.hunt">Лов на грешки</a>' +
      '<a class="btn a mcta" href="' + hp + '#pricing" data-i="nav.cta">Побарајте понуда</a></nav>' +
      '<div class="tools">' +
      '<div class="lamp" role="group" aria-label="Шема на бои" data-ia="aria-label:v3.lamp"><button type="button" data-l="tungsten" aria-pressed="true">TUNGSTEN</button><button type="button" data-l="xenon" aria-pressed="false">XENON</button></div>' +
      '<select class="langsel" aria-label="Јазик" data-ia="aria-label:nav.lang">' + LANGS.map(function (l) { return '<option value="' + l + '">' + l.toUpperCase() + '</option>'; }).join('') + '</select>' +
      '<a class="pilot" href="' + P + 'account.html"><i aria-hidden="true"></i><span class="lb" data-i="v3.a.log">Најава</span><span class="cr" hidden></span></a>' +
      '<a class="btn a sm cta" href="' + hp + '#pricing" data-i="nav.cta">Побарајте понуда</a>' +
      '<button class="burger" type="button" aria-expanded="false" aria-controls="menu" aria-label="Мени" data-ia="aria-label:nav.menu"><i></i><i></i><i></i></button>' +
      '</div></div>';
    var burger = bar.querySelector('.burger');
    var menu = function (o) { bar.classList.toggle('open', o); D.body.classList.toggle('menu-open', o); burger.setAttribute('aria-expanded', String(o)); };
    burger.addEventListener('click', function () { menu(!bar.classList.contains('open')); });
    bar.querySelector('.links').addEventListener('click', function (e) { if (e.target.closest('a')) menu(false); });
    D.addEventListener('keydown', function (e) { if (e.key === 'Escape' && bar.classList.contains('open')) { menu(false); burger.focus(); } });
    W.addEventListener('resize', function () { if (innerWidth > 1180 && bar.classList.contains('open')) menu(false); });
    each(bar.querySelectorAll('.lamp button'), function (b) { b.addEventListener('click', function () { setLamp(b.getAttribute('data-l')); }); });
    bar.querySelector('.langsel').addEventListener('change', function (e) { setLang(e.target.value); });
    bar.querySelector('.pilot').addEventListener('click', function (e) { if (ME || PAGE === 'account') return; e.preventDefault(); openAuth(); });
  }
  function buildFoot() {
    var foot = D.getElementById('foot');
  if (foot) {
    foot.innerHTML = '<div class="wrap"><div class="fg"><div>' + LOCKUP +
      '<p class="ai" data-i="ft.ai">Видео изработено со вештачка интелигенција · AI-generated video. Сите филмови и кадри на оваа страница се демо концепти на студиото, генерирани со AI; не прикажуваат вистински објекти, производи или луѓе.</p></div>' +
      '<nav aria-label="Мени" data-ia="aria-label:nav.menu">' + navLinks() + '</nav></div>' +
      '<div class="fb"><span data-i="ft.rights">© 2026 BIG DOGMA · AI STUDIO | MK</span><a href="' + P + 'privacy.html" data-i="ft.priv">Приватност</a>' +
      '<a href="' + P + 'account.html" data-i="ft.acct">Мој профил</a><a href="' + P + 'slophunt.html" data-i="nav.hunt">Лов на грешки</a>' +
      '<a href="' + (onHome ? '#top' : HOME) + '" data-i="' + (onHome ? 'ft.top' : 'v3.back') + '">' + (onHome ? 'Нагоре' : 'Назад кон страницата') + '</a></div></div>';
  }
  }
  setLamp(H.getAttribute('data-lamp'));
  each(D.querySelectorAll('.langsel'), function (s) { s.value = lang; });
  H.lang = lang;

  // ---------- account state
  var ME = null, meP = null;
  function api(path, body) {
    return fetch(API + path, { method: body ? 'POST' : 'GET', credentials: 'same-origin', headers: body ? { 'Content-Type': 'application/json' } : {}, body: body ? JSON.stringify(body) : undefined })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return { ok: r.ok, status: r.status, j: j || {} }; }); });
  }
  function me(force) {
    if (!meP || force) meP = api('/acct/me').then(function (r) { ME = r.ok && r.j.email ? r.j : null; }, function () { ME = null; })
      .then(function () { paintPilot(); try { W.dispatchEvent(new CustomEvent('bd-acct', { detail: ME })); } catch (e) {} return ME; });
    return meP;
  }
  function paintPilot() {
    each(D.querySelectorAll('.pilot'), function (p) {
      var lb = p.querySelector('.lb'), cr = p.querySelector('.cr');
      p.classList.toggle('in', !!ME);
      if (ME) { lb.removeAttribute('data-i'); lb.textContent = ME.email.split('@')[0].slice(0, 16); p.setAttribute('aria-label', t('v3.a.title') + ': ' + ME.email); }
      else { lb.setAttribute('data-i', 'v3.a.log'); lb.textContent = t('v3.a.log') || lb.textContent; p.removeAttribute('aria-label'); }
      var pct = ME && ME.credit_pct ? ME.credit_pct : 0;
      cr.hidden = !pct; cr.textContent = pct ? '−' + pct + ' %' : '';
    });
  }

  // ---------- authentication terminal
  var term = null, mode = 'login', pend = null;
  function buildTerm() {
    term = D.createElement('dialog'); term.className = 'dlg term'; term.id = 'term'; term.setAttribute('aria-labelledby', 'tmH');
    term.innerHTML = '<div class="pl hot"><form class="in" novalidate>' +
      '<button type="button" class="x" data-ia="aria-label:lb.close" aria-label="Close">×</button>' +
      '<span class="code" aria-hidden="true">AUTH // BD-01</span>' +
      '<h2 id="tmH"></h2><p class="plain"></p>' +
      '<div class="tabs2" role="group"><button type="button" data-m="login" data-i="v3.a.log"></button><button type="button" data-m="register" data-i="v3.a.reg"></button></div>' +
      '<label class="fld"><span data-i="v3.a.email"></span><input type="email" name="email" autocomplete="email" required></label>' +
      '<label class="fld"><span class="pwl"></span><input type="password" name="password" autocomplete="current-password" required></label>' +
      '<label class="ck" hidden><input type="checkbox" name="consent"><span><span data-i="v3.a.consent"></span> <a href="' + P + 'privacy.html" target="_blank" rel="noopener" data-i="v3.a.priv"></a></span></label>' +
      '<p class="err" role="alert"></p>' +
      '<button class="btn a" type="submit" data-i="v3.a.go"></button>' +
      '<div class="stat2" aria-hidden="true"><span class="code">LINK /API/OFFER</span><span class="code st">STANDBY</span></div>' +
      '</form></div>';
    D.body.appendChild(term);
    var f = term.querySelector('form'), err = term.querySelector('.err'), st = term.querySelector('.st');
    function paint() {
      apply(term);
      term.querySelector('h2').textContent = t(mode === 'login' ? 'v3.a.log' : 'v3.a.reg');
      term.querySelector('.pwl').textContent = t(mode === 'login' ? 'v3.a.pw0' : 'v3.a.pw');
      term.querySelector('.plain').textContent = term.getAttribute('data-note') || t('v3.a.intro');
      each(term.querySelectorAll('.tabs2 button'), function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-m') === mode)); });
      f.password.autocomplete = mode === 'login' ? 'current-password' : 'new-password';
      term.querySelector('.ck').hidden = mode === 'login';
    }
    term._paint = paint;
    each(term.querySelectorAll('.tabs2 button'), function (b) { b.addEventListener('click', function () { mode = b.getAttribute('data-m'); err.textContent = ''; paint(); }); });
    term.querySelector('.x').addEventListener('click', function () { term.close(); });
    term.addEventListener('click', function (e) { if (e.target === term) term.close(); });
    term.addEventListener('close', function () { var p = pend; pend = null; if (p) p(ME); });
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var fail = function (code, el) { err.textContent = t('v3.a.e_' + code) || t('v3.a.e_x'); st.textContent = 'DENIED'; st.className = 'code st bad'; if (el) el.focus(); };
      if (!f.email.value.trim() || !f.email.checkValidity()) return fail('email', f.email);
      if (mode === 'register' && f.password.value.length < 10) return fail('password', f.password);
      if (!f.password.value) return fail('login', f.password);
      if (mode === 'register' && !f.consent.checked) return fail('consent', f.consent);
      var btn = f.querySelector('[type=submit]'); btn.disabled = true; err.textContent = ''; st.textContent = 'VERIFYING'; st.className = 'code st';
      var body = { email: f.email.value.trim(), password: f.password.value }; if (mode === 'register') body.consent = true;
      api('/acct/' + mode, body).then(function (r) {
        btn.disabled = false;
        if (!r.ok && r.j.error === 'exists') { mode = 'login'; paint(); }
        if (!r.ok) return fail(r.j.error || (r.status === 429 ? 'rate' : 'x'), r.j.error === 'email' ? f.email : f.password);
        st.textContent = 'GRANTED'; st.className = 'code st ok'; f.password.value = '';
        return me(true).then(function () { term.close(); });
      }, function () { btn.disabled = false; fail('x'); });
    });
  }
  function openAuth(o) {
    o = o || {};
    if (!term) buildTerm();
    if (o.mode) mode = o.mode;
    if (o.note) term.setAttribute('data-note', o.note); else term.removeAttribute('data-note');
    term.querySelector('.err').textContent = ''; var st = term.querySelector('.st'); st.textContent = 'STANDBY'; st.className = 'code st';
    term._paint();
    return new Promise(function (res) { pend = res; if (!term.open) term.showModal(); term.querySelector('[name=email]').focus(); });
  }
  hooks.push(function () { if (term) term._paint(); });

  // ---------- Slop Hunt launcher (the v3 twin of huntfab.js; same destination, the game page logs the visitor in first if needed)
  var fab = null;
  function paintFab() { if (fab) { fab.href = P + 'slophunt.html?play=1&lang=' + lang; fab.setAttribute('aria-label', 'Slop Hunt: ' + t('v3.fab')); } }
  if (PAGE !== 'hunt' && PAGE !== 'admin') {
    fab = D.createElement('a'); fab.id = 'fab';
    fab.innerHTML = '<span class="rd" aria-hidden="true"></span><span class="tx" aria-hidden="true">Slop Hunt<small data-i="v3.fab">Најди ја АИ грешката · до 3 % попуст</small></span>';
    D.body.appendChild(fab); paintFab();
  }

  // ---------- late, non-critical: the animated header mark and the chat (both are the live site's own scripts, untouched)
  function load(src) { return new Promise(function (res) { var s = D.createElement('script'); s.src = src; s.async = false; s.onload = s.onerror = function () { res(); }; D.body.appendChild(s); }); }
  function late() {
    var V = meta('bd3-v', '1');
    // header logo v5 "Gilded Sheen": needs only the bold small-size mark; the old effect engine, 52 clips and skins (2.4 MB) are no longer loaded
    load('logo_fx/mark_bold_data.js?v=' + V).then(function () { return load('logo_fx/hdr.js?v=' + V); })
      .then(function () { var l = D.querySelector('.brand .lfx'); if (l && l.querySelector('canvas')) l.classList.add('live'); if (D.body.hasAttribute('data-chat')) return load('chat.js?v=' + V); });
  }

  // Cloudflare rewrites e-mail addresses in HTML it serves; pages that read content from another page decode them with this
  function cfmail(hex) { var r = parseInt(hex.substr(0, 2), 16), s = ''; for (var i = 2; i < hex.length; i += 2) s += String.fromCharCode(parseInt(hex.substr(i, 2), 16) ^ r); return s; }

  var readyF = [], isReady = false;
  function ready(f) { if (isReady) f(); else readyF.push(f); }
  function boot() {
    if (isReady) return; isReady = true;
    buildFoot(); apply(); paintPilot(); paintFab(); H.classList.remove('lw');
    readyF.forEach(function (f) { try { f(); } catch (e) { if (W.console) console.error(e); } });
    me();
    if ('requestIdleCallback' in W) requestIdleCallback(late, { timeout: 2500 }); else setTimeout(late, 1200);
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', boot); else boot();
  setTimeout(function () { H.classList.remove('lw'); }, 2500);

  W.BD3 = { t: t, apply: apply, lang: function () { return lang; }, setLang: setLang, onLang: function (f) { hooks.push(f); }, ready: ready, api: api, me: me, user: function () { return ME; },
    auth: openAuth, esc: esc, each: each, cfmail: cfmail, HOME: HOME, P: P, LANGS: LANGS };
})();
