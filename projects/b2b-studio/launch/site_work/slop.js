/* Film window link to Slop Hunt (owner 2026-11-29). The films on the main site have their AI mistakes fixed; the game with the
   original versions lives on slophunt.html (hunt.js): easy 1 %, medium 2 %, hard 3 % off one order. */
(function () {
  var S = { en: ['Slop Hunt: find the AI mistakes in the original of this film, win up to 3 % off', 'Play'],
    mk: ['Лов на грешки: најдете ги АИ грешките во оригиналот на овој филм, освојте до 3 % попуст', 'Играј'],
    sr: ['Lov na greške: pronađite AI greške u originalu ovog filma, osvojite do 3 % popusta', 'Igraj'],
    hr: ['Lov na greške: pronađite AI greške u izvorniku ovog filma, osvojite do 3 % popusta', 'Igraj'],
    sl: ['Lov na napake: najdite napake AI v izvirniku tega filma, osvojite do 3 % popusta', 'Igraj'],
    sq: ['Gjueti gabimesh: gjeni gabimet e AI në origjinalin e këtij filmi, fitoni deri në 3 % zbritje', 'Luaj'],
    bg: ['Лов на грешки: открийте грешките на ИИ в оригинала на този филм, спечелете до 3 % отстъпка', 'Играй'],
    zh: ['找瑕疵：在本片原始版本中找出 AI 瑕疵，赢取最高 3 % 优惠', '开始'] };
  var films = null, film = null;
  function L() { var l = document.documentElement.lang; return S[l] ? l : 'en'; }
  var box = document.createElement('div'); box.className = 'slop'; box.hidden = true;
  var tx = document.createElement('span'), a = document.createElement('a'); tx.className = 'sl-tx'; a.className = 'sl-btn';
  box.appendChild(tx); box.appendChild(a);
  var lb = document.getElementById('lb'); if (lb) { var ai = lb.querySelector('.ai'); (ai ? ai.parentNode : lb.querySelector('.in')).insertBefore(box, ai || null); }
  function paint() {
    if (!film || !films || !films[film]) { box.hidden = true; return; }
    tx.textContent = S[L()][0]; a.textContent = S[L()][1]; a.href = 'slophunt.html?film=' + encodeURIComponent(film) + '&lang=' + L(); box.hidden = false;
  }
  function load() {
    if (films) return Promise.resolve();
    return fetch('/api/offer/slop/hunt', { credentials: 'same-origin' }).then(function (r) { return r.json(); })
      .then(function (j) { films = {}; (j.films || []).forEach(function (f) { films[f.film] = 1; }); }).catch(function () { films = {}; });
  }
  window.addEventListener('bd-film-open', function (e) {
    film = e.detail.id; box.hidden = true; load().then(paint);
  });
  window.addEventListener('bd-film-closed', function () { film = null; box.hidden = true; });
  new MutationObserver(function () { if (!box.hidden) paint(); }).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });

  // Header account chip (owner 2026-11-29: no visible log-in on the site): "Log in" or "My account · −N %" (best unused Slop Hunt find)
  var AC = { en: ['Log in', 'My account'], mk: ['Најава', 'Мој профил'], sr: ['Prijava', 'Moj nalog'], hr: ['Prijava', 'Moj račun'], sl: ['Prijava', 'Moj račun'],
    sq: ['Hyr', 'Llogaria ime'], bg: ['Вход', 'Моят профил'], zh: ['登录', '我的账户'] }, me = null;
  var chip = document.createElement('a'); chip.className = 'acct-chip';
  function paintChip() {
    var t = AC[L()] || AC.en; chip.href = 'account.html?lang=' + L(); chip.textContent = me && me.email ? t[1] + (me.credit_pct ? ' · −' + me.credit_pct + ' %' : '') : t[0];
    chip.classList.toggle('has', !!(me && me.credit_pct));
    chipM.href = chip.href; chipM.textContent = chip.textContent;
  }
  var navLang = document.querySelector('.nav .lang'); if (navLang) navLang.parentNode.insertBefore(chip, navLang);
  var chipM = document.createElement('a'); chipM.className = 'acct-chip-m';   // the same link inside the mobile menu (the header one is hidden there)
  var menu = document.getElementById('menu'); if (menu) menu.insertBefore(chipM, menu.querySelector('.mcta'));
  function loadMe() { fetch('/api/offer/acct/me', { credentials: 'same-origin' }).then(function (r) { return r.json(); }).then(function (j) { me = j; paintChip(); }).catch(function () { paintChip(); }); }
  paintChip(); loadMe(); window.addEventListener('focus', loadMe); window.addEventListener('bd-acct', loadMe);
  new MutationObserver(paintChip).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
})();
