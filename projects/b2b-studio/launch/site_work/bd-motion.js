/* BIG DOGMA motion module, PROTOTYPE (owner 5 Dec 2026: "greatly upgrade the visual looks ... filled with animations and motion").
   Plan: docs/PROPOSAL_visual_motion_2026-12-05.md. One file for the studio site and the company pitch pages; loaded only on the prototype
   pages (bigdogma.tech/motion.html and <token>/motion.html) until the owner approves. GSAP 3.13 (core, ScrollTrigger, Flip, SplitText)
   self-hosted on bigdogma.tech/vendor/gsap/ (the pitch pages only allow scripts from bigdogma.tech).
   Rules: films first (nothing moves over a playing film), only transform/opacity, prefers-reduced-motion = no motion at all,
   Save-Data / slow connections = no hover previews. */
(function () {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var V = 'https://bigdogma.tech/vendor/gsap/3.13.0/', LIBS = ['gsap.min.js', 'ScrollTrigger.min.js', 'Flip.min.js', 'SplitText.min.js'];
  var conn = navigator.connection || {}, LITE = conn.saveData || /(^|-)2g|3g/.test(conn.effectiveType || '');
  var FINE = matchMedia('(hover: hover) and (pointer: fine)').matches;
  var PITCH = !!document.getElementById('fg') || !!document.getElementById('splash');
  function load(i) { if (i >= LIBS.length) return start(); var s = document.createElement('script'); s.src = V + LIBS[i]; s.onload = function () { load(i + 1); }; document.head.appendChild(s); }
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var css = document.createElement('style');
  css.textContent = [
    '.bdm-rail{position:fixed;left:0;top:0;height:3px;width:100%;transform-origin:0 50%;transform:scaleX(0);background:linear-gradient(90deg,#f2c14e,#ff8a3d);z-index:2147483100;pointer-events:none}',
    '.bdm-line{display:block;overflow:hidden}.bdm-w{display:inline-block;will-change:transform}',
    '.fc .im{transform-style:preserve-3d}.fc a{display:block}.bdm-tilt{transition:transform .25s ease-out;will-change:transform}',
    '.bdm-sheen{position:absolute;inset:0;pointer-events:none;background:radial-gradient(circle at var(--mx,50%) var(--my,50%),rgba(255,255,255,.16),transparent 55%);opacity:0;transition:opacity .3s;z-index:2}',
    '.fc:hover .bdm-sheen{opacity:1}',
    '.bdm-prev{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:1;opacity:0;transition:opacity .35s}.bdm-prev.on{opacity:1}',
    '.plan.hot,.sl .plan.hot{box-shadow:0 0 0 1px rgba(242,193,78,.55),0 0 34px rgba(242,193,78,.18);animation:bdmGlow 3.2s ease-in-out infinite}',
    '@keyframes bdmGlow{50%{box-shadow:0 0 0 1px rgba(242,193,78,.9),0 0 54px rgba(242,193,78,.32)}}',
    '.bdm-bar{position:fixed;left:50%;bottom:calc(16px + env(safe-area-inset-bottom));transform:translate(-50%,140%);z-index:2147482980;display:flex;gap:14px;align-items:center;',
    'background:rgba(20,20,24,.92);backdrop-filter:blur(10px);border:1px solid rgba(242,193,78,.45);border-radius:999px;padding:8px 8px 8px 20px;color:#f4f2ec;',
    'font:600 14px/1.2 Manrope,Inter,system-ui,sans-serif;box-shadow:0 12px 34px rgba(0,0,0,.5);transition:transform .45s cubic-bezier(.2,.8,.2,1);max-width:calc(100vw - 120px)}',
    '.bdm-bar.on{transform:translate(-50%,0)}.bdm-bar a{background:#f2c14e;color:#141414;border-radius:999px;padding:10px 16px;font-weight:800;text-decoration:none;white-space:nowrap}',
    '.bdm-bar span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}@media(max-width:560px){.bdm-bar span{display:none}.bdm-bar{padding:6px}}',
    '.bdm-sweep{position:relative}.bdm-sweep:after{content:"";position:absolute;inset:0;background:linear-gradient(100deg,transparent 30%,rgba(255,236,190,.55) 50%,transparent 70%);',
    'background-size:250% 100%;background-position:120% 0;mix-blend-mode:overlay;pointer-events:none;animation:bdmSweep 1.6s 1.1s ease-out forwards}',
    '@keyframes bdmSweep{to{background-position:-120% 0}}'
  ].join('');
  document.head.appendChild(css);

  function start() {
    var g = window.gsap; if (!g) return; g.registerPlugin(ScrollTrigger, Flip, SplitText);
    var E = 'expo.out';
    // progress rail (P6 / both sites)
    var rail = document.createElement('div'); rail.className = 'bdm-rail'; document.body.appendChild(rail);
    g.to(rail, { scaleX: 1, ease: 'none', scrollTrigger: { start: 0, end: 'max', scrub: 0.3 } });

    // headings: words rise out of a mask as they enter (S1 / S7)
    $$('h1, .sh, .sph').forEach(function (h) {
      if (h.closest('#lb, dialog, .bdm-skip')) return;
      var st = new SplitText(h, { type: 'lines,words', linesClass: 'bdm-line', wordsClass: 'bdm-w' });
      var first = h.tagName === 'H1' || h.classList.contains('sph');
      g.from(st.words, { yPercent: 110, opacity: 0, duration: first ? 1.1 : 0.9, ease: E, stagger: first ? 0.06 : 0.025, delay: first ? 0.2 : 0,
        scrollTrigger: first ? null : { trigger: h, start: 'top 88%', once: true } });
    });
    // company name on the pitch splash: light sweep after it assembles (P1)
    var sph = document.querySelector('.sph'); if (sph) sph.classList.add('bdm-sweep');

    // cinematic hero: the content dollies back as you scroll away (S1)
    var hero = document.querySelector('header.hero');
    if (hero) {
      var w = hero.querySelector('.wrap');
      g.to(w, { yPercent: -18, scale: 0.94, opacity: 0.15, ease: 'none', scrollTrigger: { trigger: hero, start: 'top top', end: 'bottom top', scrub: 0.4 } });
      var bgv = hero.querySelector('video'); if (bgv) g.to(bgv, { scale: 1.12, ease: 'none', scrollTrigger: { trigger: hero, start: 'top top', end: 'bottom top', scrub: 0.4 } });
    }

    // sections: blocks rise in sequence as they enter
    $$('.sp, .stat, .tier, .plan, .faq details, .fmt, .chips, .cmp').forEach(function (el) {
      if (el.closest('#lb, dialog')) return;
      g.from(el, { y: 34, opacity: 0, duration: 0.8, ease: 'power3.out', scrollTrigger: { trigger: el, start: 'top 92%', once: true } });
    });
    // offer ladder: cards rise one by one, prices count up (P4)
    $$('.plans, .sl .lad, #offer').forEach(function (box) {
      var cards = $$('.plan', box); if (!cards.length) return;
      g.from(cards, { y: 60, opacity: 0, rotateX: 8, duration: 0.9, ease: E, stagger: 0.09, scrollTrigger: { trigger: box, start: 'top 80%', once: true } });
      cards.forEach(function (c) {
        var a = c.querySelector('.amt'); if (!a) return;
        ScrollTrigger.create({ trigger: c, start: 'top 85%', once: true, onEnter: function () {
          var txt = a.textContent, m = txt.match(/\d[\d.,\s]*\d|\d/); if (!m) return; var n = parseInt(m[0].replace(/[^\d]/g, ''), 10); if (!n) return; var o = { v: 0 };
          g.to(o, { v: n, duration: 1.2, ease: 'power2.out', onUpdate: function () { a.textContent = txt.replace(m[0], Math.round(o.v).toLocaleString('de-DE')); },
            onComplete: function () { a.textContent = txt; } }); } });
      });
    });

    // living gallery: tilt + sheen + hover preview (S3)
    function cards() { return $$('#grid .fc, #cgrid .fc, #fg .fc, #more .fc, #bdg .fc'); }
    function decorate(li) {
      if (li.dataset.bdm) return; li.dataset.bdm = 1; var im = li.querySelector('.im'); if (!im) return;
      if (getComputedStyle(im).position === 'static') im.style.position = 'relative';
      var sh = document.createElement('span'); sh.className = 'bdm-sheen'; im.appendChild(sh);
      if (!FINE) return;
      li.classList.add('bdm-tilt'); var timer = 0, pv = null;
      li.addEventListener('pointermove', function (e) { var r = li.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
        li.style.transform = 'perspective(900px) rotateY(' + ((x - .5) * 7).toFixed(2) + 'deg) rotateX(' + ((.5 - y) * 6).toFixed(2) + 'deg) translateZ(0)';
        im.style.setProperty('--mx', (x * 100) + '%'); im.style.setProperty('--my', (y * 100) + '%'); });
      li.addEventListener('pointerleave', function () { li.style.transform = ''; clearTimeout(timer); if (pv) { pv.remove(); pv = null; } });
      if (LITE) return;
      li.addEventListener('pointerenter', function () {
        var a = li.querySelector('a'); var src = a && (a.dataset.play || a.getAttribute('href')); if (!src || !/\.mp4/.test(src)) return;
        timer = setTimeout(function () { if (document.body.classList.contains('lb-open')) return;
          pv = document.createElement('video'); pv.className = 'bdm-prev'; pv.muted = true; pv.loop = true; pv.playsInline = true; pv.preload = 'auto';
          pv.src = src + (src.indexOf('#') < 0 ? '#t=3' : ''); im.appendChild(pv);
          pv.addEventListener('playing', function () { pv && pv.classList.add('on'); }, { once: true }); var p = pv.play(); if (p && p.catch) p.catch(function () {}); }, 380);
      });
    }
    cards().forEach(decorate);
    new MutationObserver(function () { cards().forEach(decorate); }).observe(document.body, { childList: true, subtree: true });

    // filters: cards glide to their new places instead of jumping (FLIP)
    var state = null;
    document.addEventListener('click', function (e) { var c = e.target.closest('.chip, .chips button, .cchips button'); if (!c) return; state = Flip.getState(cards()); }, true);
    document.addEventListener('click', function (e) { var c = e.target.closest('.chip, .chips button, .cchips button'); if (!c || !state) return;
      var s = state; state = null; requestAnimationFrame(function () { Flip.from(s, { duration: 0.6, ease: 'power3.inOut', absolute: false, scale: true,
        onEnter: function (els) { return g.fromTo(els, { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.5 }); },
        onLeave: function (els) { return g.to(els, { opacity: 0, scale: 0.9, duration: 0.3 }); } }); }); });

    // pitch pages: sticky decision bar between the films and the offer (P5)
    if (PITCH && document.getElementById('offer')) {
      var L = (document.documentElement.lang || 'en').slice(0, 2), T = { en: ['Your films, ready in 7–10 days', 'Configure'], mk: ['Вашите филмови, готови за 7–10 дена', 'Конфигурирај'],
        sr: ['Vaši filmovi, gotovi za 7–10 dana', 'Konfiguriši'], sq: ['Filmat tuaj, gati në 7–10 ditë', 'Konfiguro'], sl: ['Vaši filmi, pripravljeni v 7–10 dneh', 'Sestavi'],
        zh: ['您的影片，7–10 天交付', '立即配置'] }[L] || ['Your films, ready in 7–10 days', 'Configure'];
      var bar = document.createElement('div'); bar.className = 'bdm-bar'; bar.innerHTML = '<span></span><a href="#offer"></a>';
      bar.querySelector('span').textContent = T[0]; bar.querySelector('a').textContent = T[1]; document.body.appendChild(bar);
      var films = document.getElementById('films') || document.getElementById('fg'), offer = document.getElementById('offer'), past = false, atOffer = false;
      var upd = function () { bar.classList.toggle('on', past && !atOffer && !document.body.classList.contains('lb-open')); };
      ScrollTrigger.create({ trigger: films, start: 'bottom 70%', onEnter: function () { past = true; upd(); }, onLeaveBack: function () { past = false; upd(); } });
      ScrollTrigger.create({ trigger: offer, start: 'top 85%', end: 'bottom 15%', onToggle: function (s) { atOffer = s.isActive; upd(); } });
      new MutationObserver(upd).observe(document.body, { attributes: true, attributeFilter: ['class'] });
    }
    ScrollTrigger.refresh();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { load(0); }); else load(0);
})();
