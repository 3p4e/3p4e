/* BIG DOGMA showreel v2 (owner 2026-11-28): one player rotating over every non-branded studio film (industry films + sector and
   timelapse demos; BD logo films stay in their own gallery). Random first film per visit, auto-advance, prev / next, title + industry tag,
   muted autoplay with a sound toggle. Only the current film streams; the next one is preloaded only by poster + metadata.
   Paused off-screen; no autoplay under prefers-reduced-motion or Save-Data (poster + play button instead).
   Non-Macedonian visitors get /films/<lang>/<id>.mp4 (localized music + end card) when it exists, otherwise the default file.
   Data: window.BD_SHOWREEL = [{id, src, poster, cat}] (gen_site.py); strings from window.BD_I18N[lang][<id>.t / cc.<cat>]. */
(function () {
  const box = document.getElementById('sreel'), list = window.BD_SHOWREEL || [];
  if (!box || !list.length) return;
  const v = box.querySelector('video'), ttl = box.querySelector('.sr-t'), tag = box.querySelector('.sr-c'), snd = box.querySelector('.sr-snd'),
        prev = box.querySelector('.sr-prev'), next = box.querySelector('.sr-next'), play = box.querySelector('.sr-play'), cnt = box.querySelector('.sr-n');
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches, SAVE = !!(navigator.connection && navigator.connection.saveData);
  const LOC = { en: 'en', sr: 'sr', sq: 'sq', sl: 'sl', zh: 'zh', hr: 'sr', bg: 'en' };   // site language -> localized film folder
  const order = list.map((_, i) => i); for (let i = order.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [order[i], order[j]] = [order[j], order[i]]; }
  let pos = 0, visible = false, started = !(RM || SAVE), pre = null;
  const lang = () => (document.documentElement.lang || 'mk').slice(0, 2);
  const tx = k => { const D = window.BD_I18N || {}; return (D[lang()] && D[lang()][k]) || (D.en && D.en[k]) || ''; };
  function srcOf(f) { const l = LOC[lang()]; return l ? f.src.replace(/\/films\/([^/?]+\.mp4)/, '/films/' + l + '/$1') : f.src; }
  function label() { const f = list[order[pos]]; ttl.textContent = tx(f.id + '.t'); tag.textContent = tx('cc.' + f.cat) || tx('cat.' + f.cat); cnt.textContent = (pos + 1) + ' / ' + list.length; }
  function load(autoplay) {
    const f = list[order[pos]], loc = srcOf(f);
    v.poster = f.poster; label();
    const go = s => { if (window.BDV) BDV.attach(v, s, autoplay); else { v.src = s; if (autoplay) v.play().catch(() => {}); } };
    if (loc !== f.src) {   // localized file may not exist yet: fall back to the default one
      v.addEventListener('error', function fb() { v.removeEventListener('error', fb); if ((v.currentSrc || '').indexOf('/films/' + LOC[lang()] + '/') > 0) go(f.src); });
    }
    go(loc);
    // light preload of the next film: poster only (no video bytes until it is its turn)
    const n = list[order[(pos + 1) % list.length]]; pre = new Image(); pre.src = n.poster;
  }
  function step(d) { pos = (pos + d + list.length) % list.length; load(started && visible); }
  v.muted = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.preload = 'none';
  v.addEventListener('ended', () => step(1));
  prev.addEventListener('click', () => { started = true; play.hidden = true; step(-1); });
  next.addEventListener('click', () => { started = true; play.hidden = true; step(1); });
  play.addEventListener('click', () => { started = true; play.hidden = true; v.play().catch(() => {}); });
  play.hidden = started;
  snd.addEventListener('click', () => { v.muted = !v.muted; snd.setAttribute('aria-pressed', v.muted ? 'false' : 'true'); snd.classList.toggle('on', !v.muted); if (!v.muted) { started = true; play.hidden = true; v.play().catch(() => {}); } });
  new IntersectionObserver(es => es.forEach(e => {
    visible = e.isIntersecting;
    if (!visible) v.pause(); else if (started) { if (!v.currentSrc) load(true); else v.play().catch(() => {}); }
  }), { threshold: 0.35 }).observe(box);
  document.addEventListener('visibilitychange', () => { if (document.hidden) v.pause(); });
  new MutationObserver(label).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
  // first paint: poster + labels only; the video starts when the player scrolls into view
  const f0 = list[order[0]]; v.poster = f0.poster; label();
})();
