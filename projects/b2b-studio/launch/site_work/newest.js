/* Newest films first in every gallery category, and the newest film's poster on each category chip (owner, 5 Dec 2026).
   films/added.json = {film id: ISO time first published}, kept by films_added.py on the server (cron, every 15 min), so a film added
   by any script is picked up on its own. A film not in the list yet counts as the newest. H3 copies (h3_<id>) follow their original. */
(function () {
  const $$ = (s, r) => [...(r || document).querySelectorAll(s)];
  const idOf = li => { const a = li.querySelector('a[data-film]'); return a ? a.dataset.film.replace(/^h3_/, '') : ''; };
  function run(A) {
    const at = id => (A && A[id]) ? Date.parse(A[id]) : 9e15;
    const sortRun = lis => { const p = lis.length && lis[0].parentNode; if (!p) return;
      const anchor = lis[lis.length - 1].nextSibling, s = lis.map((li, k) => [li, at(idOf(li)), k]).sort((x, y) => (y[1] - x[1]) || (x[2] - y[2]));
      s.forEach(([li]) => p.insertBefore(li, anchor)); };
    // top gallery (#grid): one list, chips by data-cat
    const g = document.getElementById('grid'); if (g) sortRun($$(':scope > li.fc', g));
    // industry gallery (#cgrid): heading li.vgh + its cards; sort the cards under each heading
    const cg = document.getElementById('cgrid'); $$('#cgrid .vgall').forEach(x => x.remove());   // applyCf's "All n" rows would split a group
    if (cg) { let run = []; [...cg.children].forEach(li => { if (li.classList.contains('fc')) run.push(li); else { if (run.length) sortRun(run); run = []; } }); if (run.length) sortRun(run); }
    // chip thumbnails: the poster of the newest film in the category
    const thumb = (chip, li) => { const img = li && li.querySelector('img'); if (!img) return; let t = chip.querySelector('img.cth');
      if (!t) { t = document.createElement('img'); t.className = 'cth'; t.alt = ''; t.setAttribute('aria-hidden', 'true'); t.loading = 'lazy'; t.decoding = 'async'; chip.insertBefore(t, chip.firstChild); }
      t.src = img.getAttribute('src'); };
    const newest = lis => lis.filter(li => !li.classList.contains('h3')).sort((x, y) => at(idOf(y)) - at(idOf(x)))[0];
    if (g) $$('.chip[data-f]').forEach(c => { const f = c.dataset.f; thumb(c, newest($$(':scope > li.fc', g).filter(li => f === 'all' || li.dataset.cat === f))); });
    if (cg) $$('.chip[data-c]').forEach(c => { const f = c.dataset.c; thumb(c, newest($$(':scope > li.fc', cg).filter(li => f === 'all' || li.dataset.c === f))); });
    if (window.BD_applyCf) window.BD_applyCf();
    const fp = document.querySelector('.chip[data-f][aria-pressed="true"]'); if (fp && fp.dataset.f !== 'all') fp.click();
  }
  const st = document.createElement('style');
  st.textContent = '.chip:has(.cth){display:inline-flex;align-items:center;gap:7px;padding-left:5px}.chip .cth{width:30px;height:30px;flex:none;border-radius:50%;object-fit:cover;margin:-4px 0;border:1px solid rgba(255,255,255,.35)}.chip .cth+span{margin:0}';
  document.head.appendChild(st);
  fetch('films/added.json', { cache: 'no-cache' }).then(r => r.ok ? r.json() : {}).catch(() => ({})).then(run);
})();
