/* BIG DOGMA v3 home page (v3.html). Design notes: docs/DESIGN_v3_command_deck.md.

   THE CONTENT BRIDGE. The film catalogue (353+ films, 39 industries, sector panels, image-to-video pairs, timelapse projects, the rank
   cards, the FAQ, the quote form) is generated into the live index.html by gen_site.py and changes every day, from another work stream.
   v3 must not fork that data and must not regenerate or edit index.html. So this page reads the live page once (same origin, cached,
   off the critical path: hero, bar and boot paint without it), takes the DATA out of it and draws its own markup. A film added to the
   live site shows up here on the next visit, with no v3 change. <meta name="bd3-content"> names the page to read.
   GO-LIVE GATE: when v3 replaces index.html, the old page has to stay reachable as the content source (for example /classic.html), or
   gen_site.py has to emit JSON instead. Until then v3 is a preview and is not indexed.

   Reused as they are (not edited): i18n.js, vplay.js (HLS), showreel.js, logo_fx/hero_bg.js, the offer configurator, chat.js. */
(function () {
  'use strict';
  var D = document, W = window, H = D.documentElement, B = W.BD3; if (!B) return;
  var $ = function (s, r) { return (r || D).querySelector(s); }, $$ = function (s, r) { return Array.prototype.slice.call((r || D).querySelectorAll(s)); };
  var esc = B.esc, t = B.t;
  var RM = W.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches, SAVE = !!(navigator.connection && navigator.connection.saveData);
  var HOVER = W.matchMedia && matchMedia('(hover: hover) and (pointer: fine)').matches;
  var metaC = D.querySelector('meta[name="bd3-content"]'), SRC = (metaC && metaC.content) || 'index.html';
  var V = (D.querySelector('meta[name="bd3-v"]') || {}).content || '1';
  function load(src) { return new Promise(function (res) { var s = D.createElement('script'); s.src = src; s.onload = s.onerror = function () { res(); }; D.body.appendChild(s); }); }
  function txt(n, sel) { var e = sel ? $(sel, n) : n; return e ? e.textContent.trim() : ''; }
  function key(n, sel) { var e = sel ? $(sel, n) : n; return e ? (e.getAttribute('data-i') || '') : ''; }
  function count(id, n) { var e = D.getElementById(id); if (e) e.textContent = n < 10 ? '0' + n : String(n); }

  // ---------- hero: the title card. hero.h1 is "AI video for <em>your business</em>": the <em> part becomes the gold line
  function hero() {
    var s = t('hero.h1'), h = $('#h1'); if (!s || !h) return;
    var m = s.match(/^(.*?)<em>(.*?)<\/em>(.*)$/), ln = function (x, k) { x = x.replace(/<[^>]+>/g, '').trim(); return x ? '<span class="ln' + (k ? ' k' : '') + '">' + esc(x) + '</span>' : ''; };
    // "before <em>gold</em>" = two lines; with text after the <em> as well (Chinese word order) the gold part stays inside the first line
    var cl = function (x) { return esc(x.replace(/<[^>]+>/g, '').trim()); };
    h.innerHTML = !m ? ln(s) : m[3].trim() ? '<span class="ln">' + cl(m[1]) + '<span class="k">' + cl(m[2]) + '</span></span>' + ln(m[3]) : ln(m[1]) + ln(m[2], 1);
    if (W.BD3TV) BD3TV.refresh(); else if (W.BD3TFX) BD3TFX.refresh();   // video title (MK/EN) or the live text animation   // the animated title (v3/title_fx.js) re-splits the new text
  }
  function arm() { var h = $('.hero'); if (h) h.classList.add('arm'); }
  var total = 0;
  function readout() { var a = $('#roA'); if (a && total) a.textContent = total + ' ' + t('v3.films'); var b = $('#btA'); if (b && total) b.textContent = total + ' UNITS'; }
  // running timecode in the corner (24 fps), only while the hero is on screen
  (function () {
    var e = $('#roT'), hr = $('.hero'); if (!e || !hr || RM) return;
    var t0 = performance.now(), id = 0, p2 = function (n) { return (n < 10 ? '0' : '') + n; };
    var tick = function () { var f = Math.floor((performance.now() - t0) / 1000 * 24), s = Math.floor(f / 24); e.textContent = 'TC ' + p2(Math.floor(s / 3600) % 100) + ':' + p2(Math.floor(s / 60) % 60) + ':' + p2(s % 60) + ':' + p2(f % 24); };
    new IntersectionObserver(function (es) { clearInterval(id); if (es[0].isIntersecting && !D.hidden) id = setInterval(tick, 125); }).observe(hr);
  })();

  // ---------- boot: one sync count per session (the class is set in <head>, so there is no flash), then a hard cut to the title card
  (function () {
    if (!H.classList.contains('boot')) { arm(); return; }
    var n = $('#btN'), bar = $('#btB'), log = $$('#boot .bt-log li'), t0 = performance.now(), DUR = 1400, done = false;
    $('#btL').textContent = B.lang().toUpperCase(); $('#btP').textContent = (H.getAttribute('data-lamp') || 'tungsten').toUpperCase();
    function end() { if (done) return; done = true; H.classList.remove('boot'); try { sessionStorage.setItem('bd3_boot', '1'); } catch (e) {} arm(); }
    function tick(now) {
      if (done) return;
      var p = Math.min(1, (now - t0) / DUR), q = Math.floor(p * 100);
      n.textContent = (q < 10 ? '0' : '') + q; bar.style.width = q + '%';
      log.forEach(function (li, i) { if (p >= (i + 1) / (log.length + 1)) li.classList.add('on'); });
      if (p < 1) requestAnimationFrame(tick); else setTimeout(end, 240);
    }
    requestAnimationFrame(tick);
    $('#boot .bt-skip').addEventListener('click', end);
    D.addEventListener('keydown', function k(e) { if (e.key === 'Escape' || e.key === 'Enter') { end(); D.removeEventListener('keydown', k); } });
    setTimeout(end, 4000);
  })();

  // ---------- looping silent clips: load and play only while on screen
  var loopIO = ('IntersectionObserver' in W) ? new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      var v = e.target;
      if (e.isIntersecting) { if (RM || SAVE || D.body.classList.contains('lb-open')) return; if (!v.getAttribute('src')) v.src = v.getAttribute('data-loop'); var p = v.play(); if (p && p.catch) p.catch(function () {}); }
      else v.pause();
    });
  }, { rootMargin: '80px' }) : null;
  function loops(root) { if (loopIO) $$('video[data-loop]', root).forEach(function (v) { v.muted = true; loopIO.observe(v); }); }

  // ---------- film index and the unit card
  var FILMS = {}, ADDED = null;
  // films the owner retired as slop (never shown, whatever the source page lists)
  var RETIRED = { cf_wine_5_explainer: 1, cf_wine_6_story: 1 };
  function film(a, extra) {
    var id = a.getAttribute('data-film'); if (!id || RETIRED[id]) return null;
    var im = $('img', a), f = FILMS[id] || (FILMS[id] = { id: id, sub: {} });
    f.src = a.getAttribute('href'); f.poster = im ? im.getAttribute('src') : ''; f.du = txt(a, '.du'); f.ty = key(a, '.ct') || (extra || '');
    return f;
  }
  function newest(list) {
    if (!ADDED) return list;
    var at = function (f) { var d = ADDED[f.id.replace(/^h3_/, '')]; return d ? Date.parse(d) : 9e15; };
    return list.map(function (f, i) { return [f, at(f), i]; }).sort(function (x, y) { return (y[1] - x[1]) || (x[2] - y[2]); }).map(function (x) { return x[0]; });
  }
  function unit(f, attr) {
    return '<li class="unit"' + (attr || '') + '><a href="' + esc(f.src) + '" data-film="' + esc(f.id) + '"><span class="im"><img src="' + esc(f.poster) + '" alt="" data-ia="alt:' + esc(f.id) + '.alt" width="960" height="540" loading="lazy" decoding="async">' +
      '<span class="go" aria-hidden="true"></span>' + (f.du ? '<span class="du num">' + esc(f.du) + '</span>' : '') + '</span>' +
      '<span class="tx">' + (f.ty ? '<span class="ty" data-i="' + esc(f.ty) + '"></span>' : '') + '<span class="ti" data-i="' + esc(f.id) + '.t"></span><span class="tl" data-i="' + esc(f.id) + '.l"></span></span></a></li>';
  }
  // hover preview (desktop pointers only): the still comes alive after a short dwell, one at a time
  var pv = null, pvT = 0;
  function unhover() { clearTimeout(pvT); if (pv) { var li = pv.closest('.unit'); if (li) li.classList.remove('live'); pv.removeAttribute('src'); pv.load(); pv.remove(); pv = null; } }
  if (HOVER && !RM && !SAVE) {
    D.addEventListener('pointerover', function (e) {
      var a = e.target.closest && e.target.closest('.unit a[data-film]'); if (!a) return;
      if (pv && a.contains(pv)) return;
      unhover();
      pvT = setTimeout(function () {
        var f = FILMS[a.getAttribute('data-film')], im = $('.im', a); if (!f || !im || D.body.classList.contains('lb-open')) return;
        pv = D.createElement('video'); pv.muted = true; pv.playsInline = true; pv.loop = true; pv.preload = 'auto'; pv.setAttribute('aria-hidden', 'true'); pv.tabIndex = -1;
        pv.src = f.src + '#t=2'; im.appendChild(pv);
        pv.addEventListener('playing', function () { var li = a.closest('.unit'); if (li && pv && a.contains(pv)) li.classList.add('live'); }, { once: true });
        var p = pv.play(); if (p && p.catch) p.catch(function () {});
      }, 220);
    });
    D.addEventListener('pointerout', function (e) { var a = e.target.closest && e.target.closest('.unit a[data-film]'); if (a && !a.contains(e.relatedTarget)) unhover(); });
  }

  // ---------- film player (dialog): HLS through vplay.js, subtitles, previous / next inside the list the film was opened from
  var lb = $('#lb'), lv = $('video', lb), lbT = $('#lbT'), lbL = $('.mt p', lb), cur = null, ctx = [], opener = null;
  function subLang(ls) { var l = B.lang(); if (ls.indexOf(l) >= 0) return l; var p = ['sr', 'hr', 'sl', 'bg'].indexOf(l) >= 0 ? 'mk' : 'en'; return ls.indexOf(p) >= 0 ? p : ls[0]; }
  function tracks() {
    $$('track', lv).forEach(function (x) { x.remove(); });
    var f = FILMS[cur]; if (!f) return; var ls = Object.keys(f.sub || {}); if (!ls.length) return;
    var want = subLang(ls);
    ls.forEach(function (L) { var tr = D.createElement('track'); tr.kind = 'subtitles'; tr.srclang = L; tr.label = L === 'mk' ? 'Македонски' : 'English'; tr.src = f.sub[L]; if (L === want) tr.default = true; lv.appendChild(tr); });
    setTimeout(function () { for (var i = 0; i < lv.textTracks.length; i++) lv.textTracks[i].mode = lv.textTracks[i].language === want ? 'showing' : 'disabled'; }, 50);
  }
  function show(id) {
    var f = FILMS[id]; if (!f) return; cur = id;
    lbT.textContent = t(id + '.t'); lbT.setAttribute('data-i', id + '.t'); lbL.textContent = t(id + '.l'); lbL.setAttribute('data-i', id + '.l');
    lv.poster = f.poster;
    if (W.BDV) BDV.attach(lv, f.src, true); else { lv.src = f.src; var p = lv.play(); if (p && p.catch) p.catch(function () {}); }
    tracks();
    $$('.pn [data-step]', lb).forEach(function (b) { b.disabled = ctx.length < 2; });
    try { W.dispatchEvent(new CustomEvent('bd-film-open', { detail: { id: id, video: lv } })); } catch (e) {}
  }
  function openFilm(a) {
    var id = a.getAttribute('data-film'); if (!FILMS[id] || typeof lb.showModal !== 'function') return false;
    opener = a; unhover();
    var box = a.closest('ul,.duo') || D; ctx = $$('a[data-film]', box).filter(function (x) { return !x.closest('[hidden]'); }).map(function (x) { return x.getAttribute('data-film'); });
    lb.showModal(); D.body.classList.add('lb-open');
    $$('video').forEach(function (x) { if (x !== lv && !x.paused) x.pause(); });
    show(id); $('[data-close]', lb).focus({ preventScroll: true });
    return true;
  }
  function step(d) { if (ctx.length < 2) return; var i = ctx.indexOf(cur); show(ctx[(i + d + ctx.length) % ctx.length]); }
  lb.addEventListener('close', function () {
    lv.pause(); if (W.BDV) BDV.detach(lv); lv.removeAttribute('src'); $$('track', lv).forEach(function (x) { x.remove(); }); lv.load(); cur = null;
    D.body.classList.remove('lb-open'); try { W.dispatchEvent(new Event('bd-film-closed')); } catch (e) {}
    if (opener && opener.isConnected) opener.focus({ preventScroll: true }); opener = null;
  });
  lb.addEventListener('click', function (e) { if (e.target === lb || e.target.closest('[data-close]')) lb.close(); var s = e.target.closest('[data-step]'); if (s) step(+s.getAttribute('data-step')); });
  lb.addEventListener('keydown', function (e) { if (e.target.tagName === 'VIDEO') return; if (e.key === 'ArrowRight') step(1); if (e.key === 'ArrowLeft') step(-1); });
  D.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-film]'); if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
    if (openFilm(a)) e.preventDefault();
  });

  // ---------- demo films (#films): type filter, 12 at a time
  var G = { list: [], f: 'all', n: 12 };
  function drawFilms() {
    var ul = $('#grid'), vis = G.list.filter(function (f) { return G.f === 'all' || f.cat === G.f; });
    ul.innerHTML = vis.slice(0, G.n).map(function (f) { return unit(f); }).join('');
    $('#fmore').hidden = vis.length <= G.n; B.apply(ul);
    $$('#fchips .chip').forEach(function (c) { c.setAttribute('aria-pressed', String(c.getAttribute('data-f') === G.f)); });
  }
  function films(doc) {
    G.list = newest($$('#grid li.fc', doc).map(function (li) { var f = film($('a', li), 'cat.' + li.getAttribute('data-cat')); if (f) f.cat = li.getAttribute('data-cat'); return f; }).filter(Boolean));
    var cats = ['all'].concat(['sec', 'tl', 'con'].filter(function (c) { return G.list.some(function (f) { return f.cat === c; }); }));
    $('#fchips').innerHTML = cats.map(function (c) { var n = c === 'all' ? G.list.length : G.list.filter(function (f) { return f.cat === c; }).length; return '<button type="button" class="chip" data-f="' + c + '" aria-pressed="false"><span data-i="f.' + c + '"></span> <b class="num">' + n + '</b></button>'; }).join('');
    B.apply($('#fchips')); count('n-films', G.list.length); drawFilms();
    $('#fchips').addEventListener('click', function (e) { var c = e.target.closest('.chip'); if (!c) return; G.f = c.getAttribute('data-f'); G.n = 12; drawFilms(); });
    $('#fmore').addEventListener('click', function () { var had = $$('#grid .unit').length; G.n += 12; drawFilms(); var nx = $$('#grid .unit a')[had]; if (nx) nx.focus({ preventScroll: true }); });
  }

  // ---------- video gallery by industry (#industries): overview = 4 newest per industry, a chip = the whole industry
  // 6 Dec 2026 (owner: "restructure and redesign the section with the categories"): 39 equal chips became two levels.
  // Level 1 = 6 sector tabs (+ All, + BD logo) as large tiles with a film count; level 2 = only that sector's industries.
  var SG = [['ind', ['energy', 'solar', 'steel_cement', 'construction', 'road', 'agro', 'landscaping', 'logistics', 'industry_showreel']],
    ['ret', ['retail', 'food', 'beverages', 'wine', 'horeca', 'textile', 'store_fitout', 'expo_stand', 'product_launch']],
    ['re', ['real_estate', 'developer', 'interior_design', 'furniture', 'office_fitout', 'apartment_staging']],
    ['fin', ['banking', 'insurance', 'it', 'telecom', 'oled', 'automotive', 'recruitment']],
    ['hea', ['health', 'pharma', 'beauty', 'fitness']],
    ['tou', ['tourism', 'events', 'education']]];
  var C = { cats: [], by: {}, sel: '', sec: '', n: 6 };
  function secOf(id) { if (id === 'bd') return 'bd'; for (var i = 0; i < SG.length; i++) if (SG[i][1].indexOf(id) > -1) return SG[i][0]; return 'ind'; }
  function inSec(c) { return !C.sec || secOf(c.id) === C.sec; }
  function drawInd() {
    var ul = $('#cgrid'), h = '', pool = C.cats.filter(inSec), cats = C.sel ? pool.filter(function (c) { return c.id === C.sel; }) : pool.slice(0, C.n);
    cats.forEach(function (c) {
      var l = C.by[c.id] || [];
      h += '<li class="gh"><h3 data-i="cc.' + esc(c.id) + '"></h3><b class="num">' + l.length + '</b>' + (!C.sel && l.length > 4 ? '<button type="button" class="lnk" data-c="' + esc(c.id) + '" data-n="' + l.length + '"></button>' : '') + '</li>';
      h += (C.sel ? l : l.slice(0, 4)).map(function (f) { return unit(f); }).join('');
    });
    ul.innerHTML = h; B.apply(ul); catall();
    $('#cmore').hidden = !!C.sel || pool.length <= C.n;
    // level 2: the industries of the chosen sector only (hidden for All and for BD logo)
    var sub = C.sec && C.sec !== 'bd' ? pool : [];
    $('#cchips').hidden = !sub.length;
    $('#cchips').innerHTML = sub.length ? '<button type="button" class="chip" data-c="" aria-pressed="' + !C.sel + '"><span data-i="f.all"></span> <b class="num">' + pool.reduce(function (n, c) { return n + C.by[c.id].length; }, 0) + '</b></button>' +
      sub.map(function (c) { return '<button type="button" class="chip" data-c="' + esc(c.id) + '" aria-pressed="' + (c.id === C.sel) + '"><span data-i="cc.' + esc(c.id) + '"></span> <b class="num">' + C.by[c.id].length + '</b></button>'; }).join('') : '';
    B.apply($('#cchips'));
    $$('#ctabs .stile').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-s') === C.sec)); });
  }
  function catall() { $$('#cgrid .lnk[data-n]').forEach(function (b) { b.textContent = (t('cf.catall') || 'All {n} →').replace('{n}', b.getAttribute('data-n')); }); }
  function industries(doc) {
    $$('#cgrid li.fc', doc).forEach(function (li) { var c = li.getAttribute('data-c'), f = film($('a', li)); if (!f) return; (C.by[c] || (C.by[c] = [])).push(f); });
    C.cats = $$('#industries .chip[data-c]', doc).map(function (b) { return { id: b.getAttribute('data-c') }; }).filter(function (c) { return c.id && C.by[c.id]; });
    Object.keys(C.by).forEach(function (c) { C.by[c] = newest(C.by[c]); if (!C.cats.some(function (x) { return x.id === c; })) C.cats.push({ id: c }); });
    var n = 0, cnt = {}; C.cats.forEach(function (c) { n += C.by[c.id].length; var s = secOf(c.id); cnt[s] = (cnt[s] || 0) + C.by[c.id].length; }); count('n-ind', n);
    var tabs = $('#ctabs'); if (!tabs) { tabs = D.createElement('div'); tabs.id = 'ctabs'; tabs.className = 'stiles'; tabs.setAttribute('role', 'group'); $('#cchips').parentNode.insertBefore(tabs, $('#cchips')); }
    var tile = function (id, key, k) { var c = id ? C.cats.filter(function (x) { return secOf(x.id) === id; })[0] : null, f = c && C.by[c.id][0];
      return '<button type="button" class="stile" data-s="' + id + '" aria-pressed="false">' + (f && f.poster ? '<img src="' + esc(f.poster) + '" alt="" loading="lazy" decoding="async">' : '') +
        '<span class="st-t" data-i="' + key + '"></span><b class="num">' + k + '</b></button>'; };
    tabs.innerHTML = tile('', 'v3.sg.all', n) + SG.filter(function (g) { return cnt[g[0]]; }).map(function (g) { return tile(g[0], 'v3.sg.' + g[0], cnt[g[0]]); }).join('') + (cnt.bd ? tile('bd', 'cc.bd', cnt.bd) : '');
    B.apply(tabs);
    $('#cchips').className = 'chips scroll sub'; drawInd();
    var pick = function (c) { C.sel = c; drawInd(); };
    tabs.addEventListener('click', function (e) { var b = e.target.closest('.stile'); if (!b) return; C.sec = b.getAttribute('data-s'); C.sel = C.sec === 'bd' ? 'bd' : ''; C.n = 6; drawInd(); });
    $('#cchips').addEventListener('click', function (e) { var c = e.target.closest('.chip'); if (c) pick(c.getAttribute('data-c')); });
    $('#cgrid').addEventListener('click', function (e) { var b = e.target.closest('.lnk[data-c]'); if (!b) return; pick(b.getAttribute('data-c')); $('#industries').scrollIntoView({ behavior: RM ? 'auto' : 'smooth' }); });
    $('#cmore').addEventListener('click', function () { C.n += 6; drawInd(); });
  }
  // ---------- sectors: one film plus loose shots from the same sector
  var S = { list: [], cur: 0 };
  function drawSec() {
    var s = S.list[S.cur], box = $('#spanel'); if (!s) return;
    box.innerHTML = '<ul>' + unit(s.f) + '</ul><div class="shots"><p class="sl" data-i="sec.shots"></p>' + s.shots.map(function (x) {
      return '<figure><video muted loop playsinline preload="none" poster="' + esc(x.poster) + '" data-loop="' + esc(x.loop) + '" aria-hidden="true" tabindex="-1"></video><figcaption' + (x.k ? ' data-i="' + esc(x.k) + '"' : '') + '></figcaption></figure>'; }).join('') + '</div>';
    B.apply(box); loops(box);
    $$('#stabs .chip').forEach(function (c, i) { c.setAttribute('aria-pressed', String(i === S.cur)); });
  }
  function sectors(doc) {
    S.list = $$('#sectors .spanel', doc).map(function (p) {
      var a = $('a.sfilm', p), f = a && film(a, 'sec.film'); if (!f) return null;
      return { f: f, shots: $$('.sshots figure', p).map(function (g) { var v = $('video', g); return v ? { poster: v.getAttribute('poster'), loop: v.getAttribute('data-loop'), k: key(g, 'figcaption') } : null; }).filter(Boolean) };
    }).filter(Boolean);
    if (!S.list.length) { $('#sectors').hidden = true; return; }
    count('n-sec', S.list.length);
    $('#stabs').innerHTML = S.list.map(function (s, i) { return '<button type="button" class="chip" data-s="' + i + '" aria-pressed="false" data-i="' + esc(s.f.id) + '.t"></button>'; }).join('');
    B.apply($('#stabs')); drawSec();
    $('#stabs').addEventListener('click', function (e) { var c = e.target.closest('.chip'); if (!c) return; S.cur = +c.getAttribute('data-s'); drawSec(); });
  }

  // ---------- image to video: the key frame and what the model made of it
  function i2v(doc) {
    var ps = $$('#i2v li.pair', doc); if (!ps.length) { $('#i2v').hidden = true; return; }
    count('n-i2v', ps.length);
    $('#pairs').innerHTML = ps.map(function (p) {
      var im = $('.pi img', p), v = $('.pv video', p); if (!im || !v) return '';
      var ia = im.getAttribute('data-ia') || '';
      return '<li class="pair"><div class="pp"><figure class="pi"><img src="' + esc(im.getAttribute('src')) + '" alt=""' + (ia ? ' data-ia="' + esc(ia) + '"' : '') + ' width="960" height="528" loading="lazy" decoding="async"><span data-i="i2v.img"></span></figure>' +
        '<span class="arr" aria-hidden="true"></span><figure class="pv"><video muted loop playsinline preload="none" poster="' + esc(v.getAttribute('poster')) + '" data-loop="' + esc(v.getAttribute('data-loop')) + '" aria-hidden="true" tabindex="-1"></video><span data-i="i2v.vid"></span></figure></div>' +
        '<div class="pc"><b data-i="' + esc(key(p, '.pc b')) + '"></b><p><small data-i="i2v.prompt"></small> <span data-i="' + esc(key(p, '.pc p span')) + '"></span></p></div></li>';
    }).join('');
    B.apply($('#pairs')); loops($('#pairs'));
  }

  // ---------- timelapse: each stage is a key frame, the clip animates the move to the next one
  var U = { list: [], cur: 0, step: 0, on: !RM && !SAVE, vis: false, tm: 0 };
  function drawBu() {
    var p = U.list[U.cur], box = $('#bview'); if (!p) return;
    box.innerHTML = '<div class="stage vp"><img alt="" width="960" height="528"><video muted playsinline preload="none" aria-hidden="true" tabindex="-1"></video>' +
      '<span class="bn num" aria-hidden="true"><b>01</b><small> / ' + (p.steps.length < 10 ? '0' : '') + p.steps.length + '</small></span><span class="bl" aria-live="polite"></span></div>' +
      '<ol class="steps" style="--n:' + p.steps.length + '" data-ia="aria-label:bu.steps">' + p.steps.map(function (s, i) {
        return '<li><button type="button" data-k="' + i + '"><img src="' + esc(s.th) + '" alt="" width="320" height="176" loading="lazy" decoding="async"><span><i>' + (i < 9 ? '0' : '') + (i + 1) + '</i><span data-i="' + esc(s.k) + '"></span></span></button></li>'; }).join('') + '</ol>' +
      '<div class="more"><button class="btn b sm" type="button" id="bpp"></button></div>';
    B.apply(box);
    $('#bview .steps').addEventListener('click', function (e) { var b = e.target.closest('button[data-k]'); if (b) go(+b.getAttribute('data-k'), true); });
    $('#bpp').addEventListener('click', function () { U.on = !U.on; go(U.step); });
    $$('#btabs .chip').forEach(function (c, i) { c.setAttribute('aria-pressed', String(i === U.cur)); });
    U.step = 0; go(0);
  }
  function go(i, user) {
    var p = U.list[U.cur]; if (!p) return; clearTimeout(U.tm);
    U.step = i = (i + p.steps.length) % p.steps.length;
    var s = p.steps[i], st = $('#bview .stage'), im = $('img', st), v = $('video', st);
    im.src = s.kf; v.pause(); v.style.opacity = 0; v.removeAttribute('src');
    $('.bn b', st).textContent = (i < 9 ? '0' : '') + (i + 1);
    var lab = $('#bview .steps button[data-k="' + i + '"] span span'); $('.bl', st).textContent = lab ? lab.textContent : '';
    $$('#bview .steps button').forEach(function (b, k) { if (k === i) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current'); });
    var pp = $('#bpp'); if (pp) pp.textContent = t(U.on ? 'bu.pause' : 'bu.play');
    if (!U.on || !U.vis) return;
    var next = function () { if (U.on && U.vis) go(U.step + 1); };
    if (!s.clip) { U.tm = setTimeout(next, 2600); return; }
    v.src = s.clip; v.onplaying = function () { v.style.opacity = 1; }; v.onended = next; v.onerror = function () { U.tm = setTimeout(next, 2600); };
    var pr = v.play(); if (pr && pr.catch) pr.catch(function () { U.tm = setTimeout(next, 2600); });
  }
  function buildup(doc) {
    U.list = $$('#buildup .bview', doc).map(function (b) {
      var id = (b.id || '').replace(/^bv-/, '');
      return { id: id, steps: $$('.bsteps button[data-kf]', b).map(function (x) { var im = $('img', x); return { kf: x.getAttribute('data-kf'), clip: x.getAttribute('data-clip') || '', th: im ? im.getAttribute('src') : x.getAttribute('data-kf'), k: key(x, 'span[data-i]') }; }) };
    }).filter(function (p) { return p.steps.length; });
    if (!U.list.length) { $('#buildup').hidden = true; return; }
    count('n-bu', U.list.length);
    $('#btabs').innerHTML = U.list.map(function (p, i) { return '<button type="button" class="chip" data-b="' + i + '" aria-pressed="false" data-i="bu.' + esc(p.id) + '"></button>'; }).join('');
    B.apply($('#btabs')); drawBu();
    $('#btabs').addEventListener('click', function (e) { var c = e.target.closest('.chip'); if (!c) return; U.cur = +c.getAttribute('data-b'); drawBu(); });
    new IntersectionObserver(function (es) { U.vis = es[0].isIntersecting; if (U.vis) go(U.step); else { clearTimeout(U.tm); var v = $('#bview video'); if (v) v.pause(); } }, { threshold: .3 }).observe($('#bview'));
  }

  // ---------- pricing: the live rank cards, re-plated. Their hooks stay as they are so the offer configurator fills the prices
  //            and opens the offer form (article.rk[data-pkg], .rks, .amt[data-price-for], .btn.want)
  function pricing(doc) {
    var src = $('#pricing .ranks', doc), box = $('#ranks'); if (!src) return;
    var r = D.importNode(src, true); r.className = 'ranks';
    $$('article', r).forEach(function (a, i) {
      a.className = 'rk pl'; $$('svg', a).forEach(function (x) { x.remove(); });
      var ins = D.createElement('div'); ins.className = 'ins'; ins.setAttribute('aria-hidden', 'true'); for (var k = 0; k <= i; k++) ins.appendChild(D.createElement('i'));
      a.insertBefore(ins, a.firstChild);
      var b = $('.btn', a); if (b) b.className = 'btn want ' + (a.getAttribute('data-pkg') === 'custom' ? 'a' : 'b');
    });
    box.appendChild(r); B.apply(r); count('n-price', $$('article', r).length);
    var css = D.createElement('link'); css.id = 'bd-offer-css'; css.rel = 'stylesheet'; css.href = '/api/offer/static/configurator.css?v=4'; D.head.appendChild(css);
    var js = D.createElement('script'); js.id = 'bd-offer-js'; js.src = '/api/offer/static/configurator.js?v=4'; js.setAttribute('data-api', '/api/offer'); js.setAttribute('data-site', '1'); D.body.appendChild(js);
  }
  // the configurator's game note links to the classic account and game pages: send them to the v3 ones
  D.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('.bdo-slop a, .bdo-box a[href*="account.html"], .bdo-box a[href*="slophunt.html"]'); if (!a) return;
    var m = (a.getAttribute('href') || '').match(/(^|\/)(account|slophunt)\.html/); if (m && a.getAttribute('href').indexOf('v3/') < 0) a.href = B.P + m[2] + '.html?lang=' + B.lang();
  }, true);

  function faq(doc) {
    var src = $('.faq', doc); if (!src) return;
    var f = D.importNode(src, true); f.className = 'faq';
    $$('details', f).forEach(function (d) { d.removeAttribute('class'); $$('summary i', d).forEach(function (x) { x.remove(); }); });
    $('#faqs').appendChild(f); B.apply(f); count('n-faq', $$('details', f).length);
  }

  // ---------- contact: the address from the live page's data (brand.json), the same mailto form (nothing is sent or stored by the site)
  function contact(doc, CT) {
    var w = $('#ways'), mail = CT && CT.email;
    w.innerHTML = (mail ? '<a class="pl" href="mailto:' + esc(mail) + '"><small data-i="c.mail"></small><b>' + esc(mail) + '</b></a>' : '') + '<div class="pl"><small data-i="c.where"></small><b data-i="c.where.v"></b></div>';
    B.apply(w);
    var fb = $('.foot .fb'); if (mail && fb && !$('.ml', fb)) { var a = D.createElement('a'); a.className = 'ml'; a.href = 'mailto:' + mail; a.textContent = mail; fb.insertBefore(a, fb.children[1] || null); }
    var src = $('#qf', doc); if (!src || !mail) return;
    var f = D.importNode(src, true); f.className = ''; f.removeAttribute('action');
    $$('label', f).forEach(function (l) { l.className = 'fld'; }); $$('.rv', f).forEach(function (x) { x.classList.remove('rv'); });
    var note = $('.fnote', f); if (note) note.className = 'note';
    var wrap = D.createElement('div'); wrap.className = 'pl form'; wrap.appendChild(f); $('#qfw').appendChild(wrap); B.apply(f);
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var fd = new FormData(f), err = $('.err', f), g = function (k) { return (fd.get(k) || '').toString().trim(); };
      if (!g('name') || !g('email') || !g('message') || !$('[name=email]', f).checkValidity()) { err.hidden = false; ($(':invalid', f) || $('[name=name]', f)).focus(); return; }
      err.hidden = true;
      var sel = $('select', f), pkg = sel.options[sel.selectedIndex].textContent;
      var lines = [[t('fm.name'), g('name')], [t('fm.company'), g('company')], [t('fm.email'), g('email')], [t('fm.phone'), g('phone')], [t('fm.pkg'), pkg]].filter(function (r) { return r[1]; }).map(function (r) { return r[0] + ': ' + r[1]; });
      location.href = 'mailto:' + mail + '?subject=' + encodeURIComponent(t('fm.subj') + ' · BIG DOGMA' + (g('company') ? ' · ' + g('company') : '')) + '&body=' + encodeURIComponent(lines.join('\n') + '\n\n' + g('message') + '\n');
    });
    f.hidden = false;
  }

  // ---------- minimap + current menu item + the lock-on of each section heading
  function map() {
    var mm = $('#mm'), secs = $$('main > section.sec[id]').filter(function (s) { return !s.hidden; });
    mm.innerHTML = secs.map(function (s) { return '<a href="#' + s.id + '"><i aria-hidden="true"></i><span data-i="' + esc(key(s, '.seam .code')) + '"></span></a>'; }).join('');
    B.apply(mm);
    var mark = function (id) { $$('#mm a, .bar .links a').forEach(function (a) { var on = (a.getAttribute('href') || '').replace(/^.*#/, '') === id && a.getAttribute('href').indexOf('#') >= 0; if (on) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); }); };
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) mark(e.target.id); }); }, { rootMargin: '-45% 0px -50% 0px' });
    secs.forEach(function (s) { io.observe(s); });
    new IntersectionObserver(function (es) { if (es[0].isIntersecting) mark(''); }, { threshold: .5 }).observe($('.hero'));
    var ho = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); ho.unobserve(e.target); } }); }, { rootMargin: '0px 0px -12% 0px' });
    $$('.sh h2').forEach(function (h) { ho.observe(h); });
  }

  // ---------- the bridge
  function grab(html, name) {
    var i = html.indexOf(name + '='); if (i < 0) return null; i += name.length + 1;
    var o = html[i], c = o === '[' ? ']' : o === '{' ? '}' : '', d = 0, inS = false, es = false; if (!c) return null;
    for (var k = i; k < html.length; k++) {
      var ch = html[k];
      if (inS) { if (es) es = false; else if (ch === '\\') es = true; else if (ch === '"') inS = false; }
      else if (ch === '"') inS = true; else if (ch === o) d++; else if (ch === c) { d--; if (!d) { try { return JSON.parse(html.slice(i, k + 1)); } catch (e) { return null; } } }
    }
    return null;
  }
  function fail() { ['#grid', '#cgrid'].forEach(function (s) { var u = $(s); if (u && !$('.unit', u)) u.innerHTML = '<li class="gh"><p role="alert">' + esc(t('v3.load_err')) + '</p></li>'; }); map(); }
  function build(html) {
    var doc = new DOMParser().parseFromString(html, 'text/html');
    // the page ships with these boxes already filled (v3/prerender.js) so readers without script and search engines get the content; redraw them live
    ['fchips', 'grid', 'cchips', 'cgrid', 'stabs', 'spanel', 'pairs', 'btabs', 'bview', 'ranks', 'faqs', 'ways', 'qfw'].forEach(function (id) { var e = D.getElementById(id); if (e) e.innerHTML = ''; });
    (grab(html, 'BD_FILMS') || []).forEach(function (f) { FILMS[f.id] = { id: f.id, src: f.src, poster: f.poster, sub: f.sub || {} }; });
    W.BD_SHOWREEL = grab(html, 'BD_SHOWREEL') || []; W.DOGMA_HERO = grab(html, 'DOGMA_HERO'); var CT = grab(html, 'BD_CONTACT') || {};
    var steps = [[films, doc], [industries, doc], [sectors, doc], [i2v, doc], [buildup, doc], [pricing, doc], [faq, doc]];
    steps.forEach(function (s) { try { s[0](s[1]); } catch (e) { if (W.console) console.error(e); } });
    try { contact(doc, CT); } catch (e) { if (W.console) console.error(e); }
    total = Object.keys(FILMS).length; readout();
    var hv = $('#howv'), lh = $('#process video[src]', doc); if (hv && lh) { hv.poster = lh.getAttribute('poster') || hv.poster; hv.src = lh.getAttribute('src'); if (W.BDV && BDV.lazy) BDV.lazy(hv); }
    count('n-reel', W.BD_SHOWREEL.length);
    if (W.BD_SHOWREEL.length) load('showreel.js?v=' + V);
    if (W.DOGMA_HERO) load('logo_fx/hero_bg.js?v=' + V);
    map();
    if (location.hash.length > 1) { var tgt = D.getElementById(location.hash.slice(1)); if (tgt) tgt.scrollIntoView(); }
  }

  B.onLang(function () { hero(); readout(); catall(); var st = $('#bview .stage'); if (st) { var lab = $('#bview .steps button[aria-current] span span'); if (lab) $('.bl', st).textContent = lab.textContent; var pp = $('#bpp'); if (pp) pp.textContent = t(U.on ? 'bu.pause' : 'bu.play'); } });
  B.ready(function () {
    hero();
    var added = fetch('films/added.json').then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
    var page = fetch(SRC, { credentials: 'omit' }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); });
    Promise.all([page, added]).then(function (a) { ADDED = a[1]; build(a[0]); }).catch(function (e) { if (W.console) console.error(e); fail(); });
  });
})();
