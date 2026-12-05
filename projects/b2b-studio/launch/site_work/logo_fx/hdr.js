// Header logo "Gilded Sheen" (v5, 5 Dec 2026). Replaces the v4 player of 52 random AI/canvas effects, which the NIM audit retired (docs/AUDIT_BD_MOTION_2026-12-05.md).
// Why this shape: the slot is ~52 x 32 px for the mark and ~48 x 38 px for the stacked wordmark. At that size only silhouette, one colour and one
// movement can read. So: the REAL vector mark in brand gold (never an AI redraw) + ONE slow specular sheen that travels through the mark and on
// through the BIG DOGMA wordmark, then rests. No random effect, no colour changes, no particles, no transitions (owner rule 5 Dec).
// Rhythm: load wipe (0.9 s) -> sheen -> rest ~7 s -> sheen ... Hover or keyboard focus on the logo triggers one extra sheen. Drawing happens only
// while the sheen moves; at rest the canvas is static (no rAF, no battery cost). Reduced motion / Save-Data: static gold mark, nothing moves.
// Needs only window.DOGMA_MARKBOLD ({viewBox, d}) from logo_fx/mark_bold_data.js (the brand's small-size mark; falls back to DOGMA_FXMARK). Mounts in '.brand .lfx-in'; the wordmark layer is added to '.brand .bdlk' if present.
(function () {
  var el = document.querySelector('.brand .lfx-in'); if (!el) return;
  // pitch pages only load the hairline mark: fetch the bold one from the same folder as this script, then start
  var CS = document.currentScript && document.currentScript.src;
  if (window.DOGMA_MARKBOLD || !CS) return init(window.DOGMA_MARKBOLD || window.DOGMA_FXMARK);
  var sc = document.createElement('script'); sc.src = CS.replace(/hdr\.js.*$/, 'mark_bold_data.js?v=bd5');
  sc.onload = function () { init(window.DOGMA_MARKBOLD || window.DOGMA_FXMARK); }; sc.onerror = function () { init(window.DOGMA_FXMARK); }; document.head.appendChild(sc);
function init(M) { if (!M) return;
  var NS = 'http://www.w3.org/2000/svg', reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches, save = navigator.connection && navigator.connection.saveData;
  var cv = document.createElement('canvas'); cv.setAttribute('aria-hidden', 'true'); cv.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;display:block;pointer-events:none';
  el.appendChild(cv); var c = cv.getContext('2d'), off = document.createElement('canvas'), oc = off.getContext('2d'), P = new Path2D(M.d), VB = M.viewBox;
  var box = { x: 0, y: 0, w: 0, h: 0, k: 1 }, dpr = 1, band = -1, wipe = 1, busy = false, timer = 0;
  function layout() {   // mark rect inside the canvas: the same 52 x 32 slot the static logo uses, contained, centred
    dpr = Math.min(window.devicePixelRatio || 1, 2); var W = el.clientWidth, H = el.clientHeight; if (!W || !H) return false;
    cv.width = off.width = Math.round(W * dpr); cv.height = off.height = Math.round(H * dpr);
    var par = el.parentElement, sw = par.clientWidth - 16, sh = par.clientHeight - 12, k = Math.min(sw / VB[2], sh / VB[3]) * dpr;
    box = { k: k, x: (W * dpr - VB[2] * k) / 2, y: (H * dpr - VB[3] * k) / 2, w: VB[2] * k, h: VB[3] * k }; return true;
  }
  function draw() {   // band: sheen centre in canvas px (-1 = none); wipe: 0..1 reveal from the left
    var W = cv.width, H = cv.height; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, W, H); if (wipe <= 0) return;
    c.save(); if (wipe < 1) { c.beginPath(); c.rect(0, 0, box.x + box.w * wipe, H); c.clip(); }
    c.setTransform(box.k, 0, 0, box.k, box.x - VB[0] * box.k, box.y - VB[1] * box.k);
    var g = c.createLinearGradient(0, VB[1], 0, VB[1] + VB[3]); g.addColorStop(0, '#e2b449'); g.addColorStop(.55, '#d3a23a'); g.addColorStop(1, '#a98128');
    c.shadowColor = 'rgba(242,193,78,.18)'; c.shadowBlur = 2.5 * dpr; c.fillStyle = g; c.fill(P); c.shadowBlur = 0;
    c.restore();
    if (band >= 0) {   // the sheen, clipped to the strokes by the mark itself
      oc.setTransform(1, 0, 0, 1, 0, 0); oc.globalCompositeOperation = 'source-over'; oc.clearRect(0, 0, W, H);
      oc.setTransform(box.k, 0, 0, box.k, box.x - VB[0] * box.k, box.y - VB[1] * box.k); oc.fillStyle = '#fff'; oc.fill(P);
      oc.setTransform(1, 0, 0, 1, 0, 0); oc.globalCompositeOperation = 'source-in'; var bw = 11 * dpr, gs = oc.createLinearGradient(band - bw, 0, band + bw, 0);
      gs.addColorStop(0, 'rgba(255,236,190,0)'); gs.addColorStop(.5, 'rgba(255,222,140,.5)'); gs.addColorStop(1, 'rgba(255,236,190,0)');
      oc.translate(W / 2, H / 2); oc.rotate(-.35); oc.translate(-W / 2, -H / 2); oc.fillStyle = gs; oc.fillRect(-W, -H, W * 3, H * 3);
      c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'lighter'; c.drawImage(off, 0, 0); c.globalCompositeOperation = 'source-over';
    }
  }
  // ---- wordmark layer: a gradient band clipped to the wordmark's own outlines (SVG clipPath of clones keeps each path's transform)
  var lk = document.querySelector('.brand .bdlk'), gr = null, lkW = 0, lkX = 0;
  if (lk && !lk.querySelector('#bdsh')) {
    var defs = document.createElementNS(NS, 'defs'), lg = document.createElementNS(NS, 'linearGradient'), cp = document.createElementNS(NS, 'clipPath'), rc = document.createElementNS(NS, 'rect');
    lg.setAttribute('id', 'bdsh'); lg.setAttribute('gradientUnits', 'userSpaceOnUse'); lg.setAttribute('gradientTransform', 'rotate(-20 500 396)'); lg.setAttribute('x1', '-9000'); lg.setAttribute('x2', '-8700'); lg.setAttribute('y1', '0'); lg.setAttribute('y2', '0');
    [[0, 'rgba(242,193,78,0)'], [.5, 'rgba(242,193,78,.95)'], [1, 'rgba(242,193,78,0)']].forEach(function (s) { var st = document.createElementNS(NS, 'stop'); st.setAttribute('offset', s[0]); st.setAttribute('stop-color', s[1]); lg.appendChild(st); });
    cp.setAttribute('id', 'bdcl'); [].slice.call(lk.querySelectorAll('path')).forEach(function (p) { cp.appendChild(p.cloneNode(false)); });
    rc.setAttribute('x', '-200'); rc.setAttribute('y', '-200'); rc.setAttribute('width', '1400'); rc.setAttribute('height', '1200'); rc.setAttribute('fill', 'url(#bdsh)'); rc.setAttribute('clip-path', 'url(#bdcl)');
    defs.appendChild(lg); defs.appendChild(cp); lk.insertBefore(defs, lk.firstChild); lk.appendChild(rc); gr = lg;
  }
  function setText(g) {   // g = sheen centre in px from the left edge of the mark slot; the wordmark follows the mark
    if (!gr) return; var r = lk.getBoundingClientRect(), r0 = el.parentElement.getBoundingClientRect(), u = (g / dpr - (r.left - r0.left)) * (1000 / r.width);
    gr.setAttribute('x1', u - 150); gr.setAttribute('x2', u + 150);
  }
  function span() { var r = lk ? lk.getBoundingClientRect() : null, r0 = el.parentElement.getBoundingClientRect(); return ((r ? r.right : r0.right) - r0.left + 24) * dpr; }
  function ease(x) { return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; }
  function run(dur, first) {
    if (busy) return; busy = true; var t0 = performance.now(), W0 = span();
    (function f(now) {
      var q = Math.min(1, (now - t0) / (first ? dur + 900 : dur));
      if (first) { wipe = Math.min(1, q * (dur + 900) / 900); var s = Math.max(0, (q * (dur + 900) - 700) / dur); band = s > 0 ? -20 * dpr + ease(s) * W0 : -1; q = s; }
      else { band = -20 * dpr + ease(q) * W0; }
      draw(); setText(band >= 0 ? band : -9999);
      if (q < 1 || (first && wipe < 1)) requestAnimationFrame(f); else { band = -1; wipe = 1; draw(); setText(-9999); busy = false; }
    })(t0);
  }
  function loop() { timer = setTimeout(function () { if (!document.hidden && !document.body.classList.contains('lb-open')) run(1700); loop(); }, 8500 + Math.random() * 2500); }
  function start() {
    if (!layout()) return requestAnimationFrame(start);
    if (reduce || save) { wipe = 1; band = -1; draw(); return; }
    wipe = 0; draw(); run(1700, true); loop();
    var b = el.closest('.brand'); if (b) ['pointerenter', 'focus'].forEach(function (e) { b.addEventListener(e, function () { run(1300); }); });
    if (window.ResizeObserver) new ResizeObserver(function () { if (!busy && layout()) draw(); }).observe(el);
  }
  start();
}
})();
