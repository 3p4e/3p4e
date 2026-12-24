/* v5 additions and overrides, all 8 languages. Written for this page; needs a native-speaker pass before launch.
   Film titles, FAQ, package lines and legal text are NOT here: they are the studio's existing text, loaded from data/i18n_<lang>.json. */
window.BD5={
 en:{lede:'None of these clips was filmed. They play behind the page in random order, whatever you scroll.',cue:'Scroll','nav.make':'What you get','nav.cta':'Order a pilot',
  'bg.now':'Now playing','bg.pause':'Pause background films','bg.play':'Play background films','bg.next':'Next film','hero.films':'Watch all films',
  'g.all':'All','g.close':'Close','g.more':'Show more','g.of':'of','hm.eye':'How it’s made','hm.h1':'Made,','hm.h2':'not filmed.','faq.cta':'Still have a question?'},
 mk:{lede:'Ниеден од овие клипови не е снимен. Се пуштаат во позадина по случаен редослед, без оглед на скролот.',cue:'Скролај',
  'bg.now':'Се пушта','bg.pause':'Паузирај ги филмовите во позадина','bg.play':'Пушти ги филмовите во позадина','bg.next':'Следен филм','hero.films':'Погледни ги сите филмови',
  'g.all':'Сите','g.close':'Затвори','g.more':'Прикажи повеќе','g.of':'од','hm.eye':'Како се прави','hm.h1':'Направено,','hm.h2':'не снимено.','faq.cta':'Имате друго прашање?'},
 sq:{lede:'Asnjë nga këto klipe nuk është xhiruar. Luhen në sfond me radhë të rastësishme, pavarësisht nga lëvizja juaj.',
  'bg.now':'Po luhet','bg.pause':'Pusho filmat në sfond','bg.play':'Luaj filmat në sfond','bg.next':'Filmi tjetër','hero.films':'Shiko të gjithë filmat',
  'g.all':'Të gjitha','g.close':'Mbyll','g.more':'Shfaq më shumë','g.of':'nga','hm.eye':'Si bëhet','hm.h1':'Krijuar,','hm.h2':'jo i xhiruar.','faq.cta':'Keni ende një pyetje?'},
 sr:{lede:'Nijedan od ovih klipova nije snimljen. Puštaju se u pozadini nasumičnim redom, bez obzira na skrolovanje.',
  'bg.now':'Trenutno se pušta','bg.pause':'Pauziraj filmove u pozadini','bg.play':'Pusti filmove u pozadini','bg.next':'Sledeći film','hero.films':'Pogledaj sve filmove',
  'g.all':'Svi','g.close':'Zatvori','g.more':'Prikaži više','g.of':'od','hm.eye':'Kako se pravi','hm.h1':'Napravljeno,','hm.h2':'ne snimljeno.','faq.cta':'Imate još pitanja?'},
 hr:{lede:'Nijedan od ovih klipova nije snimljen. Reproduciraju se u pozadini nasumičnim redoslijedom, bez obzira na skrolanje.',
  'bg.now':'Trenutno se reproducira','bg.pause':'Pauziraj filmove u pozadini','bg.play':'Pokreni filmove u pozadini','bg.next':'Sljedeći film','hero.films':'Pogledaj sve filmove',
  'g.all':'Svi','g.close':'Zatvori','g.more':'Prikaži više','g.of':'od','hm.eye':'Kako nastaje','hm.h1':'Napravljeno,','hm.h2':'ne snimljeno.','faq.cta':'Imate još pitanja?'},
 sl:{lede:'Nobeden od teh posnetkov ni bil posnet. V ozadju se predvajajo v naključnem vrstnem redu, ne glede na drsenje.',
  'bg.now':'Zdaj predvaja','bg.pause':'Ustavi filme v ozadju','bg.play':'Predvajaj filme v ozadju','bg.next':'Naslednji film','hero.films':'Oglejte si vse filme',
  'g.all':'Vsi','g.close':'Zapri','g.more':'Pokaži več','g.of':'od','hm.eye':'Kako nastane','hm.h1':'Narejeno,','hm.h2':'ne posneto.','faq.cta':'Imate še vprašanje?'},
 bg:{lede:'Нито един от тези клипове не е заснет. Пускат се във фона в случаен ред, независимо от скролването.',
  'bg.now':'Сега се пуска','bg.pause':'Пауза на филмите във фона','bg.play':'Пусни филмите във фона','bg.next':'Следващ филм','hero.films':'Гледайте всички филми',
  'g.all':'Всички','g.close':'Затвори','g.more':'Покажи още','g.of':'от','hm.eye':'Как се прави','hm.h1':'Създадено,','hm.h2':'не заснето.','faq.cta':'Имате още въпрос?'},
 zh:{lede:'这些片段没有一个是实拍的。无论您怎样滚动，它们都在背景中随机播放。',
  'bg.now':'正在播放','bg.pause':'暂停背景影片','bg.play':'播放背景影片','bg.next':'下一部','hero.films':'观看全部影片',
  'g.all':'全部','g.close':'关闭','g.more':'显示更多','g.of':'/','hm.eye':'制作过程','hm.h1':'制作而成，','hm.h2':'而非实拍。','faq.cta':'还有疑问？'}
};
/* copy that referred to the removed scroll film */
(function(){
 const X={
  en:['Skip to content','Made to your script, from the first frame to the last.'],
  mk:['Прескокни до содржина','Направено според вашиот сценарио, од првиот до последниот кадар.'],
  sq:['Kalo te përmbajtja','Bërë sipas skenarit tuaj, nga kuadri i parë te i fundit.'],
  sr:['Preskoči na sadržaj','Izrađen prema vašem scenariju, od prvog do poslednjeg kadra.'],
  hr:['Preskoči na sadržaj','Izrađen prema vašem scenariju, od prvog do posljednjeg kadra.'],
  sl:['Preskoči na vsebino','Izdelan po vašem scenariju, od prvega do zadnjega kadra.'],
  bg:['Към съдържанието','Направен по вашия сценарий, от първия до последния кадър.'],
  zh:['跳到内容','按您的脚本制作，从第一帧到最后一帧。']};
 for(const l in X){BD5[l].skip=X[l][0];BD5[l]['d.l1e']=X[l][1]}
})();
