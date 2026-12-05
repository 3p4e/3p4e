/* "Projection Booth" for the company pitch pages, PROTOTYPE (owner 5 Dec 2026; same direction as bigdogma.tech/v2.html, following the
   frontend-design skill: one signature moment, everything else quiet). Loaded only on <token>/booth.html until approved.
   The one moment: the splash becomes a production slate made for this company: PROD {company} / DIR BIG DOGMA / SCENE 1 / TAKE 1,
   the clapper claps, then the page plays. The room: fine film grain, a warm projector beam following the cursor, letterbox on the hero,
   the company's films printed on a film strip. Fonts and scripts come from bigdogma.tech (the page's CSP allows only that origin). */
(function () {
  var RM = matchMedia('(prefers-reduced-motion: reduce)').matches, FINE = matchMedia('(hover: hover) and (pointer: fine)').matches;
  var B = 'https://bigdogma.tech/', L = (document.documentElement.lang || 'en').slice(0, 2);
  var lk = document.createElement('link'); lk.rel = 'stylesheet'; lk.href = B + 'fonts/cormorant.css'; document.head.appendChild(lk);
  var T = { en: ['Prod.', 'Director', 'Scene', 'Take', 'Roll', 'Date'], mk: ['Прод.', 'Режија', 'Сцена', 'Дубл', 'Ролна', 'Датум'], sr: ['Prod.', 'Režija', 'Scena', 'Klapa', 'Rolna', 'Datum'],
    sq: ['Prod.', 'Regjia', 'Skena', 'Marrja', 'Bobina', 'Data'], sl: ['Prod.', 'Režija', 'Prizor', 'Posnetek', 'Kolut', 'Datum'], zh: ['出品', '导演', '场', '镜次', '胶卷', '日期'] }[L] ||
    ['Prod.', 'Director', 'Scene', 'Take', 'Roll', 'Date'];
  var css = document.createElement('style');
  css.textContent = [
    ':root{--blk:#050505;--slv:#E8E3D6;--amb:#F2C14E;--hal:#B8321F;--base:#3A3631}',
    'h1,.sh,.sph{font-family:Cormorant,Georgia,serif!important;font-weight:500!important;letter-spacing:-.015em}h1{font-size:clamp(48px,8vw,128px)!important;line-height:.9!important}.sh{font-size:clamp(36px,5vw,76px)!important;line-height:.95!important}',
    '#bdgr{position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:2147483000;opacity:.055;mix-blend-mode:screen}',
    '#bdbm{position:fixed;left:0;top:0;width:900px;height:900px;margin:-450px 0 0 -450px;pointer-events:none;z-index:2147482999;border-radius:50%;background:radial-gradient(circle,rgba(242,193,78,.12),rgba(242,193,78,.04) 30%,transparent 62%);mix-blend-mode:screen;opacity:0;transition:opacity .6s}',
    /* the slate */
    '#splash .sp-in .for,#splash .sp-in .pts,#splash .sp-in .sph{display:none}',
    '.bdsl{width:min(560px,88vw);margin:0 auto 26px;font:400 12px/1 Russo,monospace;color:#e8e3d6;text-align:left;filter:drop-shadow(0 24px 40px rgba(0,0,0,.6))}',
    '.bdsl .top{height:46px;transform-origin:0 100%;transform:rotate(-17deg);background:repeating-linear-gradient(135deg,#e8e3d6 0 26px,#141414 26px 52px);border-radius:3px 3px 0 0;transition:transform .32s cubic-bezier(.6,0,.9,.3)}',
    '.bdsl.clap .top{transform:rotate(0)}',
    '.bdsl .bar{height:16px;background:repeating-linear-gradient(135deg,#141414 0 26px,#e8e3d6 26px 52px);margin-top:3px}',
    '.bdsl .body{background:#141414;border:2px solid #e8e3d6;border-top:0;display:grid;grid-template-columns:1fr 1fr 1fr}',
    '.bdsl .c{border-top:1px solid rgba(232,227,214,.45);border-left:1px solid rgba(232,227,214,.45);padding:9px 12px}.bdsl .c:nth-child(3n+1){border-left:0}',
    '.bdsl .c i{display:block;font-style:normal;opacity:.55;font-size:10px;margin-bottom:7px}.bdsl .c b{font-weight:400;font-size:15px}',
    '.bdsl .prod{grid-column:1/-1;border-top:0}.bdsl .prod b{font:500 clamp(34px,6vw,58px)/1 Cormorant,Georgia,serif;letter-spacing:-.01em}',
    '#splash.bdflash:after{content:"";position:absolute;inset:0;background:#fff;opacity:0;animation:bdfl .35s ease-out}@keyframes bdfl{0%{opacity:.35}100%{opacity:0}}',
    /* letterbox on the hero */
    'header.hero{position:relative}header.hero:before,header.hero:after{content:"";position:absolute;left:0;right:0;height:var(--bdlb,0px);background:#000;z-index:3;pointer-events:none;transition:height 1.1s cubic-bezier(.65,0,.35,1)}header.hero:before{top:0}header.hero:after{bottom:0}',
    /* films printed on a strip */
    '#fg .fc{background:var(--base);padding:26px 12px 14px;border-radius:0!important;position:relative}#fg .fc:before{content:"";position:absolute;left:0;right:0;top:7px;height:14px;background:radial-gradient(ellipse 5px 4px at 11px 7px,#050505 98%,transparent) 0 0/22px 14px repeat-x}',
    '#fg .fc .im{border-radius:0!important}#fg .fc .tx b{font:italic 500 24px/1.05 Cormorant,Georgia,serif}',
    '@media (prefers-reduced-motion:reduce){.bdsl .top{transform:none;transition:none}}'
  ].join('');
  document.head.appendChild(css);
  function name() { var s = document.querySelector('#splash .sph'); return s ? s.textContent.trim() : ''; }
  function slate() {
    var sp = document.querySelector('#splash .sp-in'); if (!sp) return;
    var d = new Date(), date = String(d.getDate()).padStart(2, '0') + '.' + String(d.getMonth() + 1).padStart(2, '0') + '.' + d.getFullYear();
    var el = document.createElement('div'); el.className = 'bdsl'; el.setAttribute('aria-hidden', 'true');
    el.innerHTML = '<div class="top"></div><div class="bar"></div><div class="body"><div class="c prod"><i></i><b></b></div><div class="c"><i></i><b>BIG DOGMA</b></div><div class="c"><i></i><b>1</b></div><div class="c"><i></i><b>1</b></div><div class="c"><i></i><b>A-001</b></div><div class="c"><i></i><b></b></div><div class="c"><i>fps</i><b>24</b></div></div>';
    var cs = el.querySelectorAll('.c');
    cs[0].querySelector('i').textContent = T[0]; cs[0].querySelector('b').textContent = name();
    cs[1].querySelector('i').textContent = T[1]; cs[2].querySelector('i').textContent = T[2]; cs[3].querySelector('i').textContent = T[3];
    cs[4].querySelector('i').textContent = T[4]; cs[5].querySelector('i').textContent = T[5]; cs[5].querySelector('b').textContent = date;
    sp.insertBefore(el, sp.firstChild);
    if (RM) { el.classList.add('clap'); return; }
    setTimeout(function () { el.classList.add('clap'); var s = document.getElementById('splash'); setTimeout(function () { s && s.classList.add('bdflash'); }, 300); }, 1100);
  }
  function room() {
    var gc = document.createElement('canvas'); gc.id = 'bdgr'; gc.setAttribute('aria-hidden', 'true'); document.body.appendChild(gc);
    var gx = gc.getContext('2d'), FR = [], fi = 0;
    (function mk() { var w = Math.ceil(innerWidth / 2), h = Math.ceil(innerHeight / 2); gc.width = w; gc.height = h;
      for (var k = 0; k < 4; k++) { var dd = gx.createImageData(w, h); for (var i = 0; i < dd.data.length; i += 4) { var v = Math.random() * 255 | 0; dd.data[i] = dd.data[i + 1] = dd.data[i + 2] = v; dd.data[i + 3] = 255; } FR.push(dd); }
      gx.putImageData(FR[0], 0, 0); })();
    if (!RM) setInterval(function () { fi = (fi + 1) % 4; gx.putImageData(FR[fi], 0, 0); }, 83);
    if (FINE && !RM) {
      var bm = document.createElement('div'); bm.id = 'bdbm'; document.body.appendChild(bm); var tx = 0, ty = 0, x = 0, y = 0;
      addEventListener('pointermove', function (e) { tx = e.clientX; ty = e.clientY; bm.style.opacity = 1; });
      (function f() { x += (tx - x) * .09; y += (ty - y) * .09; bm.style.transform = 'translate(' + x + 'px,' + y + 'px)'; requestAnimationFrame(f); })();
    }
    // letterbox: 2.39 while the hero fills the screen, opening as the page scrolls on
    var hero = document.querySelector('header.hero'); if (hero && !RM) {
      var set = function () { var r = hero.getBoundingClientRect(), lb = innerWidth > innerHeight ? Math.max(0, (r.height - r.width / 2.39) / 2) : 0; hero.style.setProperty('--bdlb', (scrollY < r.height * .35 ? lb : 0) + 'px'); };
      addEventListener('scroll', set, { passive: true }); addEventListener('resize', set); setTimeout(set, 50);
    }
  }
  function go() { slate(); room(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
})();
