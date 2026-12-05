/* "More from the studio" on every pitch page (owner, 5 Dec 2026). Served as pitch.bigdogma.tech/_bdstudio/more.js.
   Fills <section id="more" data-lang data-cats> with (1) the studio films of the page's sector(s) and (2) every other studio film, by
   industry with chips and "show more", newest first. Data: _bdstudio/catalog_<lang>.json (studio_catalog.py, cron), films and posters
   stream from bigdogma.tech. Films already on the page are left out. The page's own lightbox plays them (delegated [data-play] click). */
(function () {
  var sec = document.getElementById('more'); if (!sec) return;
  var lg = sec.dataset.lang || 'en', want = (sec.dataset.cats || '').split(',').filter(Boolean);
  var T = {
    en: { mine: 'From your sector', all: 'All studio films', a: 'All', more: 'Show more', none: '' },
    mk: { mine: 'Од вашиот сектор', all: 'Сите филмови на студиото', a: 'Сите', more: 'Прикажи повеќе' },
    sr: { mine: 'Iz vašeg sektora', all: 'Svi filmovi studija', a: 'Svi', more: 'Prikaži još' },
    hr: { mine: 'Iz vašeg sektora', all: 'Svi filmovi studija', a: 'Svi', more: 'Prikaži još' },
    sl: { mine: 'Iz vašega sektorja', all: 'Vsi filmi studia', a: 'Vsi', more: 'Prikaži več' },
    sq: { mine: 'Nga sektori juaj', all: 'Të gjithë filmat e studios', a: 'Të gjitha', more: 'Shfaq më shumë' },
    bg: { mine: 'От вашия сектор', all: 'Всички филми на студиото', a: 'Всички', more: 'Покажи още' },
    zh: { mine: '您所在行业的影片', all: '工作室全部影片', a: '全部', more: '显示更多' }
  }[lg] || null; if (!T) T = { mine: 'From your sector', all: 'All studio films', a: 'All', more: 'Show more' };
  // films already on this page: <name>_film(_9x16).mp4, studio links films/<id>.mp4
  var have = {};
  [].forEach.call(document.querySelectorAll('[data-play]'), function (a) {
    var b = (a.dataset.play || '').split('?')[0].split('/').pop().replace(/\.mp4$/, '').replace(/_9x16$/, '').replace(/_film$/, '');
    have[b] = 1; have['con_' + b] = 1; have['sec_' + b.replace(/^sec_/, '')] = 1;
  });
  var esc = function (s) { return String(s || '').replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var card = function (f) {
    return '<li class="fc"><a href="' + esc(f.src) + '" data-play="' + esc(f.src) + '" data-t="' + esc(f.t) + '" data-p="' + esc(f.p) + '"><span class="im"><img src="' + esc(f.p) +
      '" alt="" loading="lazy" decoding="async"><span class="ct">' + esc(f.ty || 'AI') + '</span><span class="pl"></span>' + (f.du ? '<span class="du">' + esc(f.du) + '</span>' : '') +
      '</span><span class="tx"><b>' + esc(f.t) + '</b><span>' + esc(f.l) + '</span></span></a></li>';
  };
  var step = matchMedia('(max-width:700px)').matches ? 6 : 12;
  fetch('/_bdstudio/catalog_' + lg + '.json', { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (C) {
    if (!C) return;
    var F = C.films.filter(function (f) { return !have[f.id]; });
    var mine = F.filter(function (f) { return f.c.some(function (c) { return want.indexOf(c) >= 0; }); });
    var box = sec.querySelector('.mr-sec');
    if (box && mine.length) box.innerHTML = '<h3 class="mr-h">' + esc(T.mine) + ' <b>' + mine.length + '</b></h3><ul class="grid">' + mine.map(card).join('') + '</ul>';
    var rest = F.filter(function (f) { return mine.indexOf(f) < 0; }), cats = C.cats.filter(function (c) { return rest.some(function (f) { return f.c[0] === c.k; }); });
    var all = sec.querySelector('.mr-all'); if (!all || !rest.length) return;
    all.innerHTML = '<h3 class="mr-h">' + esc(T.all) + ' <b>' + rest.length + '</b></h3><div class="chips" role="group"><button type="button" data-k="all" aria-pressed="true">' + esc(T.a) + ' ' + rest.length + '</button>' +
      cats.map(function (c) { var n = rest.filter(function (f) { return f.c[0] === c.k; }).length; return '<button type="button" data-k="' + esc(c.k) + '" aria-pressed="false">' + esc(c.t) + ' ' + n + '</button>'; }).join('') +
      '</div><ul class="grid">' + rest.map(function (f) { return card(f).replace('<li class="fc">', '<li class="fc" data-k="' + esc(f.c[0]) + '">'); }).join('') + '</ul><p class="mr-mo"><button type="button" class="btn b">' + esc(T.more) + ' <b></b></button></p>';
    var k = 'all', lim = step, mo = all.querySelector('.mr-mo');
    var apply = function () { var n = 0, t = 0; [].forEach.call(all.querySelectorAll('.grid li'), function (li) { var ok = k === 'all' || li.dataset.k === k; if (ok) t++; var sh = ok && n < lim; if (sh) n++; li.hidden = !sh; });
      mo.hidden = t <= lim; mo.querySelector('b').textContent = '(' + Math.max(0, t - lim) + ')'; };
    [].forEach.call(all.querySelectorAll('.chips button'), function (b) { b.onclick = function () { k = b.dataset.k; lim = step; [].forEach.call(all.querySelectorAll('.chips button'), function (y) { y.setAttribute('aria-pressed', String(y === b)); }); apply(); }; });
    mo.querySelector('button').onclick = function () { lim += step * 2; apply(); };
    apply();
  }).catch(function () {});
  var st = document.createElement('style');
  st.textContent = '#more .mr-h{margin:34px 0 14px;font-size:20px}#more .mr-h b{opacity:.55;font-weight:700;margin-left:4px}#more .chips{margin:0 0 18px}#more .mr-mo{text-align:center;margin-top:22px}' +
    '#more .mr-cta{margin-top:40px;text-align:center}#more .im{position:relative}#more .du{position:absolute;right:8px;bottom:8px;background:rgba(0,0,0,.65);color:#fff;font:700 12px/1 monospace;padding:4px 6px;border-radius:6px}' +
    '.nav .links a.studio{color:var(--ac,#f5c242)}';
  document.head.appendChild(st);
})();
