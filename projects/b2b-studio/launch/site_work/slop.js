/* BIG DOGMA "find the slop" (owner 2026-11-29). In the film window of a film that still has a known AI mistake:
   chip "Find the slop n/N" + button "Slop here". The visitor pauses on the mistake and marks it; the offer service checks the
   moment against its private answer key (nothing about the answers is in this page). Each find = 1 % off one order
   (one slop discount per order, extra finds roll over). An account is needed: e-mail + password, HttpOnly session cookie. */
(function () {
  var API = '/api/offer';
  var S = {
    en: { acc: 'My account', chip: 'Find the slop {n}/{N}', btn: 'Slop here', hint: 'Spot an AI mistake? Pause on it and press "Slop here". Each find = 1 % off one order.',
      hit: 'Found! 1 % off your next order.', miss: 'Not there. {k} tries left today for this film.', limit: 'No tries left for this film today.', all: 'All found in this film. Thank you!',
      title: 'Log in to collect your find', reg: 'Create account', log: 'Log in', email: 'E-mail', pw: 'Password (at least 10 characters)', go: 'Continue', cancel: 'Cancel',
      consent: 'I agree that my e-mail and my finds are stored for this account.', priv: 'Privacy', out: 'Log out', have: 'Unused finds: {u} (1 % off your next order)',
      e_exists: 'This e-mail already has an account: log in.', e_login: 'Wrong e-mail or password.', e_password: 'Password: at least 10 characters.', e_email: 'Check the e-mail address.',
      e_consent: 'Please tick the box.', e_rate: 'Too many attempts. Try again later.', e_x: 'Something went wrong. Try again.', swap_r: 'No account yet? Create one', swap_l: 'Already have an account? Log in' },
    mk: { acc: 'Мој профил', chip: 'Најди ја грешката {n}/{N}', btn: 'Грешка тука', hint: 'Забележавте АИ грешка? Паузирајте на неа и притиснете „Грешка тука“. Секоја пронајдена = 1 % попуст на една нарачка.',
      hit: 'Пронајдено! 1 % попуст на следната нарачка.', miss: 'Не е тука. Уште {k} обиди денес за овој филм.', limit: 'Нема повеќе обиди за овој филм денес.', all: 'Сите се пронајдени во овој филм. Ви благодариме!',
      title: 'Најавете се за да ја зачувате грешката', reg: 'Отвори профил', log: 'Најава', email: 'Е-пошта', pw: 'Лозинка (најмалку 10 знаци)', go: 'Продолжи', cancel: 'Откажи',
      consent: 'Се согласувам мојата е-пошта и пронајдените грешки да се чуваат за овој профил.', priv: 'Приватност', out: 'Одјава', have: 'Неискористени: {u} (1 % попуст на следната нарачка)',
      e_exists: 'Оваа е-пошта веќе има профил: најавете се.', e_login: 'Погрешна е-пошта или лозинка.', e_password: 'Лозинка: најмалку 10 знаци.', e_email: 'Проверете ја е-поштата.',
      e_consent: 'Ве молиме штиклирајте.', e_rate: 'Премногу обиди. Обидете се подоцна.', e_x: 'Нешто не успеа. Обидете се повторно.', swap_r: 'Немате профил? Отворете', swap_l: 'Веќе имате профил? Најавете се' },
    sr: { acc: 'Moj nalog', chip: 'Pronađi grešku {n}/{N}', btn: 'Greška ovde', hint: 'Primetili ste AI grešku? Pauzirajte na njoj i pritisnite „Greška ovde“. Svaka pronađena = 1 % popusta na jednu porudžbinu.',
      hit: 'Pronađeno! 1 % popusta na sledeću porudžbinu.', miss: 'Nije tu. Još {k} pokušaja danas za ovaj film.', limit: 'Nema više pokušaja za ovaj film danas.', all: 'Sve je pronađeno u ovom filmu. Hvala!',
      title: 'Prijavite se da sačuvate pronađenu grešku', reg: 'Otvori nalog', log: 'Prijava', email: 'E-pošta', pw: 'Lozinka (najmanje 10 znakova)', go: 'Nastavi', cancel: 'Otkaži',
      consent: 'Slažem se da se moja e-pošta i pronađene greške čuvaju za ovaj nalog.', priv: 'Privatnost', out: 'Odjava', have: 'Neiskorišćeno: {u} (1 % popusta na sledeću porudžbinu)',
      e_exists: 'Ova e-pošta već ima nalog: prijavite se.', e_login: 'Pogrešna e-pošta ili lozinka.', e_password: 'Lozinka: najmanje 10 znakova.', e_email: 'Proverite e-poštu.',
      e_consent: 'Molimo označite polje.', e_rate: 'Previše pokušaja. Pokušajte kasnije.', e_x: 'Nešto nije uspelo. Pokušajte ponovo.', swap_r: 'Nemate nalog? Otvorite ga', swap_l: 'Već imate nalog? Prijavite se' },
    hr: { acc: 'Moj račun', chip: 'Pronađi grešku {n}/{N}', btn: 'Greška ovdje', hint: 'Primijetili ste AI grešku? Pauzirajte na njoj i pritisnite „Greška ovdje”. Svaka pronađena = 1 % popusta na jednu narudžbu.',
      hit: 'Pronađeno! 1 % popusta na sljedeću narudžbu.', miss: 'Nije tu. Još {k} pokušaja danas za ovaj film.', limit: 'Nema više pokušaja za ovaj film danas.', all: 'Sve je pronađeno u ovom filmu. Hvala!',
      title: 'Prijavite se da spremite pronađenu grešku', reg: 'Otvori račun', log: 'Prijava', email: 'E-pošta', pw: 'Lozinka (najmanje 10 znakova)', go: 'Nastavi', cancel: 'Odustani',
      consent: 'Slažem se da se moja e-pošta i pronađene greške čuvaju za ovaj račun.', priv: 'Privatnost', out: 'Odjava', have: 'Neiskorišteno: {u} (1 % popusta na sljedeću narudžbu)',
      e_exists: 'Ova e-pošta već ima račun: prijavite se.', e_login: 'Pogrešna e-pošta ili lozinka.', e_password: 'Lozinka: najmanje 10 znakova.', e_email: 'Provjerite e-poštu.',
      e_consent: 'Molimo označite polje.', e_rate: 'Previše pokušaja. Pokušajte kasnije.', e_x: 'Nešto nije uspjelo. Pokušajte ponovno.', swap_r: 'Nemate račun? Otvorite ga', swap_l: 'Već imate račun? Prijavite se' },
    sl: { acc: 'Moj račun', chip: 'Najdi napako {n}/{N}', btn: 'Napaka tukaj', hint: 'Ste opazili napako AI? Ustavite posnetek na njej in pritisnite »Napaka tukaj«. Vsaka najdena = 1 % popusta na eno naročilo.',
      hit: 'Najdeno! 1 % popusta na naslednje naročilo.', miss: 'Ni tukaj. Danes še {k} poskusov za ta film.', limit: 'Za ta film danes ni več poskusov.', all: 'V tem filmu je vse najdeno. Hvala!',
      title: 'Prijavite se, da shranite najdbo', reg: 'Ustvari račun', log: 'Prijava', email: 'E-pošta', pw: 'Geslo (vsaj 10 znakov)', go: 'Naprej', cancel: 'Prekliči',
      consent: 'Strinjam se, da se moj e-naslov in najdbe hranijo za ta račun.', priv: 'Zasebnost', out: 'Odjava', have: 'Neporabljene najdbe: {u} (1 % popusta na naslednje naročilo)',
      e_exists: 'Ta e-naslov že ima račun: prijavite se.', e_login: 'Napačen e-naslov ali geslo.', e_password: 'Geslo: vsaj 10 znakov.', e_email: 'Preverite e-naslov.',
      e_consent: 'Prosimo, označite polje.', e_rate: 'Preveč poskusov. Poskusite pozneje.', e_x: 'Nekaj ni uspelo. Poskusite znova.', swap_r: 'Še nimate računa? Ustvarite ga', swap_l: 'Že imate račun? Prijavite se' },
    sq: { acc: 'Llogaria ime', chip: 'Gjej gabimin {n}/{N}', btn: 'Gabim këtu', hint: 'Vutë re një gabim të AI? Ndaleni videon aty dhe shtypni “Gabim këtu”. Çdo gabim i gjetur = 1 % zbritje në një porosi.',
      hit: 'U gjet! 1 % zbritje në porosinë e radhës.', miss: 'Nuk është aty. Edhe {k} përpjekje sot për këtë film.', limit: 'Nuk ka më përpjekje për këtë film sot.', all: 'U gjetën të gjitha në këtë film. Faleminderit!',
      title: 'Hyni për ta ruajtur gjetjen', reg: 'Krijo llogari', log: 'Hyr', email: 'E-mail', pw: 'Fjalëkalimi (të paktën 10 shenja)', go: 'Vazhdo', cancel: 'Anulo',
      consent: 'Pajtohem që e-maili dhe gjetjet e mia të ruhen për këtë llogari.', priv: 'Privatësia', out: 'Dil', have: 'Gjetje të papërdorura: {u} (1 % zbritje në porosinë e radhës)',
      e_exists: 'Ky e-mail ka tashmë llogari: hyni.', e_login: 'E-mail ose fjalëkalim i gabuar.', e_password: 'Fjalëkalimi: të paktën 10 shenja.', e_email: 'Kontrolloni e-mailin.',
      e_consent: 'Ju lutemi shënoni kutinë.', e_rate: 'Shumë përpjekje. Provoni më vonë.', e_x: 'Diçka nuk shkoi. Provoni përsëri.', swap_r: 'Nuk keni llogari? Krijoni një', swap_l: 'Keni llogari? Hyni' },
    bg: { acc: 'Моят профил', chip: 'Открий грешката {n}/{N}', btn: 'Грешка тук', hint: 'Забелязахте грешка на ИИ? Спрете видеото на нея и натиснете „Грешка тук“. Всяка открита = 1 % отстъпка за една поръчка.',
      hit: 'Открито! 1 % отстъпка за следващата поръчка.', miss: 'Не е тук. Още {k} опита днес за този филм.', limit: 'Няма повече опити за този филм днес.', all: 'Всичко в този филм е открито. Благодарим!',
      title: 'Влезте, за да запазите находката', reg: 'Създай профил', log: 'Вход', email: 'Имейл', pw: 'Парола (поне 10 знака)', go: 'Продължи', cancel: 'Отказ',
      consent: 'Съгласен съм имейлът и находките ми да се съхраняват за този профил.', priv: 'Поверителност', out: 'Изход', have: 'Неизползвани находки: {u} (1 % отстъпка за следващата поръчка)',
      e_exists: 'Този имейл вече има профил: влезте.', e_login: 'Грешен имейл или парола.', e_password: 'Парола: поне 10 знака.', e_email: 'Проверете имейла.',
      e_consent: 'Моля, отметнете полето.', e_rate: 'Твърде много опити. Опитайте по-късно.', e_x: 'Нещо се обърка. Опитайте отново.', swap_r: 'Нямате профил? Създайте', swap_l: 'Имате профил? Влезте' },
    zh: { acc: '我的账户', chip: '找瑕疵 {n}/{N}', btn: '这里有瑕疵', hint: '发现 AI 瑕疵？在该处暂停并点击“这里有瑕疵”。每找到一处 = 一笔订单优惠 1 %。',
      hit: '找到了！下一笔订单优惠 1 %。', miss: '不在这里。本片今天还可尝试 {k} 次。', limit: '本片今天的尝试次数已用完。', all: '本片的瑕疵已全部找到，谢谢！',
      title: '登录以保存您的发现', reg: '注册账户', log: '登录', email: '电子邮箱', pw: '密码（至少 10 个字符）', go: '继续', cancel: '取消',
      consent: '我同意为此账户保存我的邮箱和发现记录。', priv: '隐私', out: '退出登录', have: '未使用的发现：{u}（下一笔订单优惠 1 %）',
      e_exists: '该邮箱已有账户，请登录。', e_login: '邮箱或密码错误。', e_password: '密码至少 10 个字符。', e_email: '请检查邮箱地址。',
      e_consent: '请勾选此项。', e_rate: '尝试次数过多，请稍后再试。', e_x: '出错了，请重试。', swap_r: '还没有账户？立即注册', swap_l: '已有账户？登录' }
  };
  function L() { var l = document.documentElement.lang; return S[l] ? l : 'en'; }
  function t(k, o) { var s = (S[L()][k] != null ? S[L()][k] : S.en[k]); if (s == null) return ''; for (var x in (o || {})) s = s.split('{' + x + '}').join(o[x]); return s; }
  function el(tag, a, kids) { var e = document.createElement(tag); for (var k in (a || {})) { if (k === 'text') e.textContent = a[k]; else if (k.slice(0, 2) === 'on') e.addEventListener(k.slice(2), a[k]); else e.setAttribute(k, a[k]); }
    (kids || []).forEach(function (c) { if (c) e.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); }); return e; }
  function post(p, b) { return fetch(API + p, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(b) })
    .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { j._code = r.status; return j; }); }); }

  var lb = document.getElementById('lb'); if (!lb || !window.fetch) return;
  var box = el('div', { 'class': 'slop', hidden: '' }), chip = el('span', { 'class': 'sl-chip' }), btn = el('button', { type: 'button', 'class': 'sl-btn' }),
      msg = el('p', { 'class': 'sl-msg', role: 'status', 'aria-live': 'polite' }), acct = el('span', { 'class': 'sl-acct' });
  box.appendChild(el('div', { 'class': 'sl-row' }, [chip, btn, acct])); box.appendChild(msg);
  var ai = lb.querySelector('.ai'); (ai ? ai.parentNode : lb.querySelector('.in')).insertBefore(box, ai || null);
  var film = null, video = null, st = null, me = { email: null, unused: 0 }, gen = 0;

  function paint() {
    if (!st || !st.targets) { box.hidden = true; return; }
    box.hidden = false; chip.textContent = t('chip', { n: st.found, N: st.targets });
    btn.textContent = t('btn'); btn.disabled = st.found >= st.targets;
    acct.textContent = ''; if (me.email) { acct.appendChild(el('a', { 'class': 'sl-out', href: 'account.html?lang=' + L(), text: t('acc') })); acct.appendChild(el('button', { type: 'button', 'class': 'sl-out', text: t('out'), onclick: logout })); }
    if (!msg.dataset.k) msg.textContent = st.found >= st.targets ? t('all') : (me.unused ? t('have', { u: me.unused }) : t('hint'));
  }
  function say(k, o) { msg.dataset.k = k; msg.textContent = t(k, o); }
  function refresh() {
    var g = ++gen; if (!film) return;
    Promise.all([fetch(API + '/slop/status?film=' + encodeURIComponent(film), { credentials: 'same-origin' }).then(function (r) { return r.json(); }),
                 fetch(API + '/acct/me', { credentials: 'same-origin' }).then(function (r) { return r.json(); })])
      .then(function (a) { if (g !== gen) return; st = a[0]; me = a[1]; paint(); }).catch(function () { box.hidden = true; });
  }
  window.addEventListener('bd-film-open', function (e) { film = e.detail.id; video = e.detail.video; st = null; delete msg.dataset.k; box.hidden = true; refresh(); });
  window.addEventListener('bd-film-closed', function () { film = null; st = null; box.hidden = true; gen++; });
  new MutationObserver(function () { if (!box.hidden) { delete msg.dataset.k; paint(); } }).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });

  function claim(at) {
    post('/slop/claim', { film: film, t: Math.round(at * 10) / 10 }).then(function (j) {
      if (j._code === 401) return ask(at);
      if (j._code !== 200) return say('e_x');
      st = { targets: j.targets, found: j.found, left: j.left }; delete msg.dataset.k; paint();
      if (j.hit) { me.unused = (me.unused || 0) + 1; say('hit'); window.dispatchEvent(new Event('bd-acct')); }
      else if (j.limit || !j.left) say('limit'); else say('miss', { k: j.left });
    }).catch(function () { say('e_x'); });
  }
  btn.addEventListener('click', function () {
    if (!video || !film) return; video.pause(); var at = video.currentTime || 0;
    if (!me.email) ask(at); else claim(at);
  });
  function logout() { post('/acct/logout', {}).then(function () { me = { email: null, unused: 0 }; delete msg.dataset.k; paint(); window.dispatchEvent(new Event('bd-acct')); }); }

  // ---------- account dialog (opens above the film window)
  var dlg = null;
  function ask(at) {
    if (dlg) dlg.remove();
    var mode = 'reg';
    dlg = el('dialog', { 'class': 'sl-dlg', 'aria-labelledby': 'slT' });
    function draw() {
      dlg.textContent = '';
      var f = el('form', { method: 'dialog', novalidate: '' }), err = el('p', { 'class': 'sl-err', role: 'alert' });
      var em = el('input', { type: 'email', id: 'sl-em', autocomplete: 'email', required: '', maxlength: '200' }),
          pw = el('input', { type: 'password', id: 'sl-pw', autocomplete: mode === 'reg' ? 'new-password' : 'current-password', required: '', minlength: '10', maxlength: '200' }),
          ok = el('input', { type: 'checkbox', id: 'sl-ok' });
      f.appendChild(el('h3', { id: 'slT', text: t('title') }));
      f.appendChild(el('div', { 'class': 'sl-tabs', role: 'group' }, [
        el('button', { type: 'button', 'aria-pressed': String(mode === 'reg'), text: t('reg'), onclick: function () { mode = 'reg'; draw(); } }),
        el('button', { type: 'button', 'aria-pressed': String(mode === 'log'), text: t('log'), onclick: function () { mode = 'log'; draw(); } })]));
      f.appendChild(el('label', { 'for': 'sl-em', text: t('email') })); f.appendChild(em);
      f.appendChild(el('label', { 'for': 'sl-pw', text: t('pw') })); f.appendChild(pw);
      if (mode === 'reg') f.appendChild(el('label', { 'class': 'sl-ck', 'for': 'sl-ok' }, [ok, ' ' + t('consent') + ' ', el('a', { href: 'privacy.html', target: '_blank', rel: 'noopener', text: t('priv') })]));
      f.appendChild(err);
      var go = el('button', { type: 'submit', 'class': 'sl-go', text: t('go') });
      f.appendChild(el('div', { 'class': 'sl-ft' }, [el('button', { type: 'button', 'class': 'sl-cancel', text: t('cancel'), onclick: function () { dlg.close(); } }), go]));
      f.addEventListener('submit', function (e) {
        e.preventDefault(); err.textContent = '';
        if (!/^[^@\s<>]+@[^@\s<>]+\.[A-Za-z]{2,}$/.test(em.value.trim())) { err.textContent = t('e_email'); em.focus(); return; }
        if (pw.value.length < 10) { err.textContent = t('e_password'); pw.focus(); return; }
        if (mode === 'reg' && !ok.checked) { err.textContent = t('e_consent'); ok.focus(); return; }
        go.disabled = true;
        post(mode === 'reg' ? '/acct/register' : '/acct/login', { email: em.value.trim(), password: pw.value, consent: mode === 'reg' ? true : undefined }).then(function (j) {
          go.disabled = false;
          if (j._code !== 200) { err.textContent = t('e_' + (j.error || 'x')) || t('e_x'); if (j.error === 'exists') { mode = 'log'; var v = em.value; draw(); dlg.querySelector('#sl-em').value = v; dlg.querySelector('.sl-err').textContent = t('e_exists'); } return; }
          me = j; dlg.close(); window.dispatchEvent(new Event('bd-acct')); claim(at);
        }).catch(function () { go.disabled = false; err.textContent = t('e_x'); });
      });
      dlg.appendChild(f); setTimeout(function () { em.focus(); }, 0);
    }
    draw(); document.body.appendChild(dlg);
    dlg.addEventListener('close', function () { dlg.remove(); dlg = null; btn.focus({ preventScroll: true }); });
    dlg.showModal();
  }
})();
