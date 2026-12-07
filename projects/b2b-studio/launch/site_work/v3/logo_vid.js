/* Header BD mark as a never-ending chain of style morphs (owner, 6 Dec).
   Each clip morphs the mark from style A to style B (Ming keyframes, LTX first/last-frame render), so the next clip is always
   picked among the clips that START with the style the previous one ENDED with: the joins are seamless.
   The real mark comes back every few clips ("somewhere in between ... the real BD logo we have").
   Static SVG stays when motion is reduced, on save-data, or if video fails. */
(function () {
  'use strict';
  var D = document, W = window;
  var box = D.querySelector('.brand .lfx'); if (!box) return;
  if (W.matchMedia && W.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  if (navigator.connection && navigator.connection.saveData) return;
  // clips that passed QC (6 Dec): style -> styles it can morph into. Missing pairs were rejected (shape drift) or not rendered.
  var E = {"real":["aurora","circuit","cosmic","emerald","hellfire","ice","neon","plasma","thunder"],"aurora":["real","circuit","cosmic","emerald","hellfire","ice","lava","neon","plasma","thunder"],"circuit":["real","aurora","cosmic","emerald","hellfire","ice","lava","neon","plasma","thunder"],"cosmic":["real","aurora","circuit","ice","lava","neon","plasma","thunder"],"emerald":["real","aurora","circuit","hellfire","ice","lava","neon","plasma","thunder"],"hellfire":["real","aurora","circuit","cosmic","emerald","ice","lava","neon","plasma","thunder"],"ice":["real","aurora","circuit","cosmic","emerald","hellfire","lava","neon","plasma","thunder"],"lava":["real","aurora","circuit","cosmic","emerald","hellfire","ice","neon","plasma","thunder"],"neon":["real","aurora","circuit","cosmic","emerald","hellfire","ice","lava","plasma","thunder"],"plasma":["real","aurora","circuit","cosmic","emerald","hellfire","ice","lava","neon","thunder"],"thunder":["real","aurora","circuit","cosmic","emerald","hellfire","ice"]};
  var BASE = (D.querySelector('meta[name="bd-logo-base"]') || { content: '/v3/media/logo/' }).content;
  var V = (D.querySelector('meta[name="bd3-v"]') || { content: '1' }).content;
  var host = box;
  var vids = [0, 1].map(function () {
    var v = D.createElement('video'); v.muted = true; v.defaultMuted = true; v.playsInline = true; v.preload = 'auto';
    v.setAttribute('muted', ''); v.setAttribute('playsinline', ''); v.setAttribute('aria-hidden', 'true'); v.className = 'lv';
    host.appendChild(v); return v;
  });
  var cur = 0, at = 'real', prev = null, sinceReal = 0, failed = 0, started = false;
  function pick() {
    var to;
    if (at !== 'real' && sinceReal >= 4 + Math.floor(Math.random() * 3) && E[at].indexOf('real') > -1) to = 'real';        // back to the real mark every 5-7 clips
    else {
      var c = E[at].filter(function (s) { return s !== prev && (s !== 'real' || sinceReal >= 3); });
      if (!c.length) c = E[at];
      to = c[Math.floor(Math.random() * c.length)];
    }
    return to;
  }
  function src(a, b) { return BASE + 'lg_' + a + '__' + b + '.mp4?v=' + V; }
  var nextTo = null;
  function queue() { nextTo = pick(); var n = vids[1 - cur]; n.src = src(at, nextTo); n.load(); }
  function step() {
    var n = vids[1 - cur], o = vids[cur];
    prev = at; at = nextTo; sinceReal = at === 'real' ? 0 : sinceReal + 1;
    var p = n.play(); if (p && p.catch) p.catch(fail);
    n.classList.add('on'); o.classList.remove('on'); cur = 1 - cur;
    if (!started) { started = true; box.classList.add('live'); }
    queue();
  }
  function fail() { if (++failed > 3) { vids.forEach(function (v) { v.remove(); }); box.classList.remove('live'); } }
  vids.forEach(function (v) {
    v.addEventListener('ended', function () { if (v === vids[cur]) step(); });
    v.addEventListener('error', function () { fail(); if (v === vids[1 - cur]) queue(); });
  });
  // pause when the tab is hidden (no decode work in the background)
  D.addEventListener('visibilitychange', function () { var v = vids[cur]; if (D.hidden) v.pause(); else if (started) v.play().catch(function () {}); });
  nextTo = pick(); vids[1 - cur].src = src(at, nextTo); vids[1 - cur].load();
  vids[1 - cur].addEventListener('canplay', function first() { vids[1 - cur].removeEventListener('canplay', first); if (!started) step(); });
})();
