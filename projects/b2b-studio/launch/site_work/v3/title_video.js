/* bigdogma v3: the hero title as AI-generated video (all 8 languages: bg, en, hr, mk, sl, sq, sr, zh).
   Each clip starts and ends on the same still title frame, so any clip can follow any other. Two <video> elements take turns:
   the next clip is loaded while the current one plays and fades in over its last 0.25 s, which hides the small difference
   between a clip's last frame and the next clip's first. Clips are shuffled; no clip plays twice in a row.
   The real <h1> text stays in the page (search engines, screen readers, other languages); it is only made invisible while a clip
   covers it. Off under prefers-reduced-motion, on Save-Data, and for languages without clips: there the live text title
   (v3/title_fx.js) is shown. A pause button stops the clips (WCAG 2.2.2). Black clip background is removed with mix-blend-mode: screen. */
(function () {
  'use strict';
  var W = window, D = document, H = D.documentElement;
  var BASE = 'v3/media/title/', V = '?v=20261207a';
  // box = the title's bounding box in the 1280 x 546 frame (measured on the poster): it lines the clip up with the real h1
  var SETS = {
    bg: { box: [165, 76, 1117, 466], clips: ['aurora', 'blueprint', 'circuit', 'embers', 'glitch', 'ink', 'marble', 'melt', 'plasma', 'vhs', 'vines'] },
    en: { box: [17, 92, 860, 474], clips: ['aurora', 'blueprint', 'clockwork', 'crystal', 'embers', 'fire', 'galaxy', 'gears', 'hologram', 'ink', 'magnet', 'marble', 'oilslick', 'plasma', 'storm', 'vhs'] },
    hr: { box: [9, 64, 839, 503], clips: ['aurora', 'embers', 'galaxy', 'ink', 'marble', 'plasma', 'sand', 'storm', 'vhs'] },
    mk: { box: [24, 115, 839, 473], clips: ['aurora', 'circuit', 'clockwork', 'coins', 'crystal', 'embers', 'glitch', 'ice', 'ink', 'lava', 'magnet', 'marble', 'oilslick', 'origami', 'plasma', 'prism', 'rust', 'shatter', 'storm'] },
    sl: { box: [9, 66, 843, 499], clips: ['aurora', 'embers', 'galaxy', 'ink', 'plasma', 'rust', 'storm'] },
    sq: { box: [73, 76, 832, 477], clips: ['aurora', 'coins', 'embers', 'marble', 'plasma'] },
    sr: { box: [23, 53, 853, 520], clips: ['aurora', 'embers', 'galaxy', 'ink', 'marble', 'plasma', 'sand'] },
    zh: { box: [11, 104, 871, 451], clips: ['aurora', 'circuit', 'crystal'] },
  };
  var FW = 1280, FH = 546, FADE = 250;
  var RM = W.matchMedia && W.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var SAVE = navigator.connection && navigator.connection.saveData;
  var h1, wrap, vids = [], cur = 0, set = null, lang = null, last = '', paused = false, onScreen = true, btn, timer;

  function pick() {
    var c = set.clips.filter(function (n) { return n !== last; });
    last = c[Math.floor(Math.random() * c.length)] || set.clips[0];
    return BASE + lang + '_' + last + '.mp4' + V;
  }
  function place() {
    if (!wrap || !h1) return;
    // width of the widest text line (the h1 box itself is wider than its text)
    var b = set.box, h = h1.offsetHeight, w = 0;
    [].forEach.call(h1.querySelectorAll('.ln'), function (l) { w = Math.max(w, l.getBoundingClientRect().width); });
    if (!w) w = h1.offsetWidth;
    var vw = w * FW / (b[2] - b[0]), vh = vw * FH / FW;
    wrap.style.width = vw + 'px'; wrap.style.height = vh + 'px';
    // the clip layer lives in .hero (outside .card, whose z-index would isolate it and stop the black from blending away)
    var hr = wrap.parentNode.getBoundingClientRect(), r = h1.getBoundingClientRect();
    wrap.style.left = (r.left - hr.left - b[0] / FW * vw) + 'px';
    wrap.style.top = (r.top - hr.top + h / 2 - (b[1] + b[3]) / 2 / FH * vh) + 'px';
  }
  function mk() {
    var v = D.createElement('video');
    v.muted = true; v.defaultMuted = true; v.playsInline = true; v.preload = 'auto';
    v.setAttribute('muted', ''); v.setAttribute('playsinline', ''); v.setAttribute('aria-hidden', 'true');
    v.disablePictureInPicture = true; v.tabIndex = -1;
    v.poster = BASE + lang + '_poster.jpg' + V;
    return v;
  }
  function queue(v) { v.src = pick(); v.load(); }
  function swap() {
    if (paused || !onScreen || D.hidden) return;
    var a = vids[cur], b = vids[1 - cur];
    var go = b.play(); if (go && go.catch) go.catch(function () {});
    b.classList.add('on'); a.classList.remove('on');
    cur = 1 - cur;
    setTimeout(function () { if (vids[1 - cur] === a) { a.pause(); queue(a); } }, FADE + 60);
  }
  function tick() {
    // swap a fade-length before the current clip ends
    var a = vids[cur];
    if (a.duration && !paused && onScreen && !D.hidden && a.duration - a.currentTime <= FADE / 1000 + .02) swap();
  }
  function setPaused(p) {
    paused = p;
    btn.setAttribute('aria-pressed', p ? 'true' : 'false');
    btn.setAttribute('aria-label', p ? (lang === 'mk' ? 'Пушти ја анимацијата' : 'Play the animation') : (lang === 'mk' ? 'Паузирај ја анимацијата' : 'Pause the animation'));
    btn.textContent = p ? '▶' : '❚❚';
    if (p) vids.forEach(function (v) { v.pause(); }); else { var g = vids[cur].play(); if (g && g.catch) g.catch(function () {}); }
    try { localStorage.setItem('bd_tv_paused', p ? '1' : ''); } catch (e) {}
  }
  function stop() {
    var old = D.querySelector('.hero > .tv'); if (old && old !== wrap) old.remove();
    if (!wrap) return;
    clearInterval(timer); vids.forEach(function (v) { v.pause(); v.removeAttribute('src'); v.load(); });
    wrap.remove(); btn.remove(); wrap = null; vids = [];
    if (h1) h1.classList.remove('tv-on');
  }
  function start() {
    h1 = D.getElementById('h1'); if (!h1) return;
    lang = (H.lang || 'mk').slice(0, 2); set = SETS[lang];
    stop();
    if (!set || RM || SAVE) { if (W.BD3TFX) W.BD3TFX.refresh(); return; }
    if (W.BD3TFX) W.BD3TFX.stop();
    wrap = D.createElement('span'); wrap.className = 'tv'; wrap.setAttribute('aria-hidden', 'true');
    vids = [mk(), mk()]; vids.forEach(function (v) { wrap.appendChild(v); });
    (h1.closest('.hero') || h1.parentNode).appendChild(wrap);
    btn = D.createElement('button'); btn.type = 'button'; btn.className = 'tv-pause';
    btn.addEventListener('click', function () { setPaused(!paused); });
    h1.parentNode.insertBefore(btn, h1.nextSibling);
    place();
    cur = 0; queue(vids[0]); queue(vids[1]);
    vids[0].classList.add('on');
    // the real text hides only once a clip can actually play, so a slow network never leaves a blank title
    vids[0].addEventListener('canplay', function first() {
      vids[0].removeEventListener('canplay', first);
      if (!wrap) return;
      h1.classList.add('tv-on');
      var stored = ''; try { stored = localStorage.getItem('bd_tv_paused') || ''; } catch (e) {}
      setPaused(!!stored);
    });
    vids.forEach(function (v) { v.addEventListener('ended', function () { if (v === vids[cur] && !paused) swap(); }); });
    timer = setInterval(tick, 50);
  }
  function vis() {
    if (!wrap) return;
    if (!onScreen || D.hidden) vids.forEach(function (v) { v.pause(); });
    else if (!paused) { var g = vids[cur].play(); if (g && g.catch) g.catch(function () {}); }
  }

  if (!('IntersectionObserver' in W)) return;
  W.addEventListener('resize', place);
  D.addEventListener('visibilitychange', vis);
  W.BD3TV = { refresh: function () { setTimeout(start, 0); }, stop: stop };
  function init() {
    var hero = D.querySelector('.hero') || D.getElementById('h1');
    if (hero) new IntersectionObserver(function (e) { onScreen = e[0].isIntersecting; vis(); }, { threshold: .1 }).observe(hero);
    start();
    if (D.fonts && D.fonts.ready) D.fonts.ready.then(place);
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', init); else init();
})();
