/* BIG DOGMA logo motion: background scenes drawn from the REAL vector mark (brand/mark.svg), so logo fidelity is exact by construction.
   window.BDScene.init(canvas, markPathData, {scene, W, H, T}) ; BDScene.draw(t) with t in seconds. Everything is periodic in T, so the film loops
   seamlessly (no crossfade needed, no jump at the loop point). Deterministic (seeded), so a re-render gives identical frames.
   Look rules (from the 5 Dec 2026 audit): brand palette only (gold, warm white, near-black); calm, low contrast in the centre-left where
   the page headline sits; no flashes (peak luminance change < 8 % per frame); no particles leaving the frame in a burst; one slow idea per film. */
(function () {
  var TAU = Math.PI * 2;
  function rng(seed) { var s = seed >>> 0; return function () { s = (s + 0x6D2B79F5) >>> 0; var t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  var S = {};
  S.init = function (cv, d, o) {
    S.o = o; S.W = o.W; S.H = o.H; S.T = o.T; cv.width = S.W; cv.height = S.H; S.c = cv.getContext('2d');
    S.path = new Path2D(d); S.bb = o.bbox;   // [x,y,w,h] of the mark in path units
    S.off = document.createElement('canvas'); S.off.width = S.W; S.off.height = S.H; S.oc = S.off.getContext('2d');
    var r = rng(7), i; S.dust = [];
    for (i = 0; i < (o.scene === 'sheen' ? 50 : 110); i++) S.dust.push({ x: r(), y: r(), z: .25 + r() * .75, ph: r(), v: 1 + (r() < .3 ? 1 : 0), a: r() });
    S.grain = []; for (i = 0; i < 6; i++) { var g = document.createElement('canvas'); g.width = 256; g.height = 256; var gc = g.getContext('2d'), im = gc.createImageData(256, 256), q = rng(100 + i);
      for (var k = 0; k < im.data.length; k += 4) { var v = 128 + (q() - .5) * 90; im.data[k] = im.data[k + 1] = im.data[k + 2] = v; im.data[k + 3] = 255; } gc.putImageData(im, 0, 0); S.grain.push(g); }
  };
  // place the mark: width fraction, centre fraction
  function place(c, wf, cx, cy) {
    var b = S.bb, k = S.W * wf / b[2]; c.setTransform(k, 0, 0, k, S.W * cx - (b[0] + b[2] / 2) * k, S.H * cy - (b[1] + b[3] / 2) * k); return k;
  }
  function bg(c, t, pool) {
    var W = S.W, H = S.H; c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.fillStyle = '#07080a'; c.fillRect(0, 0, W, H);
    var br = .5 + .5 * Math.sin(TAU * t / S.T), g = c.createRadialGradient(W * pool[0], H * pool[1], 0, W * pool[0], H * pool[1], W * .7);
    g.addColorStop(0, 'rgba(242,193,78,' + (.07 + .02 * br) + ')'); g.addColorStop(1, 'rgba(242,193,78,0)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  }
  function finish(c, t, f) {   // vignette + film grain (deterministic per frame)
    var W = S.W, H = S.H; c.setTransform(1, 0, 0, 1, 0, 0);
    var v = c.createRadialGradient(W / 2, H / 2, H * .35, W / 2, H / 2, W * .75); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.62)'); c.fillStyle = v; c.fillRect(0, 0, W, H);
    c.globalAlpha = .045; c.globalCompositeOperation = 'overlay'; var gi = f % S.grain.length, ox = (f * 53) % 256, oy = (f * 97) % 256;
    for (var x = -ox; x < W; x += 256) for (var y = -oy; y < H; y += 256) c.drawImage(S.grain[gi], x, y);
    c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
  }
  // ---------------------------------------------------------------- PROJECTOR: the studio's own metaphor. A beam through dust lights the mark.
  function projector(t, f) {
    var c = S.c, W = S.W, H = S.H, T = S.T, ph = TAU * t / T, mx = .64, my = .52, wf = .40;
    bg(c, t, [mx, my]);
    // beam: from a point above-left, off frame, widening toward the mark; slow breathing, no flicker
    var sx = -.08 * W, sy = -.22 * H, ax = mx * W, ay = my * H, ang = Math.atan2(ay - sy, ax - sx), len = Math.hypot(ax - sx, ay - sy) * 1.25, half = .20 + .012 * Math.sin(ph);
    c.save(); c.translate(sx, sy); c.rotate(ang); c.globalCompositeOperation = 'lighter';
    var gb = c.createLinearGradient(0, 0, len, 0); gb.addColorStop(0, 'rgba(255,226,160,0)'); gb.addColorStop(.35, 'rgba(255,221,150,.04)'); gb.addColorStop(.8, 'rgba(242,193,78,.06)'); gb.addColorStop(1, 'rgba(242,193,78,.02)');
    c.fillStyle = gb; c.beginPath(); c.moveTo(0, 0); c.lineTo(len, -len * half); c.lineTo(len, len * half); c.closePath(); c.fill(); c.restore();
    // the mark, dark bronze always legible, then lit by a drifting pool of light that stays on it
    place(c, wf, mx, my); c.globalCompositeOperation = 'source-over'; c.fillStyle = c.strokeStyle = '#3d3015'; c.lineJoin = 'round'; c.lineWidth = S.bb[2] * .0032; c.fill(S.path, 'evenodd'); c.stroke(S.path);
    var oc = S.oc; oc.setTransform(1, 0, 0, 1, 0, 0); oc.globalCompositeOperation = 'source-over'; oc.clearRect(0, 0, W, H);
    var k = place(oc, wf, mx, my); oc.fillStyle = oc.strokeStyle = '#f2c14e'; oc.lineJoin = 'round'; oc.lineWidth = S.bb[2] * .0032; oc.fill(S.path, 'evenodd'); oc.stroke(S.path); oc.setTransform(1, 0, 0, 1, 0, 0); oc.globalCompositeOperation = 'destination-in';
    var px = W * (mx + .10 * Math.sin(ph)), py = H * (my + .05 * Math.sin(2 * ph + 1)), pg = oc.createRadialGradient(px, py, 0, px, py, W * .30);
    pg.addColorStop(0, 'rgba(255,255,255,.8)'); pg.addColorStop(.5, 'rgba(255,255,255,.5)'); pg.addColorStop(1, 'rgba(255,255,255,.22)'); oc.fillStyle = pg; oc.fillRect(0, 0, W, H);
    c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'lighter'; c.globalAlpha = 1; c.drawImage(S.off, 0, 0);
    // dust: only visible where the beam is, seamless loop (vertical drift wraps once per T)
    var ca = Math.cos(ang), sa = Math.sin(ang);
    S.dust.forEach(function (p) {
      var x = (p.x + .012 * p.z * Math.sin(ph + p.ph * TAU)) * W, y = (((p.y + (t / T) * p.v * .22 * p.z) % 1) + 1) % 1 * H;
      var dx = x - sx, dy = y - sy, u = dx * ca + dy * sa, w = -dx * sa + dy * ca, inb = Math.abs(w) < u * half * (.92) && u > 0 ? 1 - Math.abs(w) / (u * half) : 0;
      var a = .7 * inb * (.25 + .75 * Math.min(1, u / len)) * (.35 + .65 * (.5 + .5 * Math.sin(TAU * (t / T * 2 + p.ph)))) * (.35 + .65 * p.a);
      if (a < .02) return; var r = (1 + 3.2 * (1 - p.z)) * (W / 1280), gg = c.createRadialGradient(x, y, 0, x, y, r * 2.2);
      gg.addColorStop(0, 'rgba(255,232,180,' + (a * .85) + ')'); gg.addColorStop(1, 'rgba(255,232,180,0)'); c.fillStyle = gg; c.beginPath(); c.arc(x, y, r * 2.2, 0, TAU); c.fill();
    });
    finish(c, t, f);
  }
  // ---------------------------------------------------------------- SHEEN: a struck gold plaque on black, one slow specular pass, floor reflection
  function sheen(t, f) {
    var c = S.c, W = S.W, H = S.H, T = S.T, ph = TAU * t / T, mx = .62, my = .44, wf = .44;
    bg(c, t, [mx, my]);
    var k = place(c, wf, mx, my);
    // reflection on a dark glossy floor (mirrored, faded)
    c.save(); c.setTransform(k, 0, 0, -k, W * mx - (S.bb[0] + S.bb[2] / 2) * k, H * my + (S.bb[1] + S.bb[3] / 2) * k + (S.bb[3] * k) + H * .035); c.fillStyle = 'rgba(242,193,78,.22)'; c.fill(S.path, 'evenodd'); c.restore();
    var fg = c.createLinearGradient(0, H * (my + .26), 0, H * (my + .50)); fg.addColorStop(0, 'rgba(7,8,10,0)'); fg.addColorStop(.55, 'rgba(7,8,10,.92)'); fg.addColorStop(1, '#07080a'); c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = fg; c.fillRect(0, H * (my + .22), W, H);
    // plaque: deboss (dark offset), base brushed-gold gradient, light edge
    place(c, wf, mx, my); var e = 2.2 / k;
    c.save(); c.translate(e, e); c.fillStyle = 'rgba(0,0,0,.65)'; c.fill(S.path, 'evenodd'); c.restore();
    var b = S.bb, gy = c.createLinearGradient(0, b[1], 0, b[1] + b[3]); gy.addColorStop(0, '#d9ac43'); gy.addColorStop(.5, '#f2c14e'); gy.addColorStop(1, '#a8802a'); c.fillStyle = gy; c.fill(S.path, 'evenodd');
    c.save(); c.translate(-e * .7, -e * .7); c.globalCompositeOperation = 'lighter'; c.fillStyle = 'rgba(255,236,190,.08)'; c.fill(S.path, 'evenodd'); c.restore();
    // one specular band sweeps through once per loop, clipped to the mark only
    var oc = S.oc; oc.setTransform(1, 0, 0, 1, 0, 0); oc.globalCompositeOperation = 'source-over'; oc.clearRect(0, 0, W, H); place(oc, wf, mx, my); oc.fillStyle = '#fff'; oc.fill(S.path, 'evenodd');
    oc.setTransform(1, 0, 0, 1, 0, 0); oc.globalCompositeOperation = 'source-in';
    var u = ((t / T) * 1.5 - .25), cx = W * (mx - .5 * wf + u * wf * 1.2), bw = W * .11, gs = oc.createLinearGradient(cx - bw, 0, cx + bw, 0);
    gs.addColorStop(0, 'rgba(255,214,130,0)'); gs.addColorStop(.5, 'rgba(255,226,150,.55)'); gs.addColorStop(1, 'rgba(255,214,130,0)');
    oc.save(); oc.translate(W * mx, H * my); oc.rotate(-.35); oc.translate(-W * mx, -H * my); oc.fillStyle = gs; oc.fillRect(-W, -H, W * 3, H * 3); oc.restore();
    c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'lighter'; c.drawImage(S.off, 0, 0); c.globalCompositeOperation = 'source-over';
    // a few quiet motes
    S.dust.forEach(function (p) { var x = (p.x + .02 * Math.sin(ph + p.ph * TAU)) * W, y = (((p.y + (t / T) * .06 * p.z) % 1) + 1) % 1 * H, a = (.10 + .12 * Math.sin(TAU * (t / T + p.ph))) * p.z;
      if (a > .01) { c.fillStyle = 'rgba(255,232,180,' + a + ')'; c.beginPath(); c.arc(x, y, 1.1 * p.z * (W / 1280), 0, TAU); c.fill(); } });
    finish(c, t, f);
  }
  S.draw = function (t, f) { (S.o.scene === 'sheen' ? sheen : projector)(t, f || 0); };
  window.BDScene = S;
})();
