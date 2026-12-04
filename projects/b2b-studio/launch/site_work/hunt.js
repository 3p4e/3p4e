/* Slop Hunt (owner 2026-11-29): the ORIGINAL versions of our films, before their AI mistakes were fixed, as a small game.
   Easy mistake (obvious) = 1 %, medium = 2 %, hard (subtle) = 3 % off one order; any single find wins; one slop discount per order,
   the best unused find is used first and the rest roll over. The server checks every mark against a private key (times never reach
   this page): GET /api/offer/slop/hunt (films + tier counts), POST /api/offer/slop/claim {film, t, x, y}. Account: e-mail + password.
   v2 (owner 2026-12-04): EVERY film and every frame. The player pauses, taps the exact spot and presses "Mistake here"; the server's AI
   referee (NVIDIA vision model) checks the frames around the mark. Not logged in: the mark is kept in sessionStorage and the player goes
   to the account page (log in / create account) and comes back here, where the mark is sent automatically. */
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
  var S2 = {"en": {"lead": "Every one of our AI films, every frame. Spot an AI mistake (a hand with fused fingers, a pot with a face, a bottle that melts), pause, tap the exact spot and press \"Mistake here\". Our AI referee checks the frames around your mark. Every confirmed find gives a discount on one order.", "hint": "Pause on a mistake, tap the exact spot on the picture, then press \"Mistake here\".", "tap": "Tap the exact spot of the mistake on the picture.", "checking": "The AI referee is checking your spot…", "ai_miss": "The AI referee sees no mistake there. {k} tries left today for this film.", "already": "You already found this one.", "busy": "The AI referee is busy. Try again in a minute.", "open": "Unexplored", "rules": "Free account needed. One slop discount per order: your best find is used first, the others stay for later orders. 3 wrong marks per film per day. Mistakes are checked by an AI referee (NVIDIA vision model)."}, "mk": {"lead": "Секој наш АИ филм, секој кадар. Забележете АИ грешка (рака со споени прсти, тенџере со лице, шише што се топи), паузирајте, допрете го точното место и притиснете „Грешка тука“. Нашиот АИ судија ги проверува кадрите околу ознаката. Секоја потврдена грешка носи попуст на една нарачка.", "hint": "Паузирајте на грешка, допрете го точното место на сликата, па притиснете „Грешка тука“.", "tap": "Допрете го точното место на грешката на сликата.", "checking": "АИ судијата го проверува означеното место…", "ai_miss": "АИ судијата не гледа грешка таму. Уште {k} обиди денес за овој филм.", "already": "Оваа веќе сте ја пронашле.", "busy": "АИ судијата е зафатен. Обидете се за една минута.", "open": "Неистражен", "rules": "Потребен е бесплатен профил. Еден попуст за грешка по нарачка: прво се користи најдобриот, другите остануваат за следните нарачки. 3 погрешни обиди по филм дневно. Грешките ги проверува АИ судија (NVIDIA модел за слика)."}, "sr": {"lead": "Svaki naš AI film, svaki kadar. Uočite AI grešku (ruka sa spojenim prstima, šerpa sa licem, flaša koja se topi), pauzirajte, dodirnite tačno mesto i pritisnite „Greška ovde“. Naš AI sudija proverava kadrove oko oznake. Svaka potvrđena greška donosi popust na jednu porudžbinu.", "hint": "Pauzirajte na grešci, dodirnite tačno mesto na slici, pa pritisnite „Greška ovde“.", "tap": "Dodirnite tačno mesto greške na slici.", "checking": "AI sudija proverava označeno mesto…", "ai_miss": "AI sudija tu ne vidi grešku. Još {k} pokušaja danas za ovaj film.", "already": "Ovu ste već pronašli.", "busy": "AI sudija je zauzet. Pokušajte za minut.", "open": "Neistražen", "rules": "Potreban je besplatan nalog. Jedan popust za grešku po porudžbini: prvo se koristi najbolji, ostali ostaju za sledeće. 3 pogrešna pokušaja po filmu dnevno. Greške proverava AI sudija (NVIDIA model za sliku)."}, "hr": {"lead": "Svaki naš AI film, svaki kadar. Uočite AI grešku (ruka sa spojenim prstima, lonac s licem, boca koja se topi), pauzirajte, dodirnite točno mjesto i pritisnite „Greška ovdje”. Naš AI sudac provjerava kadrove oko oznake. Svaka potvrđena greška donosi popust na jednu narudžbu.", "hint": "Pauzirajte na grešci, dodirnite točno mjesto na slici, zatim pritisnite „Greška ovdje”.", "tap": "Dodirnite točno mjesto greške na slici.", "checking": "AI sudac provjerava označeno mjesto…", "ai_miss": "AI sudac ondje ne vidi grešku. Još {k} pokušaja danas za ovaj film.", "already": "Ovu ste već pronašli.", "busy": "AI sudac je zauzet. Pokušajte za minutu.", "open": "Neistražen", "rules": "Potreban je besplatan račun. Jedan popust za grešku po narudžbi: prvo se koristi najbolji, ostali ostaju za sljedeće. 3 pogrešna pokušaja po filmu dnevno. Greške provjerava AI sudac (NVIDIA model za sliku)."}, "sl": {"lead": "Vsak naš AI film, vsak kader. Opazite napako AI (roka z zraščenimi prsti, lonec z obrazom, steklenica, ki se topi), ustavite posnetek, tapnite natančno mesto in pritisnite »Napaka tukaj«. Naš AI sodnik preveri kadre okoli oznake. Vsaka potrjena najdba prinese popust na eno naročilo.", "hint": "Ustavite na napaki, tapnite natančno mesto na sliki in pritisnite »Napaka tukaj«.", "tap": "Tapnite natančno mesto napake na sliki.", "checking": "AI sodnik preverja označeno mesto …", "ai_miss": "AI sodnik tam ne vidi napake. Danes še {k} poskusov za ta film.", "already": "To ste že našli.", "busy": "AI sodnik je zaseden. Poskusite čez minuto.", "open": "Neraziskan", "rules": "Potreben je brezplačen račun. En popust za napako na naročilo: najprej se porabi najboljši, drugi ostanejo za pozneje. 3 napačni poskusi na film na dan. Napake preverja AI sodnik (NVIDIA model za slike)."}, "sq": {"lead": "Çdo film ynë AI, çdo kuadër. Dalloni një gabim të AI (dorë me gishta të bashkuar, tenxhere me fytyrë, shishe që shkrihet), ndaleni videon, prekni vendin e saktë dhe shtypni “Gabim këtu”. Gjyqtari ynë AI kontrollon kuadrot rreth shënimit. Çdo gjetje e konfirmuar sjell zbritje në një porosi.", "hint": "Ndaleni te gabimi, prekni vendin e saktë në figurë, pastaj shtypni “Gabim këtu”.", "tap": "Prekni vendin e saktë të gabimit në figurë.", "checking": "Gjyqtari AI po kontrollon vendin e shënuar…", "ai_miss": "Gjyqtari AI nuk sheh gabim aty. Edhe {k} përpjekje sot për këtë film.", "already": "Këtë e keni gjetur tashmë.", "busy": "Gjyqtari AI është i zënë. Provoni pas një minute.", "open": "I paeksploruar", "rules": "Duhet një llogari falas. Një zbritje gabimi për porosi: përdoret e para më e mira, të tjerat mbeten për më vonë. 3 shënime të gabuara për film në ditë. Gabimet i kontrollon një gjyqtar AI (model vizioni i NVIDIA)."}, "bg": {"lead": "Всеки наш ИИ филм, всеки кадър. Забележете грешка на ИИ (ръка със слети пръсти, тенджера с лице, бутилка, която се топи), спрете, докоснете точното място и натиснете „Грешка тук“. Нашият ИИ съдия проверява кадрите около маркировката. Всяка потвърдена находка дава отстъпка за една поръчка.", "hint": "Спрете на грешката, докоснете точното място на картината и натиснете „Грешка тук“.", "tap": "Докоснете точното място на грешката на картината.", "checking": "ИИ съдията проверява маркираното място…", "ai_miss": "ИИ съдията не вижда грешка там. Още {k} опита днес за този филм.", "already": "Тази вече сте я открили.", "busy": "ИИ съдията е зает. Опитайте след минута.", "open": "Неизследван", "rules": "Нужен е безплатен профил. Една отстъпка за грешка на поръчка: първо се използва най-добрата, другите остават за по-късни поръчки. 3 грешни опита на филм на ден. Грешките се проверяват от ИИ съдия (модел за изображения на NVIDIA)."}, "zh": {"lead": "我们的每一部 AI 影片、每一帧画面。发现 AI 瑕疵（手指粘连的手、长着人脸的锅、正在融化的瓶子）时，暂停，点击瑕疵的准确位置，再点“这里有瑕疵”。我们的 AI 裁判会检查标记前后的画面。每个被确认的发现，一笔订单即可享受优惠。", "hint": "在瑕疵处暂停，点击画面上的准确位置，然后点“这里有瑕疵”。", "tap": "请点击画面上瑕疵的准确位置。", "checking": "AI 裁判正在检查您标记的位置……", "ai_miss": "AI 裁判在那里没有发现瑕疵。本片今天还可尝试 {k} 次。", "already": "这一处您已经找到过了。", "busy": "AI 裁判正忙，请一分钟后再试。", "open": "待发掘", "rules": "需要免费账户。每笔订单限用一个瑕疵优惠：优先使用最高的一个，其余留待以后的订单。每部影片每天可错标 3 次。瑕疵由 AI 裁判（NVIDIA 视觉模型）检查。"}};
  Object.keys(S2).forEach(function (l) { Object.keys(S2[l]).forEach(function (k) { S[l][k] = S2[l][k]; }); });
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
  function src(f, ext) { return (f.src === 'live' ? 'films/' : 'films/hunt/') + f.film + ext; }
  function badges(tiers) {
    if (!['1', '2', '3'].some(function (p) { return tiers[p] && tiers[p][1]; })) return [el('span', { 'class': 'bd t0' }, [t('open')])];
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
    else a.appendChild(el('a', { href: 'account.html?next=slophunt.html&lang=' + lang }, [t('login')]));
    var list = films.filter(function (f) { return (!cat || catOf(f.film) === cat) && (filt === 'all' || (f.tiers[filt] && f.tiers[filt][1])); });
    var g = $('#grid'); g.textContent = '';
    list.slice(0, lim).forEach(function (f) {
      var b = el('button', { 'class': 'card', type: 'button', onclick: function () { open(f); } }, [
        el('img', { src: src(f, '.jpg'), alt: '', loading: 'lazy' }),
        el('div', { 'class': 'tx' }, [el('h3', { text: title(f.film) }), el('div', { 'class': 'badges' }, badges(f.tiers)), el('div', { 'class': 'cat', text: catName(catOf(f.film)) })])]);
      g.appendChild(el('li', {}, [b]));
    });
    var m = $('#more'); m.hidden = list.length <= lim; m.textContent = t('more') + ' (' + Math.max(0, list.length - lim) + ')';
    if (cur) { $('#pT').textContent = title(cur.film); var pb = $('#pB'); pb.textContent = ''; badges(cur.tiers).forEach(function (x) { pb.appendChild(x); }); $('#mark').textContent = t('mark'); $('#close').textContent = t('close'); }
  }
  function load() {
    return fetch(API + '/slop/hunt', { credentials: 'same-origin' }).then(function (r) { return r.json(); }).then(function (j) {
      films = j.films.sort(function (a, b) { return (b.tiers['1'][1] - a.tiers['1'][1]) || (b.tiers['2'][1] - a.tiers['2'][1]); }); me = j.me || me;
      if (cur) cur = films.filter(function (f) { return f.film === cur.film; })[0] || cur; paint(); resume();
      var q = (location.search.match(/[?&]film=([a-z0-9_]+)/) || [])[1]; if (q && !open.done) { open.done = 1; var f = films.filter(function (x) { return x.film === q; })[0]; if (f) open(f); }
    });
  }
  var pd = $('#pd'), v = pd.querySelector('video'), msg = $('#pM'), ov = $('#ov'), dot = $('#dot'), mk = null, busy = false;
  // the picture inside the <video> box (letterboxed, object-fit: contain): marks are stored as 0..1 of the picture itself
  function pic() { var r = v.getBoundingClientRect(), vw = v.videoWidth || 16, vh = v.videoHeight || 9, s = Math.min(r.width / vw, r.height / vh), w = vw * s, h = vh * s;
    return { l: (r.width - w) / 2, t: (r.height - h) / 2, w: w, h: h }; }
  function place() {   // the tap layer covers the paused picture, except the bottom strip with the player controls
    var p = pic(); ov.style.left = p.l + 'px'; ov.style.top = p.t + 'px'; ov.style.width = p.w + 'px'; ov.style.height = Math.max(0, p.h - 48) + 'px'; ov.hidden = !cur || !v.paused;
    dot.hidden = !mk || !v.paused; if (mk) { dot.style.left = (p.l + mk.x * p.w) + 'px'; dot.style.top = (p.t + mk.y * p.h) + 'px'; } }
  v.addEventListener('play', function () { mk = null; place(); });
  ['pause', 'seeked', 'loadedmetadata'].forEach(function (e) { v.addEventListener(e, function () { if (mk && Math.abs((v.currentTime || 0) - mk.t) > .05 && !busy) mk = null; place(); }); });
  window.addEventListener('resize', place);
  ov.addEventListener('click', function (e) { var r = ov.getBoundingClientRect(), p = pic();
    mk = { x: Math.min(1, Math.max(0, (e.clientX - r.left) / p.w)), y: Math.min(1, Math.max(0, (e.clientY - r.top) / p.h)), t: v.currentTime || 0 }; place(); msg.className = 'msg'; msg.textContent = t('hint'); });
  function open(f, at) {
    cur = f; mk = null; msg.className = 'msg'; msg.textContent = t('hint'); paint(); $('#mark').disabled = false;
    if (pd.showModal) pd.showModal();
    if (at != null) v.addEventListener('loadedmetadata', function h() { v.removeEventListener('loadedmetadata', h); v.pause(); v.currentTime = at; });
    if (window.BDV) BDV.attach(v, src(f, '.mp4'), at == null); else { v.src = src(f, '.mp4'); if (at == null) v.play(); }
    place();
  }
  pd.addEventListener('close', function () { v.pause(); if (window.BDV) BDV.detach(v); v.removeAttribute('src'); v.load(); cur = null; mk = null; place(); });
  $('#close').addEventListener('click', function () { pd.close(); });
  function toLogin(m) {   // keep the mark, go to the account page (log in / create account), come back and send it
    try { sessionStorage.setItem('bd_hunt_mark', JSON.stringify({ film: cur.film, t: m.t, x: m.x, y: m.y, at: Date.now() })); } catch (e) {}
    location.href = 'account.html?next=slophunt.html&lang=' + lang;
  }
  function resume() {
    var p = null; try { p = JSON.parse(sessionStorage.getItem('bd_hunt_mark') || 'null'); } catch (e) {}
    if (!p || !me.email || resume.done) return; resume.done = 1; try { sessionStorage.removeItem('bd_hunt_mark'); } catch (e) {}
    if (Date.now() - p.at > 3600e3) return; var f = films.filter(function (x) { return x.film === p.film; })[0]; if (!f) return;
    open(f, p.t); var tries = 0;
    (function wait() {   // the player may seek more than once while it loads: send the mark once the picture stands at the marked time
      if (v.readyState >= 2 && Math.abs((v.currentTime || 0) - p.t) < .2) { v.pause(); mk = { x: p.x, y: p.y, t: p.t }; place(); return claim(); }
      if (v.readyState >= 1 && Math.abs((v.currentTime || 0) - p.t) >= .2 && !v.seeking) { v.pause(); v.currentTime = p.t; }
      if (++tries < 100) setTimeout(wait, 150);
    })();
  }
  function claim() {
    var m = mk; busy = true; $('#mark').disabled = true; msg.className = 'msg'; msg.textContent = t('checking');
    post('/slop/claim', { film: cur.film, t: Math.round(m.t * 100) / 100, x: Math.round(m.x * 1000) / 1000, y: Math.round(m.y * 1000) / 1000 }).then(function (j) {
      busy = false; $('#mark').disabled = false;
      if (j._code === 401) { me.email = null; return toLogin(m); }
      if (j._code !== 200) { msg.textContent = t('e_x'); return; }
      cur.tiers = j.tiers; films.forEach(function (f) { if (f.film === cur.film) f.tiers = j.tiers; });
      if (j.hit) { msg.className = 'msg win'; msg.textContent = t('hit' + j.pct) + (lang === 'en' && j.what ? ' ' + j.what : ''); me.credit_pct = j.credit_pct; }
      else if (j.busy) msg.textContent = t('busy');
      else if (j.already) msg.textContent = t('already');
      else { msg.className = 'msg'; msg.textContent = (j.limit || !j.left) ? t('limit') : t(j.ai ? 'ai_miss' : 'miss', { k: j.left }); }
      paint();
    }).catch(function () { busy = false; $('#mark').disabled = false; msg.textContent = t('e_x'); });
  }
  $('#mark').addEventListener('click', function () {
    if (!cur || busy) return; if (!v.paused) v.pause();
    if (!mk || Math.abs((v.currentTime || 0) - mk.t) > .05) { mk = null; place(); msg.className = 'msg'; msg.textContent = t('tap'); return; }
    if (!me.email) return toLogin(mk);
    claim();
  });
  [].forEach.call(document.querySelectorAll('.chip'), function (b) { b.addEventListener('click', function () { filt = b.dataset.f; lim = 24; paint(); }); });
  $('#cat').addEventListener('change', function () { cat = this.value; lim = 24; paint(); });
  $('#more').addEventListener('click', function () { lim += 24; paint(); });
  $('#lang').addEventListener('change', function () { lang = this.value; try { localStorage.setItem('bd_lang', lang); } catch (e) {} paint(); });
  paint(); load();
})();
