/* Slop Hunt (owner 2026-11-29): the ORIGINAL versions of our films, before their AI mistakes were fixed, as a small game.
   Easy mistake (obvious) = 1 %, medium = 2 %, hard (subtle) = 3 % off one order; any single find wins; one slop discount per order,
   the best unused find is used first and the rest roll over. The server checks every mark against a private key (times never reach
   this page): GET /api/offer/slop/hunt (films + tier counts), POST /api/offer/slop/claim {film, t}. Account: e-mail + password. */
(function () {
  var API = '/api/offer', S = {
    en: { n: 'English', eyebrow: 'Slop Hunt', h1: 'Find the AI mistake. Win up to 3 % off.', lead: 'These are the original versions of our films, before we fixed their AI mistakes: a hand with fused fingers, a pot with a face, a bottle that melts. Pause on a mistake and mark it. Every find gives a discount on one order.',
      t1: 'Easy: obvious once you see it', t2: 'Medium: you have to look', t3: 'Hard: subtle, for sharp eyes', rules: 'Free account needed. One slop discount per order: your best find is used first, the others stay for later orders. 3 wrong marks per film per day.',
      all: 'All', f1: 'Easy 1 %', f2: 'Medium 2 %', f3: 'Hard 3 %', allcat: 'All industries', stats: 'Found {n} · your discount {p}', none: 'none yet', more: 'Show more', myacc: 'My account', priv: 'Privacy', mark: 'Mistake here', close: 'Close', showcase: 'Showcase',
      hint: 'Play, pause on the mistake, press "Mistake here".', hit1: 'Found an easy one: 1 % off one order.', hit2: 'Found a medium one: 2 % off one order.', hit3: 'Found a hard one: 3 % off one order!', miss: 'Not there. {k} tries left today for this film.', limit: 'No tries left for this film today.', done: 'You found every mistake in this film.',
      login: 'Log in', logout: 'Log out', title: 'Log in to collect your find', reg: 'Create account', email: 'E-mail', pw: 'Password (at least 10 characters)', go: 'Continue', consent: 'I agree that my e-mail and my finds are stored for this account.',
      e_exists: 'This e-mail already has an account: log in.', e_login: 'Wrong e-mail or password.', e_password: 'Password: at least 10 characters.', e_email: 'Check the e-mail address.', e_consent: 'Please tick the box.', e_rate: 'Too many attempts. Try again later.', e_x: 'Something went wrong. Try again.' },
    mk: { n: 'Македонски', eyebrow: 'Лов на грешки', h1: 'Најди ја АИ грешката. Освој до 3 % попуст.', lead: 'Ова се оригиналните верзии на нашите филмови, пред да ги поправиме АИ грешките: рака со споени прсти, тенџере со лице, шише што се топи. Паузирајте на грешката и означете ја. Секоја пронајдена носи попуст на една нарачка.',
      t1: 'Лесна: очигледна кога ќе ја видите', t2: 'Средна: треба да се загледате', t3: 'Тешка: суптилна, за остри очи', rules: 'Потребен е бесплатен профил. Еден попуст за грешка по нарачка: прво се користи најдобриот, другите остануваат за следни нарачки. 3 погрешни обиди по филм дневно.',
      all: 'Сите', f1: 'Лесни 1 %', f2: 'Средни 2 %', f3: 'Тешки 3 %', allcat: 'Сите индустрии', stats: 'Пронајдени {n} · ваш попуст {p}', none: 'сè уште нема', more: 'Прикажи повеќе', myacc: 'Мој профил', priv: 'Приватност', mark: 'Грешка тука', close: 'Затвори', showcase: 'Избор',
      hint: 'Пуштете, паузирајте на грешката, притиснете „Грешка тука“.', hit1: 'Пронајдена лесна: 1 % попуст на една нарачка.', hit2: 'Пронајдена средна: 2 % попуст на една нарачка.', hit3: 'Пронајдена тешка: 3 % попуст на една нарачка!', miss: 'Не е тука. Уште {k} обиди денес за овој филм.', limit: 'Нема повеќе обиди за овој филм денес.', done: 'Ги пронајдовте сите грешки во овој филм.',
      login: 'Најава', logout: 'Одјава', title: 'Најавете се за да ја зачувате грешката', reg: 'Отвори профил', email: 'Е-пошта', pw: 'Лозинка (најмалку 10 знаци)', go: 'Продолжи', consent: 'Се согласувам мојата е-пошта и пронајдените грешки да се чуваат за овој профил.',
      e_exists: 'Оваа е-пошта веќе има профил: најавете се.', e_login: 'Погрешна е-пошта или лозинка.', e_password: 'Лозинка: најмалку 10 знаци.', e_email: 'Проверете ја е-поштата.', e_consent: 'Ве молиме штиклирајте.', e_rate: 'Премногу обиди. Обидете се подоцна.', e_x: 'Нешто не успеа. Обидете се повторно.' },
    sr: { n: 'Srpski', eyebrow: 'Lov na greške', h1: 'Pronađi AI grešku. Osvoji do 3 % popusta.', lead: 'Ovo su originalne verzije naših filmova, pre nego što smo ispravili AI greške: ruka sa spojenim prstima, šerpa sa licem, flaša koja se topi. Pauzirajte na grešci i označite je. Svaka pronađena donosi popust na jednu porudžbinu.',
      t1: 'Laka: očigledna kad je vidite', t2: 'Srednja: treba se zagledati', t3: 'Teška: suptilna, za oštro oko', rules: 'Potreban je besplatan nalog. Jedan popust za grešku po porudžbini: prvo se koristi najbolji, ostali ostaju za sledeće. 3 pogrešna pokušaja po filmu dnevno.',
      all: 'Sve', f1: 'Lake 1 %', f2: 'Srednje 2 %', f3: 'Teške 3 %', allcat: 'Sve industrije', stats: 'Pronađeno {n} · vaš popust {p}', none: 'još nema', more: 'Prikaži još', myacc: 'Moj nalog', priv: 'Privatnost', mark: 'Greška ovde', close: 'Zatvori', showcase: 'Izbor',
      hint: 'Pustite, pauzirajte na grešci, pritisnite „Greška ovde“.', hit1: 'Pronađena laka: 1 % popusta na jednu porudžbinu.', hit2: 'Pronađena srednja: 2 % popusta na jednu porudžbinu.', hit3: 'Pronađena teška: 3 % popusta na jednu porudžbinu!', miss: 'Nije tu. Još {k} pokušaja danas za ovaj film.', limit: 'Nema više pokušaja za ovaj film danas.', done: 'Pronašli ste sve greške u ovom filmu.',
      login: 'Prijava', logout: 'Odjava', title: 'Prijavite se da sačuvate grešku', reg: 'Otvori nalog', email: 'E-pošta', pw: 'Lozinka (najmanje 10 znakova)', go: 'Nastavi', consent: 'Slažem se da se moja e-pošta i pronađene greške čuvaju za ovaj nalog.',
      e_exists: 'Ova e-pošta već ima nalog: prijavite se.', e_login: 'Pogrešna e-pošta ili lozinka.', e_password: 'Lozinka: najmanje 10 znakova.', e_email: 'Proverite e-poštu.', e_consent: 'Molimo označite polje.', e_rate: 'Previše pokušaja. Pokušajte kasnije.', e_x: 'Nešto nije uspelo. Pokušajte ponovo.' },
    hr: { n: 'Hrvatski', eyebrow: 'Lov na greške', h1: 'Pronađi AI grešku. Osvoji do 3 % popusta.', lead: 'Ovo su izvorne verzije naših filmova, prije nego što smo ispravili AI greške: ruka sa spojenim prstima, lonac s licem, boca koja se topi. Pauzirajte na grešci i označite je. Svaka pronađena donosi popust na jednu narudžbu.',
      t1: 'Laka: očita kad je vidite', t2: 'Srednja: treba se zagledati', t3: 'Teška: suptilna, za oštro oko', rules: 'Potreban je besplatan račun. Jedan popust za grešku po narudžbi: prvo se koristi najbolji, ostali ostaju za sljedeće. 3 pogrešna pokušaja po filmu dnevno.',
      all: 'Sve', f1: 'Lake 1 %', f2: 'Srednje 2 %', f3: 'Teške 3 %', allcat: 'Sve industrije', stats: 'Pronađeno {n} · vaš popust {p}', none: 'još nema', more: 'Prikaži još', myacc: 'Moj račun', priv: 'Privatnost', mark: 'Greška ovdje', close: 'Zatvori', showcase: 'Izbor',
      hint: 'Pokrenite, pauzirajte na grešci, pritisnite „Greška ovdje”.', hit1: 'Pronađena laka: 1 % popusta na jednu narudžbu.', hit2: 'Pronađena srednja: 2 % popusta na jednu narudžbu.', hit3: 'Pronađena teška: 3 % popusta na jednu narudžbu!', miss: 'Nije tu. Još {k} pokušaja danas za ovaj film.', limit: 'Nema više pokušaja za ovaj film danas.', done: 'Pronašli ste sve greške u ovom filmu.',
      login: 'Prijava', logout: 'Odjava', title: 'Prijavite se da spremite grešku', reg: 'Otvori račun', email: 'E-pošta', pw: 'Lozinka (najmanje 10 znakova)', go: 'Nastavi', consent: 'Slažem se da se moja e-pošta i pronađene greške čuvaju za ovaj račun.',
      e_exists: 'Ova e-pošta već ima račun: prijavite se.', e_login: 'Pogrešna e-pošta ili lozinka.', e_password: 'Lozinka: najmanje 10 znakova.', e_email: 'Provjerite e-poštu.', e_consent: 'Molimo označite polje.', e_rate: 'Previše pokušaja. Pokušajte kasnije.', e_x: 'Nešto nije uspjelo. Pokušajte ponovno.' },
    sl: { n: 'Slovenščina', eyebrow: 'Lov na napake', h1: 'Najdi napako AI. Osvoji do 3 % popusta.', lead: 'To so izvirne različice naših filmov, preden smo popravili napake AI: roka z zraščenimi prsti, lonec z obrazom, steklenica, ki se topi. Ustavite posnetek na napaki in jo označite. Vsaka najdena prinese popust na eno naročilo.',
      t1: 'Lahka: očitna, ko jo vidite', t2: 'Srednja: treba je pogledati', t3: 'Težka: subtilna, za ostre oči', rules: 'Potreben je brezplačen račun. En popust za napako na naročilo: najprej se porabi najboljši, drugi ostanejo za pozneje. 3 napačni poskusi na film na dan.',
      all: 'Vse', f1: 'Lahke 1 %', f2: 'Srednje 2 %', f3: 'Težke 3 %', allcat: 'Vse panoge', stats: 'Najdeno {n} · vaš popust {p}', none: 'še nič', more: 'Pokaži več', myacc: 'Moj račun', priv: 'Zasebnost', mark: 'Napaka tukaj', close: 'Zapri', showcase: 'Izbor',
      hint: 'Predvajajte, ustavite na napaki, pritisnite »Napaka tukaj«.', hit1: 'Najdena lahka: 1 % popusta na eno naročilo.', hit2: 'Najdena srednja: 2 % popusta na eno naročilo.', hit3: 'Najdena težka: 3 % popusta na eno naročilo!', miss: 'Ni tukaj. Danes še {k} poskusov za ta film.', limit: 'Za ta film danes ni več poskusov.', done: 'V tem filmu ste našli vse napake.',
      login: 'Prijava', logout: 'Odjava', title: 'Prijavite se, da shranite najdbo', reg: 'Ustvari račun', email: 'E-pošta', pw: 'Geslo (vsaj 10 znakov)', go: 'Naprej', consent: 'Strinjam se, da se moj e-naslov in najdbe hranijo za ta račun.',
      e_exists: 'Ta e-naslov že ima račun: prijavite se.', e_login: 'Napačen e-naslov ali geslo.', e_password: 'Geslo: vsaj 10 znakov.', e_email: 'Preverite e-naslov.', e_consent: 'Prosimo, označite polje.', e_rate: 'Preveč poskusov. Poskusite pozneje.', e_x: 'Nekaj ni uspelo. Poskusite znova.' },
    sq: { n: 'Shqip', eyebrow: 'Gjueti gabimesh', h1: 'Gjej gabimin e AI. Fito deri në 3 % zbritje.', lead: 'Këto janë versionet origjinale të filmave tanë, para se t’i rregullonim gabimet e AI: dorë me gishta të bashkuar, tenxhere me fytyrë, shishe që shkrihet. Ndaleni videon te gabimi dhe shënojeni. Çdo gjetje sjell zbritje në një porosi.',
      t1: 'I lehtë: i qartë kur e sheh', t2: 'Mesatar: duhet të shikosh', t3: 'I vështirë: i hollë, për sy të mprehtë', rules: 'Duhet një llogari falas. Një zbritje gabimi për porosi: përdoret e para më e mira, të tjerat mbeten për më vonë. 3 shënime të gabuara për film në ditë.',
      all: 'Të gjitha', f1: 'Të lehta 1 %', f2: 'Mesatare 2 %', f3: 'Të vështira 3 %', allcat: 'Të gjitha industritë', stats: 'Gjetur {n} · zbritja juaj {p}', none: 'ende asnjë', more: 'Shfaq më shumë', myacc: 'Llogaria ime', priv: 'Privatësia', mark: 'Gabim këtu', close: 'Mbyll', showcase: 'Përzgjedhje',
      hint: 'Luaj, ndalo te gabimi, shtyp “Gabim këtu”.', hit1: 'U gjet një i lehtë: 1 % zbritje në një porosi.', hit2: 'U gjet një mesatar: 2 % zbritje në një porosi.', hit3: 'U gjet një i vështirë: 3 % zbritje në një porosi!', miss: 'Nuk është aty. Edhe {k} përpjekje sot për këtë film.', limit: 'Nuk ka më përpjekje për këtë film sot.', done: 'I gjetët të gjitha gabimet në këtë film.',
      login: 'Hyr', logout: 'Dil', title: 'Hyni për ta ruajtur gjetjen', reg: 'Krijo llogari', email: 'E-mail', pw: 'Fjalëkalimi (të paktën 10 shenja)', go: 'Vazhdo', consent: 'Pajtohem që e-maili dhe gjetjet e mia të ruhen për këtë llogari.',
      e_exists: 'Ky e-mail ka tashmë llogari: hyni.', e_login: 'E-mail ose fjalëkalim i gabuar.', e_password: 'Fjalëkalimi: të paktën 10 shenja.', e_email: 'Kontrolloni e-mailin.', e_consent: 'Ju lutemi shënoni kutinë.', e_rate: 'Shumë përpjekje. Provoni më vonë.', e_x: 'Diçka nuk shkoi. Provoni përsëri.' },
    bg: { n: 'Български', eyebrow: 'Лов на грешки', h1: 'Открий грешката на ИИ. Спечели до 3 % отстъпка.', lead: 'Това са оригиналните версии на нашите филми, преди да поправим грешките на ИИ: ръка със слети пръсти, тенджера с лице, бутилка, която се топи. Спрете видеото на грешката и я отбележете. Всяка находка носи отстъпка за една поръчка.',
      t1: 'Лесна: очевидна, щом я видите', t2: 'Средна: трябва да се вгледате', t3: 'Трудна: фина, за зорко око', rules: 'Нужен е безплатен профил. Една отстъпка за грешка на поръчка: първо се използва най-добрата, другите остават за по-късно. 3 грешни опита на филм на ден.',
      all: 'Всички', f1: 'Лесни 1 %', f2: 'Средни 2 %', f3: 'Трудни 3 %', allcat: 'Всички индустрии', stats: 'Открити {n} · вашата отстъпка {p}', none: 'все още няма', more: 'Покажи още', myacc: 'Моят профил', priv: 'Поверителност', mark: 'Грешка тук', close: 'Затвори', showcase: 'Подбор',
      hint: 'Пуснете, спрете на грешката, натиснете „Грешка тук“.', hit1: 'Открита лесна: 1 % отстъпка за една поръчка.', hit2: 'Открита средна: 2 % отстъпка за една поръчка.', hit3: 'Открита трудна: 3 % отстъпка за една поръчка!', miss: 'Не е тук. Още {k} опита днес за този филм.', limit: 'Няма повече опити за този филм днес.', done: 'Открихте всички грешки в този филм.',
      login: 'Вход', logout: 'Изход', title: 'Влезте, за да запазите находката', reg: 'Създай профил', email: 'Имейл', pw: 'Парола (поне 10 знака)', go: 'Продължи', consent: 'Съгласен съм имейлът и находките ми да се съхраняват за този профил.',
      e_exists: 'Този имейл вече има профил: влезте.', e_login: 'Грешен имейл или парола.', e_password: 'Парола: поне 10 знака.', e_email: 'Проверете имейла.', e_consent: 'Моля, отметнете полето.', e_rate: 'Твърде много опити. Опитайте по-късно.', e_x: 'Нещо се обърка. Опитайте отново.' },
    zh: { n: '中文', eyebrow: '找瑕疵', h1: '找出 AI 瑕疵，赢取最高 3 % 优惠。', lead: '这些是我们影片修正 AI 瑕疵之前的原始版本：手指粘连的手、长着人脸的锅、正在融化的瓶子。在瑕疵处暂停并标记。每找到一处，一笔订单即可享受优惠。',
      t1: '简单：一看就明白', t2: '中等：需要仔细看', t3: '困难：细微，考验眼力', rules: '需要免费账户。每笔订单限用一个瑕疵优惠：优先使用最高的一个，其余留待以后的订单。每部影片每天可错标 3 次。',
      all: '全部', f1: '简单 1 %', f2: '中等 2 %', f3: '困难 3 %', allcat: '全部行业', stats: '已找到 {n} · 您的优惠 {p}', none: '暂无', more: '显示更多', myacc: '我的账户', priv: '隐私', mark: '这里有瑕疵', close: '关闭', showcase: '精选',
      hint: '播放，在瑕疵处暂停，点击“这里有瑕疵”。', hit1: '找到一处简单的：一笔订单优惠 1 %。', hit2: '找到一处中等的：一笔订单优惠 2 %。', hit3: '找到一处困难的：一笔订单优惠 3 %！', miss: '不在这里。本片今天还可尝试 {k} 次。', limit: '本片今天的尝试次数已用完。', done: '您已找到本片的全部瑕疵。',
      login: '登录', logout: '退出登录', title: '登录以保存您的发现', reg: '注册账户', email: '电子邮箱', pw: '密码（至少 10 个字符）', go: '继续', consent: '我同意为此账户保存我的邮箱和发现记录。',
      e_exists: '该邮箱已有账户，请登录。', e_login: '邮箱或密码错误。', e_password: '密码至少 10 个字符。', e_email: '请检查邮箱地址。', e_consent: '请勾选此项。', e_rate: '尝试次数过多，请稍后再试。', e_x: '出错了，请重试。' }
  };
  var ORDER = ['mk', 'en', 'sq', 'sr', 'hr', 'sl', 'bg', 'zh'];
  var lang = (location.search.match(/[?&]lang=(\w\w)/) || [])[1];
  if (!S[lang]) { try { lang = localStorage.getItem('bd_lang'); } catch (e) {} }
  if (!S[lang]) lang = (navigator.language || 'en').slice(0, 2); if (!S[lang]) lang = 'en';
  var $ = function (s) { return document.querySelector(s); }, films = [], me = { email: null, credit_pct: 0, finds: 0 }, filt = 'all', cat = '', lim = 24, cur = null;
  function t(k, o) { var s = S[lang][k] != null ? S[lang][k] : (S.en[k] || ''); for (var x in (o || {})) s = s.split('{' + x + '}').join(o[x]); return s; }
  function el(tag, a, kids) { var e = document.createElement(tag); for (var k in (a || {})) { if (k === 'text') e.textContent = a[k]; else if (k.slice(0, 2) === 'on') e.addEventListener(k.slice(2), a[k]); else e.setAttribute(k, a[k]); }
    (kids || []).forEach(function (c) { if (c) e.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); }); return e; }
  function D(k) { var d = window.BD_I18N || {}; return (d[lang] && d[lang][k]) || (d.en && d.en[k]) || ''; }
  function catOf(id) { var m = id.match(/^cf_(.+)_\d+_[a-z]+$/); return m ? m[1] : 'showcase'; }
  function catName(c) { return c === 'showcase' ? t('showcase') : (D('cc.' + c) || c.replace(/_/g, ' ')); }
  function title(id) { return D(id + '.t') || id.replace(/^cf_|_/g, ' ').trim(); }
  function post(p, b) { return fetch(API + p, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(b) })
    .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { j._code = r.status; return j; }); }); }
  function badges(tiers) {
    return ['1', '2', '3'].filter(function (p) { return tiers[p] && tiers[p][1]; }).map(function (p) {
      var f = tiers[p][0], n = tiers[p][1]; return el('span', { 'class': 'bd t' + p + (f >= n ? ' done' : '') }, [p + ' % · ' + f + '/' + n]); }); }
  function paint() {
    document.documentElement.lang = lang;
    [].forEach.call(document.querySelectorAll('[data-t]'), function (e) { e.textContent = t(e.dataset.t); });
    [].forEach.call(document.querySelectorAll('.chip'), function (b) { b.textContent = b.dataset.f === 'all' ? t('all') : t('f' + b.dataset.f); b.setAttribute('aria-pressed', String(b.dataset.f === filt)); });
    var ls = $('#lang'); ls.textContent = ''; ORDER.forEach(function (l) { var o = el('option', { value: l }, [S[l].n]); if (l === lang) o.selected = true; ls.appendChild(o); });
    var cs = $('#cat'), cats = {}; films.forEach(function (f) { cats[catOf(f.film)] = 1; }); cs.textContent = ''; cs.appendChild(el('option', { value: '' }, [t('allcat')]));
    Object.keys(cats).sort(function (a, b) { return catName(a).localeCompare(catName(b)); }).forEach(function (c) { var o = el('option', { value: c }, [catName(c)]); if (c === cat) o.selected = true; cs.appendChild(o); });
    var nf = films.reduce(function (s, f) { return s + ['1', '2', '3'].reduce(function (a, p) { return a + f.tiers[p][0]; }, 0); }, 0);
    $('#stats').innerHTML = ''; $('#stats').appendChild(document.createTextNode(t('stats', { n: nf, p: me.credit_pct ? me.credit_pct + ' %' : t('none') })));
    var a = $('#acct'); a.textContent = '';
    if (me.email) { a.appendChild(document.createTextNode(me.email + ' · ')); a.appendChild(el('a', { href: '#', onclick: function (e) { e.preventDefault(); post('/acct/logout', {}).then(load); } }, [t('logout')])); }
    else a.appendChild(el('a', { href: '#', onclick: function (e) { e.preventDefault(); ask(null); } }, [t('login')]));
    var list = films.filter(function (f) { return (!cat || catOf(f.film) === cat) && (filt === 'all' || (f.tiers[filt] && f.tiers[filt][1])); });
    var g = $('#grid'); g.textContent = '';
    list.slice(0, lim).forEach(function (f) {
      var b = el('button', { 'class': 'card', type: 'button', onclick: function () { open(f); } }, [
        el('img', { src: 'films/hunt/' + f.film + '.jpg', alt: '', loading: 'lazy' }),
        el('div', { 'class': 'tx' }, [el('h3', { text: title(f.film) }), el('div', { 'class': 'badges' }, badges(f.tiers)), el('div', { 'class': 'cat', text: catName(catOf(f.film)) })])]);
      g.appendChild(el('li', {}, [b]));
    });
    var m = $('#more'); m.hidden = list.length <= lim; m.textContent = t('more') + ' (' + Math.max(0, list.length - lim) + ')';
    if (cur) { $('#pT').textContent = title(cur.film); var pb = $('#pB'); pb.textContent = ''; badges(cur.tiers).forEach(function (x) { pb.appendChild(x); }); $('#mark').textContent = t('mark'); $('#close').textContent = t('close'); }
  }
  function load() {
    return fetch(API + '/slop/hunt', { credentials: 'same-origin' }).then(function (r) { return r.json(); }).then(function (j) {
      films = j.films.sort(function (a, b) { return (b.tiers['1'][1] - a.tiers['1'][1]) || (b.tiers['2'][1] - a.tiers['2'][1]); }); me = j.me || me;
      if (cur) cur = films.filter(function (f) { return f.film === cur.film; })[0] || cur; paint();
      var q = (location.search.match(/[?&]film=([a-z0-9_]+)/) || [])[1]; if (q && !open.done) { open.done = 1; var f = films.filter(function (x) { return x.film === q; })[0]; if (f) open(f); }
    });
  }
  var pd = $('#pd'), v = pd.querySelector('video'), msg = $('#pM');
  function done(f) { return ['1', '2', '3'].every(function (p) { return f.tiers[p][0] >= f.tiers[p][1]; }); }
  function open(f) {
    cur = f; msg.className = 'msg'; msg.textContent = done(f) ? t('done') : t('hint'); paint(); $('#mark').disabled = done(f);
    if (pd.showModal) pd.showModal(); if (window.BDV) BDV.attach(v, 'films/hunt/' + f.film + '.mp4', true); else { v.src = 'films/hunt/' + f.film + '.mp4'; v.play(); }
  }
  pd.addEventListener('close', function () { v.pause(); if (window.BDV) BDV.detach(v); v.removeAttribute('src'); v.load(); cur = null; });
  $('#close').addEventListener('click', function () { pd.close(); });
  function claim(at) {
    post('/slop/claim', { film: cur.film, t: Math.round(at * 10) / 10 }).then(function (j) {
      if (j._code === 401) return ask(at);
      if (j._code !== 200) { msg.textContent = t('e_x'); return; }
      cur.tiers = j.tiers; films.forEach(function (f) { if (f.film === cur.film) f.tiers = j.tiers; });
      if (j.hit) { msg.className = 'msg win'; msg.textContent = t('hit' + j.pct); me.credit_pct = j.credit_pct; }
      else { msg.className = 'msg'; msg.textContent = (j.limit || !j.left) ? t('limit') : t('miss', { k: j.left }); }
      if (done(cur)) { $('#mark').disabled = true; if (!j.hit) msg.textContent = t('done'); }
      paint();
    }).catch(function () { msg.textContent = t('e_x'); });
  }
  $('#mark').addEventListener('click', function () { if (!cur) return; v.pause(); var at = v.currentTime || 0; if (!me.email) ask(at); else claim(at); });
  // ---------- account dialog
  function ask(at) {
    var mode = 'reg', dlg = el('dialog', { 'class': 'ad', 'aria-labelledby': 'adT' });
    function draw() {
      dlg.textContent = '';
      var f = el('form', { novalidate: '' }), err = el('p', { 'class': 'err', role: 'alert' });
      var em = el('input', { type: 'email', id: 'h-em', autocomplete: 'email', maxlength: '200' }), pw = el('input', { type: 'password', id: 'h-pw', autocomplete: mode === 'reg' ? 'new-password' : 'current-password', maxlength: '200' }), ok = el('input', { type: 'checkbox', id: 'h-ok' });
      f.appendChild(el('h3', { id: 'adT', text: t('title') }));
      f.appendChild(el('div', { 'class': 'tabs' }, [el('button', { type: 'button', 'aria-pressed': String(mode === 'reg'), text: t('reg'), onclick: function () { mode = 'reg'; draw(); } }),
        el('button', { type: 'button', 'aria-pressed': String(mode === 'log'), text: t('login'), onclick: function () { mode = 'log'; draw(); } })]));
      f.appendChild(el('label', { 'for': 'h-em', text: t('email') })); f.appendChild(em); f.appendChild(el('label', { 'for': 'h-pw', text: t('pw') })); f.appendChild(pw);
      if (mode === 'reg') f.appendChild(el('label', { 'class': 'ck', 'for': 'h-ok' }, [ok, ' ' + t('consent') + ' ', el('a', { href: 'privacy.html', target: '_blank', rel: 'noopener', text: t('priv') })]));
      f.appendChild(err); var go = el('button', { type: 'submit', 'class': 'go', text: t('go') });
      f.appendChild(el('div', { 'class': 'row' }, [go, el('button', { type: 'button', 'class': 'x', text: t('close'), onclick: function () { dlg.close(); } })]));
      f.addEventListener('submit', function (e) {
        e.preventDefault(); err.textContent = '';
        if (!/^[^@\s<>]+@[^@\s<>]+\.[A-Za-z]{2,}$/.test(em.value.trim())) { err.textContent = t('e_email'); return; }
        if (pw.value.length < 10) { err.textContent = t('e_password'); return; }
        if (mode === 'reg' && !ok.checked) { err.textContent = t('e_consent'); return; }
        go.disabled = true;
        post(mode === 'reg' ? '/acct/register' : '/acct/login', { email: em.value.trim(), password: pw.value, consent: mode === 'reg' ? true : undefined }).then(function (j) {
          go.disabled = false;
          if (j._code !== 200) { if (j.error === 'exists') { mode = 'log'; var val = em.value; draw(); dlg.querySelector('#h-em').value = val; } dlg.querySelector('.err').textContent = t('e_' + (j.error || 'x')) || t('e_x'); return; }
          me = j; dlg.close(); load().then(function () { if (at != null && cur) claim(at); });
        }).catch(function () { go.disabled = false; err.textContent = t('e_x'); });
      });
      dlg.appendChild(f); setTimeout(function () { em.focus(); }, 0);
    }
    draw(); document.body.appendChild(dlg); dlg.addEventListener('close', function () { dlg.parentNode.removeChild(dlg); }); dlg.showModal();
  }
  [].forEach.call(document.querySelectorAll('.chip'), function (b) { b.addEventListener('click', function () { filt = b.dataset.f; lim = 24; paint(); }); });
  $('#cat').addEventListener('change', function () { cat = this.value; lim = 24; paint(); });
  $('#more').addEventListener('click', function () { lim += 24; paint(); });
  $('#lang').addEventListener('change', function () { lang = this.value; try { localStorage.setItem('bd_lang', lang); } catch (e) {} paint(); });
  paint(); load();
})();
