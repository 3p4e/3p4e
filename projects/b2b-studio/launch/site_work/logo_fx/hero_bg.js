// Page background: the AI logo films in random order, all the time, in a fixed layer behind the whole page (owner, 2026-11-26: "BD logo
// videos rotating at random all the time in the background, even when you scroll").
// 2026-11-27 (owner: "poor resolution and takes time to load"): desktop plays sharper 720p copies (media/lite/intro, 1280x704), phones and
// slow connections 480p copies (media/lite480/intro). Every next film is downloaded completely (fetch -> blob) while the current one plays,
// and the switch happens only once it is in memory, so a slow server never shows a frozen or buffering frame: until the next film is
// ready the current one simply loops. Paused while the tab is hidden. Reduced motion / Save-Data: the poster image only.
(function () {
  var box = document.getElementById('bdbg') || document.querySelector('.hero'), D = window.DOGMA_HERO; if (!box || !D) return;
  var first = box.querySelector('video'); if (!first) return;
  var C = navigator.connection || {};
  if ((window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) || C.saveData) { first.removeAttribute('autoplay'); first.pause(); return; }
  var LOW = Math.min(screen.width, screen.height) < 600 || innerWidth < 760 || /(^|-)2g|3g/.test(C.effectiveType || '') || (C.downlink && C.downlink < 1.5);
  var vs = [first, first.cloneNode(false)], cur = 0, all = [], curSrc = null, next = null, busy = false;
  vs[1].innerHTML = ''; first.parentNode.insertBefore(vs[1], first.nextSibling);
  vs.forEach(function (v) { if (v !== first) v.removeAttribute('loop'); v.removeAttribute('autoplay'); v.removeAttribute('src'); v.muted = true; v.playsInline = true; v.preload = 'auto'; v.style.transition = 'opacity 1s'; });
  vs[1].style.opacity = 0; first.style.opacity = 1;   // the first video shows its poster until the first film is in memory
  function shuffle(a) { a = a.slice(); for (var k = a.length - 1; k > 0; k--) { var j = Math.floor(Math.random() * (k + 1)), t = a[k]; a[k] = a[j]; a[j] = t; } return a; }
  function variant(src) { return LOW ? src.replace('/lite/intro/', '/lite480/intro/') : src; }
  function play(v) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
  // 15 Dec 2026 (owner correction): NOT a random draw every time. Build the full list of all BD logo
  // background videos, make four separately-shuffled playlists of it, play them one after another in
  // repeat (reshuffled again each time the fourth playlist finishes, so no two cycles feel the same).
  var PL = [], pi = 0, qi = 0, lastDrawn = null;
  function buildPL() {
    PL = [0, 1, 2, 3].map(function () { return shuffle(all); });
    PL.forEach(function (pl, i) { if (i > 0 && pl[0] === PL[i - 1][PL[i - 1].length - 1] && pl.length > 1) pl.push(pl.shift()); });
    if (lastDrawn && PL[0][0] === lastDrawn && PL[0].length > 1) PL[0].push(PL[0].shift());
  }
  function draw() {
    if (!PL.length) buildPL();
    if (qi >= PL[pi].length) { qi = 0; pi = (pi + 1) % PL.length; if (pi === 0) buildPL(); }
    lastDrawn = PL[pi][qi];
    return PL[pi][qi++];
  }
  function setSrc(v, url) { if (v._blob && v._blob !== url) URL.revokeObjectURL(v._blob); v._blob = url; v.src = url; v.load(); }
  // download the next film completely, then put it in the idle video; tries another film if one fails
  function prefetch(tries) {
    if (!all.length || next) return; if (document.body.classList.contains('lb-open')) { setTimeout(function () { prefetch(tries); }, 3000); return; } tries = tries || 0; var src = draw(), want = variant(src);
    fetch(want, { mode: 'cors', credentials: 'omit' }).then(function (r) { if (!r.ok) throw r.status; return r.blob(); }).then(function (b) {
      var url = URL.createObjectURL(b), nv = vs[1 - cur];
      nv.addEventListener('canplaythrough', function ok() { nv.removeEventListener('canplaythrough', ok); next = src; if (!curSrc) swap(); }, { once: true });
      setSrc(nv, url);
    }).catch(function () { if (want !== src && tries < 2) { LOW = false; } if (tries < 4) setTimeout(function () { prefetch(tries + 1); }, 800); });
  }
  function swap() {   // the next film is in memory: start it and crossfade
    if (busy || !next || (document.hidden||document.body.classList.contains("lb-open"))) return; busy = true;
    var nv = vs[1 - cur], ov = vs[cur];
    function go() { nv.removeEventListener('playing', go); nv.style.opacity = 1; ov.style.opacity = 0; cur = 1 - cur; curSrc = next; next = null; busy = false;
      // owner 15 Dec: never cut a film short — the outgoing video keeps playing to its final frame
      if (ov.duration && isFinite(ov.duration)) { var left = (ov.duration - ov.currentTime) * 1000; setTimeout(function () { ov.pause(); }, Math.max(0, left)); }
      else { ov.pause(); }
      setTimeout(function () { prefetch(); }, 950); }
    nv.addEventListener('playing', go); nv.currentTime = 0; play(nv);
  }
  vs.forEach(function (v) {
    v.addEventListener('timeupdate', function () { if (v === vs[cur] && v.duration && v.duration - v.currentTime < 1.0 && next) swap(); });
    v.addEventListener('ended', function () { if (v !== vs[cur]) return; if (next) swap(); else if (!document.hidden && !document.body.classList.contains('lb-open')) { v.currentTime = 0; play(v); } });   // not ready yet: loop
  });
  function vis() {
    if (document.hidden || document.body.classList.contains('lb-open')) { vs.forEach(function (v) { v.pause(); }); return; }
    if (curSrc) { busy = false; play(vs[cur]); if (next) swap(); }
  }
  document.addEventListener('visibilitychange', vis);
  window.addEventListener('bd-film-open', vis);
  window.addEventListener('bd-film-closed', vis);
  // 5 Dec 2026 (NIM audit, docs/AUDIT_BD_MOTION_2026-12-05.md): the 32 random logo showpieces are retired as page backgrounds (25 of 32 graded F: they are made
  // to be watched, not to sit behind text). One calm, seamless 12 s loop replaces them: the real vector mark lit by a projector beam (graded A). The page's own
  // list is only used to find the media folder, so the same file works on the studio site (relative URLs) and on the pitch pages (absolute URLs).
  function start() {
    if (start.done) return; start.done = true; if (!(D.intro || []).length) return;
    var u = D.intro[0].replace(/[^\/]+$/, 'bd_projector.mp4?v=bd5'); first.loop = true; first.muted = true;
    fetch(variant(u), { mode: 'cors', credentials: 'omit' }).then(function (r) { if (!r.ok) throw r.status; return r.blob(); }).then(function (b) { setSrc(first, URL.createObjectURL(b)); curSrc = u; if (!document.hidden && !document.body.classList.contains('lb-open')) play(first); }).catch(function () {});
  }
  // 6 Dec 2026 (owner: "include all videos that you created for the BD background rotation"): the BD films rotate behind
  // the whole page again, using the prefetch/crossfade player above. 720p on desktop, 480p on phones and slow links. Any failure falls back
  // to the calm projector loop.
  // 15 Dec 2026 (owner): retire both encodings of the marked Star Destroyer shipyard scene from every rotation.
  var BD6 = ["apprentice", "arcane", "aurora2", "blades2", "bloom", "circuit", "comic", "crop", "demonic", "domino", "elven2", "emerald", "felmagic", "gold", "holo", "iceage", "lava2", "mud", "nazca", "neon", "origami", "roots", "sand", "supernova2", "thorns", "thunder", "underwater", "vines", "vitraj", "wand1", "wand2",
    // 6 Dec evening batch (owner: "go with all of them"): 25 more BD worlds, every clip opens and closes on the BD mark (it may transform mid-shot)
    "apprentice3", "arcane3", "aurora3", "circuit3", "crop3", "domino3", "emerald3", "fleetjungle3", "fleetsea3", "forge3", "hedge3", "holo3", "holo5",
    "iceage3", "iceage5", "mud4", "nazca3", "neon3", "origami4", "roots3", "sand3", "sand5", "thorns3", "vitraj3", "vitraj5",
    "intro/byzantine_mosaic", "intro/chalkboard", "intro/constellation", "intro/crop_circle", "intro/dominoes", "intro/embroidery", "intro/fireworks", "intro/gold_cast", "intro/ice_carve", "intro/lanterns", "intro/laser_show", "intro/laser_steel", "intro/light_painting", "intro/lightning", "intro/neon_street", "intro/origami", "intro/pyrography", "intro/smoke_reveal", "intro/snow_reveal", "intro/tattoo_needle", "intro/truck_tracks",
    // 15 Dec 2026 (owner: "Deploy them in the studio webpage rotation"): the six BD Fantasy Worlds films join the rotation
    "caldera", "geode", "hoard", "orrery", "rainforest", "triad"], BASE = (document.currentScript && document.currentScript.src || '').replace(/logo_fx\/[^\/]*$/, '') + 'media/bdbg/';
  var vOld = variant; variant = function (src) { return src.indexOf('/bdbg/') > -1 ? (LOW ? src.replace('/bdbg/720/', '/bdbg/480/') : src) : vOld(src); };
  function start6() {
    if (start6.done) return; start6.done = true; if (!BASE || !BD6.length || !document.querySelector('meta[name="bd3-v"]')) return start();   // v3 pages only until the owner moves v3 live
    // owner 6 Dec: only BD logo films in the rotation, all of them: the BD films (bdbg), the AI intro films (intro/) and the coded logo effects (bd/)
  all = BD6.map(function (n) { return n.indexOf('/') > -1 ? BASE.replace(/bdbg\/$/, '') + n + '.mp4?v=bd7' : BASE + '720/bd_' + n + '.mp4?v=bd7'; }); first.loop = false; prefetch();
  }
  if (window.BDBG_WAIT) window.BDBG_START = start6; else start6();   // company pages start it when their splash ends
})();
