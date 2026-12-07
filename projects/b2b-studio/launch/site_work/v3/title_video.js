/* bigdogma v3: the hero title as AI-generated video (8 languages).
   7 Dec (owner: "I don't like that text showing. Only the video animations" + "fit on mobile"): each clip now plays only its animated middle
   (TRIM: measured per clip, where the frame leaves and returns to the still title), clips crossfade into each other, no poster, and the
   plain h1 text stays hidden while the clips run. On narrow screens the clip is scaled down to fit the hero width.
   Each clip starts and ends on the same still title frame, so any clip can follow any other. Two <video> elements take turns:
   the next clip is loaded while the current one plays and fades in over its last 0.25 s, which hides the small difference
   between a clip's last frame and the next clip's first. Clips are shuffled; no clip plays twice in a row.
   The real <h1> text stays in the page (search engines, screen readers, other languages); it is only made invisible while a clip
   covers it. Off under prefers-reduced-motion, on Save-Data, and for languages without clips: there the live text title
   (v3/title_fx.js) is shown. A pause button stops the clips (WCAG 2.2.2). Black clip background is removed with mix-blend-mode: screen. */
(function () {
  'use strict';
  var W = window, D = document, H = D.documentElement;
  var BASE = 'v3/media/title/', V = '?v=20261206u';
  // box = the title's bounding box in the 1280 x 546 frame (measured on the poster): it lines the clip up with the real h1
  // 6 Dec evening: 139 clips in all 8 languages (owner: the 4 older MK/EN clips removed; QC: first + last frame match the title keyframe; ghost-title and doubled-text clips rejected)
  var SETS = {
    mk: { box: [30, 117, 837, 472], clips: ['chrome', 'film', 'fire', 'gears', 'hologram', 'sand', 'smoke', 'water'] },
    en: { box: [36, 98, 855, 474], clips: ['chrome', 'circuit', 'film', 'glitch', 'ice', 'lava', 'melt', 'origami', 'prism', 'rust', 'sand', 'shatter', 'smoke', 'vines', 'water'] },
    bg: { box: [31, 110, 825, 452], clips: ['chrome', 'crystal', 'film', 'fire', 'hologram', 'ice', 'lava', 'origami', 'prism', 'rust', 'sand', 'shatter', 'smoke', 'water'] },
    hr: { box: [35, 80, 832, 499], clips: ['chrome', 'circuit', 'coins', 'crystal', 'film', 'fire', 'gears', 'glitch', 'hologram', 'ice', 'lava', 'magnet', 'melt', 'neon', 'origami', 'prism', 'rust', 'shatter', 'smoke', 'water'] },
    sl: { box: [42, 87, 830, 490], clips: ['chrome', 'crystal', 'film', 'fire', 'gears', 'hologram', 'ice', 'lava', 'melt', 'origami', 'prism', 'sand', 'shatter', 'smoke', 'vines', 'water'] },
    sq: { box: [34, 86, 826, 486], clips: ['chrome', 'circuit', 'crystal', 'film', 'fire', 'gears', 'glitch', 'hologram', 'ice', 'ink', 'lava', 'magnet', 'melt', 'origami', 'prism', 'rust', 'sand', 'shatter', 'smoke', 'storm', 'water'] },
    sr: { box: [52, 69, 841, 509], clips: ['chrome', 'circuit', 'crystal', 'film', 'fire', 'gears', 'glitch', 'hologram', 'ice', 'lava', 'magnet', 'melt', 'neon', 'origami', 'prism', 'rust', 'shatter', 'smoke', 'storm', 'water'] },
    zh: { box: [34, 114, 862, 451], clips: ['chrome', 'film', 'fire', 'ice', 'ink', 'magnet', 'melt', 'neon', 'origami', 'rust', 'shatter', 'smoke', 'storm', 'water'] }
  };
  // pause button label per language: [pause, play]
  var LBL = {
    mk: ['Паузирај ја анимацијата', 'Пушти ја анимацијата'], en: ['Pause the animation', 'Play the animation'],
    bg: ['Спри анимацията', 'Пусни анимацията'], hr: ['Pauziraj animaciju', 'Pokreni animaciju'],
    sl: ['Ustavi animacijo', 'Predvajaj animacijo'], sq: ['Ndalo animacionin', 'Luaj animacionin'],
    sr: ['Pauziraj animaciju', 'Pokreni animaciju'], zh: ['暂停动画', '播放动画']
  };
  var FW = 1280, FH = 546, FADE = 450, RATE = 0.8;   // owner 7 Dec: too fast, never finished: clips play at 80 % speed and run to the end of their motion
  var TRIM = /*TRIM*/{"bg_chrome":[0.33,4.58],"bg_crystal":[0.75,3.75],"bg_film":[0.5,4.42],"bg_fire":[0.33,3.83],"bg_hologram":[0.5,3.67],"bg_ice":[0.17,3.83],"bg_lava":[0.33,3.25],"bg_origami":[0.17,4.08],"bg_prism":[0.25,3.42],"bg_rust":[0.58,3.83],"bg_sand":[0.5,4.58],"bg_shatter":[0.17,4.58],"bg_smoke":[0.33,4.92],"bg_water":[0.5,4.17],"en_chrome":[0.42,3.83],"en_circuit":[0.75,3.75],"en_film":[0.5,4.58],"en_glitch":[0.42,3.58],"en_ice":[0.17,3.83],"en_lava":[0.5,3.08],"en_melt":[0.58,3.92],"en_origami":[0.42,4.5],"en_prism":[0.58,3.42],"en_rust":[0.5,4.0],"en_sand":[0.25,4.58],"en_shatter":[0.17,4.58],"en_smoke":[0.42,4.67],"en_vines":[0.42,3.33],"en_water":[0.25,4.25],"hr_chrome":[0.33,4.08],"hr_circuit":[0.58,3.67],"hr_coins":[0.42,4.17],"hr_crystal":[0.5,3.5],"hr_film":[0.58,4.58],"hr_fire":[0.17,3.83],"hr_gears":[0.5,4.0],"hr_glitch":[0.25,4.17],"hr_hologram":[0.33,3.83],"hr_ice":[0.42,3.67],"hr_lava":[0.5,3.08],"hr_magnet":[0.5,3.17],"hr_melt":[0.33,4.17],"hr_neon":[0.75,3.58],"hr_origami":[0.42,4.5],"hr_prism":[0.33,3.58],"hr_rust":[0.58,4.17],"hr_shatter":[0.17,4.58],"hr_smoke":[0.17,4.83],"hr_water":[0.25,3.92],"mk_chrome":[0.25,4.25],"mk_film":[0.58,4.5],"mk_fire":[0.25,3.92],"mk_gears":[0.58,4.0],"mk_hologram":[0.42,3.67],"mk_sand":[0.42,4.5],"mk_smoke":[0.33,4.92],"mk_water":[0.25,4.17],"sl_chrome":[0.25,4.0],"sl_crystal":[0.5,3.58],"sl_film":[0.5,4.58],"sl_fire":[0.25,3.75],"sl_gears":[0.67,4.0],"sl_hologram":[0.42,3.83],"sl_ice":[0.5,3.75],"sl_lava":[0.5,3.17],"sl_melt":[0.58,3.92],"sl_origami":[0.17,4.5],"sl_prism":[0.33,3.33],"sl_sand":[0.25,4.75],"sl_shatter":[0.17,4.67],"sl_smoke":[0.58,4.75],"sl_vines":[0.17,4.58],"sl_water":[0.67,4.08],"sq_chrome":[0.33,4.5],"sq_circuit":[0.33,3.5],"sq_crystal":[0.5,3.42],"sq_film":[0.33,4.58],"sq_fire":[0.08,3.75],"sq_gears":[0.42,4.33],"sq_glitch":[0.33,3.67],"sq_hologram":[0.5,4.17],"sq_ice":[0.17,4.08],"sq_ink":[0.25,4.33],"sq_lava":[0.17,3.33],"sq_magnet":[0.42,3.42],"sq_melt":[0.58,3.92],"sq_origami":[0.25,4.58],"sq_prism":[0.17,3.5],"sq_rust":[0.33,4.5],"sq_sand":[0.08,4.92],"sq_shatter":[0.25,4.58],"sq_smoke":[0.17,4.92],"sq_storm":[0.25,4.08],"sq_water":[0.17,3.92],"sr_chrome":[0.33,4.67],"sr_circuit":[0.42,3.5],"sr_crystal":[0.58,3.75],"sr_film":[0.58,4.33],"sr_fire":[0.25,3.92],"sr_gears":[0.42,4.17],"sr_glitch":[0.83,3.5],"sr_hologram":[0.42,3.83],"sr_ice":[0.5,4.0],"sr_lava":[0.5,3.5],"sr_magnet":[0.75,3.33],"sr_melt":[0.58,4.08],"sr_neon":[0.75,3.42],"sr_origami":[0.33,4.5],"sr_prism":[0.42,3.58],"sr_rust":[0.58,4.17],"sr_shatter":[0.25,4.58],"sr_smoke":[0.25,4.83],"sr_storm":[0.25,4.25],"sr_water":[0.08,3.92],"zh_chrome":[0.33,3.83],"zh_film":[0.75,4.42],"zh_fire":[0.33,3.92],"zh_ice":[0.5,3.92],"zh_ink":[0.58,4.42],"zh_magnet":[0.33,3.5],"zh_melt":[0.58,3.92],"zh_neon":[0.5,3.5],"zh_origami":[0.5,3.25],"zh_rust":[0.58,3.58],"zh_shatter":[0.42,4.08],"zh_smoke":[0.5,4.58],"zh_storm":[0.17,4.33],"zh_water":[0.42,3.83]}/*/TRIM*/;   // key lang_style -> [in s, out s]
  function trim(k, d) { var t = TRIM[k]; return t ? t : [0.8, Math.max(1.6, (d || 5) - 1.2)]; }
  var RM = W.matchMedia && W.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var SAVE = navigator.connection && navigator.connection.saveData;
  var fbT, h1, wrap, vids = [], cur = 0, set = null, lang = null, last = '', paused = false, onScreen = true, btn, timer;

  function pick() {
    var c = set.clips.filter(function (n) { return n !== last; });
    last = c[Math.floor(Math.random() * c.length)] || set.clips[0];
    return last;
  }
  function place() {
    if (!wrap || !h1) return;
    // width of the widest text line (the h1 box itself is wider than its text)
    var b = set.box, h = h1.offsetHeight, w = 0;
    [].forEach.call(h1.querySelectorAll('.ln'), function (l) { w = Math.max(w, l.getBoundingClientRect().width); });
    if (!w) w = h1.offsetWidth;
    var vw = w * FW / (b[2] - b[0]);
    // the clip layer lives in .hero (outside .card, whose z-index would isolate it and stop the black from blending away)
    var hr = wrap.parentNode.getBoundingClientRect(), r = h1.getBoundingClientRect();
    // the animated letters grow past the still title: on narrow screens scale the whole frame down to the hero width
    var maxW = hr.width * (hr.width < 760 ? 1.0 : 0.98); if (vw > maxW) vw = maxW;
    var vh = vw * FH / FW, lx = r.left - hr.left - b[0] / FW * vw;
    lx = Math.max(0, Math.min(lx, hr.width - vw));
    wrap.style.width = vw + 'px'; wrap.style.height = vh + 'px';
    wrap.style.left = lx + 'px';
    wrap.style.top = (r.top - hr.top + h / 2 - (b[1] + b[3]) / 2 / FH * vh) + 'px';
  }
  function mk() {
    var v = D.createElement('video');
    v.muted = true; v.defaultMuted = true; v.playsInline = true; v.preload = 'auto';
    v.setAttribute('muted', ''); v.setAttribute('playsinline', ''); v.setAttribute('aria-hidden', 'true');
    v.disablePictureInPicture = true; v.tabIndex = -1;
    // no poster: the poster is the still title, which the owner does not want to see
    return v;
  }
  function queue(v) {
    var k = lang + '_' + pick(); v._k = k; v._ready = false; v.defaultPlaybackRate = RATE; v.playbackRate = RATE;
    v.src = BASE + k + '.mp4' + V; v.load();
    v.addEventListener('loadedmetadata', function lm() { v.removeEventListener('loadedmetadata', lm); v._t = trim(k, v.duration); try { v.currentTime = v._t[0]; } catch (e) {} });
    v.addEventListener('seeked', function sk() { v.removeEventListener('seeked', sk); v._ready = true; });
  }
  function swap() {
    if (paused || !onScreen || D.hidden) return;
    var a = vids[cur], b = vids[1 - cur];
    if (!b._ready) return;   // next clip not seeked to its first animated frame yet: keep playing the current one
    b.playbackRate = RATE; var go = b.play(); if (go && go.catch) go.catch(function () {});
    place(); b.classList.add('on'); a.classList.remove('on');
    cur = 1 - cur;
    setTimeout(function () { if (vids[1 - cur] === a) { a.pause(); queue(a); } }, FADE + 80);
  }
  function tick() {
    // swap a fade-length before the current clip's animated part ends (its out point), never into the still title
    var a = vids[cur], out = a._t ? a._t[1] : a.duration;
    if (a.duration && !paused && onScreen && !D.hidden && out - a.currentTime <= FADE / 1000 * RATE + .02) swap();
    // a clip that reached its out point while the next was still loading: loop its animated part instead of holding the still title
    if (a._t && a.currentTime >= a._t[1] + .05) { try { a.currentTime = a._t[0]; } catch (e) {} }
  }
  function setPaused(p) {
    paused = p;
    btn.setAttribute('aria-pressed', p ? 'true' : 'false');
    var L = LBL[lang] || LBL.en;
    btn.setAttribute('aria-label', p ? L[1] : L[0]);
    btn.textContent = p ? '▶' : '❚❚';
    if (p) vids.forEach(function (v) { v.pause(); }); else { var g = vids[cur].play(); if (g && g.catch) g.catch(function () {}); }
    try { localStorage.setItem('bd_tv_paused', p ? '1' : ''); } catch (e) {}
  }
  function stop() {
    var old = D.querySelector('.hero > .tv'); if (old && old !== wrap) old.remove();
    if (!wrap) return;
    clearInterval(timer); clearTimeout(fbT); vids.forEach(function (v) { v.pause(); v.removeAttribute('src'); v.load(); });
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
    // owner 7 Dec: the plain text title is not shown while clips are used. It is hidden at once; if no clip is ready within 6 s
    // (slow or failed network) the text comes back, so the hero is never left without a title
    h1.classList.add('tv-on');
    var started = false; clearTimeout(fbT); fbT = setTimeout(function () { if (wrap && !started) h1.classList.remove('tv-on'); }, 6000);
    vids[0].addEventListener('seeked', function first() {
      vids[0].removeEventListener('seeked', first);
      if (!wrap) return;
      started = true; clearTimeout(fbT); h1.classList.add('tv-on');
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
    // re-fit whenever the title box changes size (late CSS, font swap, language change)
    var t = D.getElementById('h1'); if (t && 'ResizeObserver' in W) new ResizeObserver(function () { place(); }).observe(t);
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', init); else init();
})();
