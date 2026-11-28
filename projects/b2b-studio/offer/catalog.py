# Package catalogue for the pitch-page configurator and the offer PDF (owner-approved spec, 2026-11-28).
# One option model per package (p1 Pilot, p2 Launch, p3 Monthly, b1..b6 sector packages) and the free "Custom offer" catalogue.
# Reference prices are written for the Serbian market (sr); every other page language is scaled from
# launch/site_work/prices_by_lang.json so that, in every language:
#   Minimum preset = bottom of the range shown on the page (locked, cannot go lower)
#   Full preset    = top of the range, exactly (rounding remainder goes to one "balancer" option of the Full preset)
#   extras above the range are allowed.
# Packages sold per unit (Monthly: per month, Apartment staging: per apartment, Interiors: per space) show the range per unit;
# the order total is per-unit price x units (Monthly: minimum 3 months).
#   python3 catalog.py            -> writes catalog.json next to this file and prints the preset check table
import os, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
PRICES = os.path.join(HERE, "..", "launch", "site_work", "prices_by_lang.json")
LANGS = ["mk", "sr", "sq", "sl", "en", "zh"]
def L(mk, sr, sq, sl, en, zh): return dict(mk=mk, sr=sr, sq=sq, sl=sl, en=en, zh=zh)

# ------------------------------------------------------------------ shared option labels
LBL = dict(
 formats=L("Дополнителни формати 1:1 + 4:5", "Dodatni formati 1:1 + 4:5", "Formate shtesë 1:1 + 4:5", "Dodatna formata 1:1 + 4:5", "Extra formats 1:1 + 4:5", "额外画幅 1:1 + 4:5"),
 lang=L("Дополнителни јазици (глас + текст на екран)", "Dodatni jezici (glas + tekst na ekranu)", "Gjuhë shtesë (zë + tekst në ekran)", "Dodatni jeziki (glas + besedilo na zaslonu)", "Extra languages (voice-over + on-screen text)", "额外语言（配音 + 屏幕文字）"),
 subs=L("Вградени титлови (по јазик)", "Ugrađeni titlovi (po jeziku)", "Titra të integruara (për gjuhë)", "Vžgani podnapisi (na jezik)", "Burned-in subtitles (per language)", "内嵌字幕（每种语言）"),
 rev=L("Дополнителна рунда корекции", "Dodatna runda izmena", "Raund shtesë korrigjimesh", "Dodatni krog popravkov", "Extra revision round", "额外修改轮次"),
 express=L("Експресна испорака (5 работни дена)", "Ekspresna isporuka (5 radnih dana)", "Dorëzim ekspres (5 ditë pune)", "Hitra dostava (5 delovnih dni)", "Express delivery (5 working days)", "加急交付（5个工作日）"),
 rights=L("Проширени права: ТВ / надворешно / кино", "Proširena prava: TV / outdoor / bioskop", "Të drejta të zgjeruara: TV / ambient i jashtëm / kinema", "Razširjene pravice: TV / zunanje oglaševanje / kino", "Extended rights: TV / outdoor / cinema", "扩展使用权：电视 / 户外 / 影院"),
 logo=L("Анимирано лого на почеток/крај", "Animirani logo na početku/kraju", "Logo e animuar në hyrje/dalje", "Animiran logotip na začetku/koncu", "Custom animated logo intro/outro", "定制片头/片尾动态标志"),
 kv=L("Клучни визуели / фотографии (10)", "Ključni vizueli / fotografije (10)", "Vizuale kryesore / foto (10)", "Ključne podobe / fotografije (10)", "Key visuals / stills (10)", "主视觉 / 静帧图片（10张）"),
 clips=L("Кратки клипови за мрежи 6–10 сек. (пакет од 5)", "Kratki klipovi za mreže 6–10 sek. (paket od 5)", "Klipe të shkurtra për rrjete 6–10 sek. (paketë prej 5)", "Kratki posnetki za omrežja 6–10 s (paket 5)", "Short social clips 6–10 s (pack of 5)", "社交媒体短视频 6–10秒（5条一组）"),
 spots=L("Дополнителни спотови 15 сек.", "Dodatni spotovi 15 sek.", "Spote shtesë 15 sek.", "Dodatni spoti 15 s", "Extra spots 15 s", "额外15秒广告片"),
)
YESNO = None   # toggles are rendered as a switch

# ------------------------------------------------------------------ helpers to declare options
# price values are Serbian-market reference EUR; type: toggle | qty | choice | pct | tags
def tog(id, price, label=None, once=False): return dict(id=id, type="toggle", price=price, label=label or LBL[id], once=once)
def qty(id, price, mx, label=None, mn=0, once=False, tags=None): return dict(id=id, type="qty", price=price, min=mn, max=mx, label=label or LBL[id], once=once, tags=tags)
def cho(id, label, choices): return dict(id=id, type="choice", label=label, choices=[dict(id=c[0], price=c[1], label=c[2]) for c in choices])
def pct(id, p): return dict(id=id, type="pct", pct=p, label=LBL[id], once=True)
def sec(n): return L(f"{n} сек.", f"{n} sek.", f"{n} sek.", f"{n} s", f"{n} s", f"{n}秒")
def secinc(n): return L(f"{n} сек. (вклучено)", f"{n} sek. (uključeno)", f"{n} sek. (përfshirë)", f"{n} s (vključeno)", f"{n} s (included)", f"{n}秒（已含）")
LEN = L("Должина на филмот", "Dužina filma", "Kohëzgjatja e filmit", "Dolžina filma", "Film length", "影片时长")

# occasions for the seasonal spots (information for the brief, no price)
OCC = [("ny", L("Нова година", "Nova godina", "Viti i Ri", "Novo leto", "New Year", "新年")),
       ("xmas", L("Божиќ", "Božić", "Krishtlindje", "Božič", "Christmas", "圣诞节")),
       ("easter", L("Велигден", "Uskrs", "Pashkë", "Velika noč", "Easter", "复活节")),
       ("bajram", L("Бајрам", "Bajram", "Bajram", "Bajram", "Eid", "开斋节")),
       ("summer", L("Лето", "Leto", "Verë", "Poletje", "Summer", "夏季")),
       ("school", L("Враќање на училиште", "Povratak u školu", "Kthimi në shkollë", "Nazaj v šolo", "Back to school", "开学季")),
       ("bf", L("Black Friday", "Black Friday", "Black Friday", "Black Friday", "Black Friday", "黑色星期五")),
       ("local", L("Локални празници", "Lokalni praznici", "Festa lokale", "Lokalni prazniki", "Local holidays", "当地节日"))]

def common(f=250, lang=350, subs=150, rev=200, rights=600, logo=None, kv=None, clips=None):
    o = []
    if clips: o.append(qty("clips", clips, 6))
    o += [tog("formats", f), qty("lang", lang, 5), qty("subs", subs, 6)]
    if logo: o.append(tog("logo", logo))
    if kv: o.append(tog("kv", kv))
    o += [qty("rev", rev, 3), pct("express", 20), tog("rights", rights, once=True)]
    return o

# ------------------------------------------------------------------ packages
U_MONTH = dict(id="months", min=3, max=12, label=L("Број на месеци", "Broj meseci", "Numri i muajve", "Število mesecev", "Number of months", "月数"),
               unit=L("месец", "mesec", "muaj", "mesec", "month", "月"))
U_APT = dict(id="apartments", min=1, max=20, label=L("Број на станови", "Broj stanova", "Numri i apartamenteve", "Število stanovanj", "Number of apartments", "公寓数量"),
             unit=L("стан", "stan", "apartament", "stanovanje", "apartment", "套"))
U_SPACE = dict(id="spaces", min=1, max=10, label=L("Број на простори", "Broj prostora", "Numri i hapësirave", "Število prostorov", "Number of spaces", "空间数量"),
               unit=L("простор", "prostor", "hapësirë", "prostor", "space", "个空间"))

INC_STD = L("глас на 1 јазик · лиценцирана музика · завршна карта со лого · 2 рунди корекции · права за веб и социјални мрежи",
            "glas na 1 jeziku · licencirana muzika · završna karta sa logom · 2 runde izmena · prava za web i društvene mreže",
            "zë në 1 gjuhë · muzikë e licencuar · kartë fundore me logo · 2 raunde korrigjimesh · të drejta për web dhe rrjete sociale",
            "glas v 1 jeziku · licencirana glasba · zaključna kartica z logotipom · 2 kroga popravkov · pravice za splet in družbena omrežja",
            "voice-over in 1 language · licensed music · logo end card · 2 revision rounds · web + social media rights",
            "1种语言配音 · 正版授权音乐 · 品牌标志片尾 · 2轮修改 · 网站及社交媒体使用权")

PK = {}
PK["p1"] = dict(name=L("Пилот", "Pilot", "Pilot", "Pilot", "Pilot", "试点影片"), per=None,
  inc=[L("1 филм 20–30 сек. (16:9 + 9:16)", "1 film 20–30 sek. (16:9 + 9:16)", "1 film 20–30 sek. (16:9 + 9:16)", "1 film 20–30 s (16:9 + 9:16)", "1 film 20–30 s (16:9 + 9:16)", "1部20–30秒影片（16:9 + 9:16）"),
       L("повик за акција", "poziv na akciju", "thirrje për veprim", "poziv k dejanju", "call to action", "行动号召"), INC_STD],
  opts=[cho("len", LEN, [("30", 0, secinc("20–30")), ("45", 150, sec(45)), ("60", 300, sec(60))]),
        qty("spots", 150, 5, label=L("Кратки верзии 15 сек. од истиот филм", "Kratke verzije 15 sek. od istog filma", "Versione të shkurtra 15 sek. nga i njëjti film", "Kratke različice 15 s istega filma", "Cut-downs 15 s from the same film", "同片15秒精简版")),
        ] + common(f=100, lang=150, subs=50, rev=100, rights=250, logo=100, kv=100),
  rec=dict(len="45", formats=1), full=dict(len="45", formats=1, subs=1), bal="len")
PK["p2"] = dict(name=L("Лансирање", "Lansiranje", "Lansim", "Lansiranje", "Launch", "新品发布"), per=None,
  inc=[L("главен филм 45 сек. (16:9 + 9:16)", "glavni film 45 sek. (16:9 + 9:16)", "film kryesor 45 sek. (16:9 + 9:16)", "glavni film 45 s (16:9 + 9:16)", "hero film 45 s (16:9 + 9:16)", "45秒主片（16:9 + 9:16）"),
       L("3 спота 15 сек.", "3 spota 15 sek.", "3 spote 15 sek.", "3 spoti 15 s", "3 spots 15 s", "3支15秒广告片"),
       L("10 кратки клипови за мрежи", "10 kratkih klipova za mreže", "10 klipe të shkurtra për rrjete", "10 kratkih posnetkov za omrežja", "10 short social clips", "10条社交媒体短视频"), INC_STD],
  opts=[cho("len", LEN, [("45", 0, secinc(45)), ("60", 300, sec(60)), ("90", 700, sec(90))]), qty("spots", 300, 9), qty("clips", 300, 6)]
       + [tog("formats", 250), qty("lang", 350, 5), qty("subs", 150, 6), tog("logo", 250), tog("kv", 300), qty("rev", 200, 3), pct("express", 20), tog("rights", 600, once=True)],
  rec=dict(len="60", spots=1, formats=1), full=dict(len="60", spots=2, clips=1, formats=1, subs=1, kv=1), bal="kv")
PK["p3"] = dict(name=L("Месечна содржина", "Mesečni sadržaj", "Përmbajtje mujore", "Mesečna vsebina", "Monthly content", "月度内容"), per=U_MONTH,
  inc=[L("6 нови клипови месечно (16:9 + 9:16)", "6 novih klipova mesečno (16:9 + 9:16)", "6 klipe të reja në muaj (16:9 + 9:16)", "6 novih posnetkov na mesec (16:9 + 9:16)", "6 new clips a month (16:9 + 9:16)", "每月6条新短视频（16:9 + 9:16）"),
       L("минимум 3 месеци", "minimum 3 meseca", "minimumi 3 muaj", "najmanj 3 mesece", "minimum 3 months", "最短3个月"), INC_STD],
  opts=[qty("more", 60, 10, label=L("Дополнителни клипови месечно", "Dodatni klipovi mesečno", "Klipe shtesë në muaj", "Dodatni posnetki na mesec", "Extra clips per month", "每月额外短视频")),
        tog("film", 250, label=L("1 подолг филм 30 сек. месечно", "1 duži film 30 sek. mesečno", "1 film më i gjatë 30 sek. në muaj", "1 daljši film 30 s na mesec", "1 longer 30 s film per month", "每月1部30秒影片")),
        tog("plan", 80, label=L("Месечен распоред за објава + текстови", "Mesečni plan objava + tekstovi", "Plan mujor publikimi + tekste", "Mesečni načrt objav + besedila", "Monthly publishing plan + captions", "每月发布计划 + 文案")),
        tog("formats", 100), qty("lang", 100, 5), qty("subs", 50, 6), qty("rev", 100, 3), pct("express", 20), tog("rights", 250, once=True)],
  rec=dict(more=2, plan=1), full=dict(more=2, film=1, formats=1, plan=1), bal="plan")
PK["b1"] = dict(name=L("Девелопер", "Developer", "Zhvillues", "Investitor", "Developer", "房地产开发商"), per=None,
  inc=[L("тајмлапс на градбата 30 сек., од ископ до клучеви", "tajmlaps izgradnje 30 sek., od iskopa do ključeva", "timelapse i ndërtimit 30 sek., nga gërmimi deri te çelësat", "časovni zamik gradnje 30 s, od izkopa do ključev", "construction timelapse 30 s, from excavation to keys", "30秒施工延时影片，从开挖到交房"),
       L("продажен филм 45 сек. за станови пред изградба", "prodajni film 45 sek. za stanove pre izgradnje", "film shitjeje 45 sek. për apartamente para ndërtimit", "prodajni film 45 s za stanovanja pred gradnjo", "sales film 45 s for off-plan apartments", "45秒期房销售影片"),
       L("формати за огласи, мрежи и продажна канцеларија", "formati za oglase, mreže i prodajnu kancelariju", "formate për reklama, rrjete dhe zyrë shitjesh", "formati za oglase, omrežja in prodajno pisarno", "formats for ads, social media and the sales office", "适用于广告、社交媒体和售楼处的画幅"), INC_STD],
  opts=[cho("len", L("Должина на продажниот филм", "Dužina prodajnog filma", "Kohëzgjatja e filmit të shitjes", "Dolžina prodajnega filma", "Sales film length", "销售影片时长"), [("45", 0, secinc(45)), ("60", 300, sec(60)), ("90", 700, sec(90))]),
        qty("interior", 400, 6, label=L("Филм низ внатрешноста (по тип стан)", "Film kroz enterijer (po tipu stana)", "Film brenda apartamentit (për tip)", "Sprehod po notranjosti (na tip stanovanja)", "Interior walk-through film (per apartment type)", "户型室内漫游影片（每种户型）")),
        tog("location", 600, label=L("Филм за локацијата и околината", "Film o lokaciji i okruženju", "Film për vendndodhjen dhe lagjen", "Film o lokaciji in okolici", "Location and neighbourhood film", "区位与周边环境影片")),
        qty("updates", 300, 6, label=L("Тајмлапс ажурирање за фаза на градба", "Tajmlaps ažuriranje po fazi izgradnje", "Përditësim timelapse për fazë ndërtimi", "Posodobitev časovnega zamika po fazi gradnje", "Timelapse update per construction phase", "施工阶段延时更新（每阶段）")),
        tog("loop", 500, label=L("Видео-луп 2 мин. за екран во продажната канцеларија", "Video-luk 2 min. za ekran u prodajnoj kancelariji", "Video në qark 2 min. për ekranin e zyrës së shitjeve", "Video zanka 2 min za zaslon v prodajni pisarni", "2-min screen loop for the sales office", "售楼处屏幕2分钟循环视频")),
        qty("clips", 300, 6), tog("formats", 250), qty("lang", 350, 5), qty("subs", 150, 6), tog("kv", 300), qty("rev", 200, 3), pct("express", 20), tog("rights", 600, once=True)],
  rec=dict(len="60", interior=1, location=1), full=dict(len="60", interior=2, location=1, loop=1, clips=1, formats=1, subs=1), bal="loop")
PK["b2"] = dict(name=L("Опремување станови", "Opremanje stanova", "Mobilim apartamentesh", "Opremljanje stanovanj", "Apartment staging", "公寓软装展示"), per=U_APT,
  inc=[L("видео од празен до опремен стан 15–20 сек. (16:9 + 9:16)", "video od praznog do opremljenog stana 15–20 sek. (16:9 + 9:16)", "video nga apartamenti bosh në të mobiluar 15–20 sek. (16:9 + 9:16)", "video od praznega do opremljenega stanovanja 15–20 s (16:9 + 9:16)", "empty-to-furnished video 15–20 s (16:9 + 9:16)", "15–20秒空房到精装视频（16:9 + 9:16）"),
       L("од фотографиите на вашиот стан, до 3 простории", "od fotografija vašeg stana, do 3 prostorije", "nga fotot e apartamentit tuaj, deri në 3 dhoma", "iz fotografij vašega stanovanja, do 3 prostori", "made from your apartment photos, up to 3 rooms", "根据贵方公寓照片制作，最多3个房间"),
       L("лиценцирана музика · лого · 2 рунди корекции · права за веб и мрежи", "licencirana muzika · logo · 2 runde izmena · prava za web i mreže", "muzikë e licencuar · logo · 2 raunde korrigjimesh · të drejta për web dhe rrjete", "licencirana glasba · logotip · 2 kroga popravkov · pravice za splet in omrežja", "licensed music · logo · 2 revision rounds · web + social rights", "正版音乐 · 标志 · 2轮修改 · 网站及社交媒体使用权")],
  opts=[qty("rooms", 40, 5, label=L("Дополнителни простории", "Dodatne prostorije", "Dhoma shtesë", "Dodatni prostori", "Extra rooms", "额外房间")),
        cho("style", L("Стил на опремување", "Stil opremanja", "Stili i mobilimit", "Slog opreme", "Furnishing style", "软装风格"),
            [("modern", 0, L("Модерен (вклучено)", "Moderan (uključeno)", "Modern (përfshirë)", "Sodoben (vključeno)", "Modern (included)", "现代（已含）")),
             ("scandi", 0, L("Скандинавски", "Skandinavski", "Skandinav", "Skandinavski", "Scandinavian", "北欧")),
             ("classic", 0, L("Класичен", "Klasičan", "Klasik", "Klasičen", "Classic", "古典")),
             ("premium", 60, L("Премиум / луксуз", "Premium / luksuz", "Premium / luks", "Premium / luksuz", "Premium / luxury", "高端奢华"))]),
        tog("night", 80, label=L("Дневна + ноќна верзија", "Dnevna + noćna verzija", "Version ditë + natë", "Dnevna + nočna različica", "Day + night version", "日景 + 夜景版本")),
        tog("split", 60, label=L("Пред/потоа на поделен екран", "Pre/posle na podeljenom ekranu", "Para/pas në ekran të ndarë", "Prej/potem na deljenem zaslonu", "Before/after split screen", "前后对比分屏")),
        tog("fly", 120, label=L("3Д прелет низ основата", "3D prelet kroz osnovu", "Fluturim 3D mbi planimetrinë", "3D prelet tlorisa", "3D floor-plan fly-through", "3D户型图穿梭")),
        qty("lang", 60, 5, label=L("Глас на јазик", "Glas na jeziku", "Zë në gjuhë", "Glas v jeziku", "Voice-over (per language)", "配音（每种语言）")),
        qty("rev", 50, 3), pct("express", 20)],
  rec=dict(rooms=1, night=1), full=dict(rooms=2, style="premium", night=1, split=1, fly=1), bal="fly")
PK["b3"] = dict(name=L("Ентериер и реновирање", "Enterijer i renoviranje", "Interiere dhe rinovim", "Interier in prenova", "Interiors and renovation", "室内设计与翻新"), per=U_SPACE,
  inc=[L("пред и потоа во еден тајмлапс 20–30 сек. (16:9 + 9:16)", "pre i posle u jednom tajmlapsu 20–30 sek. (16:9 + 9:16)", "para dhe pas në një timelapse 20–30 sek. (16:9 + 9:16)", "prej in potem v enem časovnem zamiku 20–30 s (16:9 + 9:16)", "before and after in one timelapse 20–30 s (16:9 + 9:16)", "20–30秒前后对比延时影片（16:9 + 9:16）"),
       L("од голи ѕидови до готов простор, од вашите фотографии", "od golih zidova do gotovog prostora, iz vaših fotografija", "nga muret e zhveshura te hapësira e gatshme, nga fotot tuaja", "od golih sten do končanega prostora, iz vaših fotografij", "from bare walls to a finished space, from your photos", "从毛坯到完工，基于贵方照片"),
       L("лиценцирана музика · лого · 2 рунди корекции · права за веб и мрежи", "licencirana muzika · logo · 2 runde izmena · prava za web i mreže", "muzikë e licencuar · logo · 2 raunde korrigjimesh · të drejta për web dhe rrjete", "licencirana glasba · logotip · 2 kroga popravkov · pravice za splet in omrežja", "licensed music · logo · 2 revision rounds · web + social rights", "正版音乐 · 标志 · 2轮修改 · 网站及社交媒体使用权")],
  opts=[cho("len", LEN, [("30", 0, secinc("20–30")), ("45", 150, sec(45))]),
        qty("angles", 100, 5, label=L("Дополнителни агли / простории во проектот", "Dodatni uglovi / prostorije u projektu", "Kënde / dhoma shtesë në projekt", "Dodatni koti / prostori v projektu", "Extra angles / rooms in the project", "项目额外角度 / 房间")),
        tog("variants", 150, label=L("2 алтернативни изгледи (материјали, бои)", "2 alternativna izgleda (materijali, boje)", "2 pamje alternative (materiale, ngjyra)", "2 alternativna videza (materiali, barve)", "2 alternative looks (materials, colours)", "2种备选效果（材质、配色）")),
        tog("light", 100, label=L("Верзија со вечерно осветлување", "Verzija sa večernjim osvetljenjem", "Version me ndriçim mbrëmjeje", "Različica z večerno osvetlitvijo", "Evening lighting version", "夜间灯光版本")),
        tog("close", 150, label=L("Детали одблизу (кујна, мебел, материјали)", "Detalji izbliza (kuhinja, nameštaj, materijali)", "Detaje nga afër (kuzhinë, mobilje, materiale)", "Detajli od blizu (kuhinja, pohištvo, materiali)", "Close-ups (kitchen, furniture, materials)", "细节特写（厨房、家具、材质）")),
        tog("formats", 100), qty("lang", 100, 5, label=L("Глас на јазик", "Glas na jeziku", "Zë në gjuhë", "Glas v jeziku", "Voice-over (per language)", "配音（每种语言）")), qty("subs", 50, 6), qty("rev", 100, 3), pct("express", 20), tog("rights", 250, once=True)],
  rec=dict(len="45", angles=1, variants=1), full=dict(len="45", angles=2, variants=1, light=1, close=1, subs=1), bal="close")
PK["b4"] = dict(name=L("Тајмлапс проект", "Tajmlaps projekta", "Timelapse i projektit", "Projektni timelapse", "Project timelapse", "项目延时摄影"), per=None,
  inc=[L("тајмлапс фаза по фаза 30 сек., со вашето лого", "tajmlaps faza po faza 30 sek., sa vašim logom", "timelapse fazë pas faze 30 sek., me logon tuaj", "časovni zamik po fazah 30 s, z vašim logotipom", "phase-by-phase timelapse 30 s, with your logo", "30秒分阶段延时影片，带贵方标志"),
       L("централи, патишта, дворови, продавници, саемски штандови", "elektrane, putevi, dvorišta, prodavnice, sajamski štandovi", "centrale, rrugë, oborre, dyqane, stenda panairesh", "elektrarne, ceste, vrtovi, trgovine, sejemski razstavni prostori", "plants, roads, gardens, shop fit-outs, exhibition stands", "电站、道路、园林、门店装修、展会展台"), INC_STD],
  opts=[cho("len", LEN, [("30", 0, secinc(30)), ("45", 250, sec(45)), ("60", 500, sec(60))]),
        qty("miles", 200, 6, label=L("Дополнителни фази / ажурирања", "Dodatne faze / ažuriranja", "Faza / përditësime shtesë", "Dodatne faze / posodobitve", "Extra phases / milestone updates", "额外阶段 / 里程碑更新")),
        tog("aerial", 300, label=L("Воздушен приказ + анимирана мапа", "Pogled iz vazduha + animirana mapa", "Pamje ajrore + hartë e animuar", "Pogled iz zraka + animiran zemljevid", "Aerial establishing shot + map animation", "航拍开场 + 动态地图")),
        tog("data", 200, label=L("Податоци на екран (датуми, km, MW, m²)", "Podaci na ekranu (datumi, km, MW, m²)", "Të dhëna në ekran (data, km, MW, m²)", "Podatki na zaslonu (datumi, km, MW, m²)", "On-screen data (dates, km, MW, m²)", "屏幕数据（日期、公里、兆瓦、平方米）")),
        tog("show", 400, label=L("Филм за завршениот проект 30 сек.", "Film o završenom projektu 30 sek.", "Film për projektin e përfunduar 30 sek.", "Film o končanem projektu 30 s", "Finished-project showcase film 30 s", "30秒竣工展示影片")),
        tog("formats", 150), qty("lang", 150, 5), qty("subs", 100, 6), qty("rev", 150, 3), pct("express", 20), tog("rights", 400, once=True)],
  rec=dict(len="45", miles=1, aerial=1), full=dict(len="60", miles=2, aerial=1, data=1, formats=1, lang=1), bal="aerial")
PK["b5"] = dict(name=L("Сезонска кампања", "Sezonska kampanja", "Fushatë sezonale", "Sezonska kampanja", "Seasonal campaign", "季节性营销活动"), per=None,
  inc=[L("1 рекламен филм за брендот 30 сек. (16:9 + 9:16)", "1 reklamni film brenda 30 sek. (16:9 + 9:16)", "1 film reklamues i markës 30 sek. (16:9 + 9:16)", "1 oglasni film blagovne znamke 30 s (16:9 + 9:16)", "1 brand commercial 30 s (16:9 + 9:16)", "1部30秒品牌广告片（16:9 + 9:16）"),
       L("3 сезонски спота 15 сек.", "3 sezonska spota 15 sek.", "3 spote sezonale 15 sek.", "3 sezonski spoti 15 s", "3 seasonal spots 15 s", "3支15秒节日广告片"), INC_STD],
  opts=[cho("len", L("Должина на рекламниот филм", "Dužina reklamnog filma", "Kohëzgjatja e filmit reklamues", "Dolžina oglasnega filma", "Brand commercial length", "品牌广告片时长"), [("30", 0, secinc(30)), ("45", 400, sec(45)), ("60", 800, sec(60))]),
        tog("factory", 900, label=L("Филм од производството / фабриката 45 сек.", "Film iz proizvodnje / fabrike 45 sek.", "Film nga prodhimi / fabrika 45 sek.", "Film iz proizvodnje / tovarne 45 s", "Production / factory film 45 s", "45秒生产 / 工厂影片")),
        tog("store", 700, label=L("Филм од продавницата / салонот 30 сек.", "Film iz prodavnice / salona 30 sek.", "Film nga dyqani / salloni 30 sek.", "Film iz trgovine / salona 30 s", "Store / showroom film 30 s", "30秒门店 / 展厅影片")),
        qty("spots", 300, 9, label=L("Дополнителни сезонски спотови 15 сек.", "Dodatni sezonski spotovi 15 sek.", "Spote sezonale shtesë 15 sek.", "Dodatni sezonski spoti 15 s", "Extra seasonal spots 15 s", "额外15秒节日广告片"), tags="occ"),
        qty("clips", 300, 6),
        tog("formats", 250), qty("lang", 350, 5), qty("subs", 150, 6),
        qty("products", 150, 6, label=L("Прикажани производи (5 вклучени), +5", "Prikazani proizvodi (5 uključeno), +5", "Produkte të shfaqura (5 të përfshira), +5", "Prikazani izdelki (5 vključenih), +5", "Products shown (5 included), +5", "展示产品（含5款），每增加5款")),
        tog("logo", 250), tog("kv", 300), qty("rev", 200, 3), pct("express", 20), tog("rights", 600, once=True)],
  rec=dict(len="45", store=1, spots=2), full=dict(len="60", factory=1, store=1, spots=3, clips=1, formats=1, subs=1), bal="factory")
PK["b6"] = dict(name=L("Бренд на работодавач", "Brend poslodavca", "Marka e punëdhënësit", "Blagovna znamka delodajalca", "Employer brand", "雇主品牌"), per=None,
  inc=[L("филм за вработување 45 сек.", "film za zapošljavanje 45 sek.", "film rekrutimi 45 sek.", "film za zaposlovanje 45 s", "recruitment film 45 s", "45秒招聘影片"),
       L("филм за вашиот тим и процес 30 сек.", "film o vašem timu i procesu 30 sek.", "film për ekipin dhe procesin tuaj 30 sek.", "film o vaši ekipi in procesu 30 s", "team and process film 30 s", "30秒团队与流程影片"),
       L("5 кратки клипови за огласи за работа (9:16)", "5 kratkih klipova za oglase za posao (9:16)", "5 klipe të shkurtra për njoftime pune (9:16)", "5 kratkih posnetkov za zaposlitvene oglase (9:16)", "5 short clips for job ads (9:16)", "5条招聘广告短视频（9:16）"), INC_STD],
  opts=[cho("len", L("Должина на филмот за вработување", "Dužina filma za zapošljavanje", "Kohëzgjatja e filmit të rekrutimit", "Dolžina filma za zaposlovanje", "Recruitment film length", "招聘影片时长"), [("45", 0, secinc(45)), ("60", 300, sec(60))]),
        qty("portrait", 250, 8, label=L("Портрет-филм за вработен (од ваши фотографии)", "Portret-film zaposlenog (iz vaših fotografija)", "Film portret i punonjësit (nga fotot tuaja)", "Portretni film zaposlenega (iz vaših fotografij)", "Employee portrait film (from your photos)", "员工肖像影片（基于贵方照片）")),
        tog("tour", 600, label=L("Тура низ работното место / погонот 60 сек.", "Tura kroz radno mesto / pogon 60 sek.", "Turi në vendin e punës / fabrikë 60 sek.", "Ogled delovnega mesta / obrata 60 s", "Workplace / plant tour film 60 s", "60秒工作场所 / 厂区参观影片")),
        qty("clips", 300, 6, label=L("Дополнителни клипови за огласи (пакет од 5)", "Dodatni klipovi za oglase (paket od 5)", "Klipe shtesë për njoftime (paketë prej 5)", "Dodatni posnetki za oglase (paket 5)", "Extra job-ad clips (pack of 5)", "额外招聘短视频（5条一组）")),
        qty("roles", 80, 20, label=L("Верзија на оглас по работно место", "Verzija oglasa po radnom mestu", "Version njoftimi për pozicion", "Različica oglasa po delovnem mestu", "Job-ad version per position", "按职位定制的广告版本")),
        tog("formats", 250), qty("lang", 350, 5), qty("subs", 150, 6), tog("kv", 300), qty("rev", 200, 3), pct("express", 20), tog("rights", 600, once=True)],
  rec=dict(len="60", portrait=1, tour=1), full=dict(len="60", portrait=2, tour=1, clips=1, formats=1, subs=1, rev=1), bal="tour")

# ------------------------------------------------------------------ custom catalogue (a la carte, nothing pre-selected)
# (id, sr reference price, scale like package, max, label)
CUSTOM = [
 ("short", 700, "p1", 10, L("Филм 20–30 сек. (16:9 + 9:16)", "Film 20–30 sek. (16:9 + 9:16)", "Film 20–30 sek. (16:9 + 9:16)", "Film 20–30 s (16:9 + 9:16)", "Film 20–30 s (16:9 + 9:16)", "20–30秒影片（16:9 + 9:16）")),
 ("hero", 1200, "p2", 5, L("Главен / рекламен филм 45–60 сек.", "Glavni / reklamni film 45–60 sek.", "Film kryesor / reklamues 45–60 sek.", "Glavni / oglasni film 45–60 s", "Hero / brand film 45–60 s", "45–60秒主片 / 品牌片")),
 ("spot", 300, "p2", 20, L("Спот 15 сек.", "Spot 15 sek.", "Spot 15 sek.", "Spot 15 s", "Spot 15 s", "15秒广告片")),
 ("clips", 300, "p2", 10, LBL["clips"]),
 ("factory", 900, "b5", 5, L("Филм од производството / фабриката 45 сек.", "Film iz proizvodnje / fabrike 45 sek.", "Film nga prodhimi / fabrika 45 sek.", "Film iz proizvodnje / tovarne 45 s", "Production / factory film 45 s", "45秒生产 / 工厂影片")),
 ("store", 700, "b5", 5, L("Филм од продавницата / салонот 30 сек.", "Film iz prodavnice / salona 30 sek.", "Film nga dyqani / salloni 30 sek.", "Film iz trgovine / salona 30 s", "Store / showroom film 30 s", "30秒门店 / 展厅影片")),
 ("timelapse", 600, "b4", 5, L("Тајмлапс на проект 30 сек.", "Tajmlaps projekta 30 sek.", "Timelapse projekti 30 sek.", "Časovni zamik projekta 30 s", "Project timelapse 30 s", "30秒项目延时影片")),
 ("staging", 200, "b2", 20, L("Опремување стан (видео)", "Opremanje stana (video)", "Mobilim apartamenti (video)", "Opremljanje stanovanja (video)", "Apartment staging video", "公寓软装展示视频")),
 ("interior", 350, "b3", 10, L("Ентериер пред/потоа (по простор)", "Enterijer pre/posle (po prostoru)", "Interier para/pas (për hapësirë)", "Notranjost prej/potem (na prostor)", "Interior before/after (per space)", "室内前后对比（每个空间）")),
 ("walk", 400, "b1", 6, L("Филм низ внатрешноста на стан", "Film kroz enterijer stana", "Film brenda apartamentit", "Sprehod po notranjosti stanovanja", "Apartment interior walk-through", "户型室内漫游影片")),
 ("loop", 500, "b1", 5, L("Видео-луп 2 мин. за екран", "Video-luk 2 min. za ekran", "Video në qark 2 min. për ekran", "Video zanka 2 min za zaslon", "2-min screen loop", "2分钟屏幕循环视频")),
 ("recruit", 800, "b6", 5, L("Филм за вработување 45 сек.", "Film za zapošljavanje 45 sek.", "Film rekrutimi 45 sek.", "Film za zaposlovanje 45 s", "Recruitment film 45 s", "45秒招聘影片")),
 ("portrait", 250, "b6", 10, L("Портрет-филм за вработен", "Portret-film zaposlenog", "Film portret i punonjësit", "Portretni film zaposlenega", "Employee portrait film", "员工肖像影片")),
 ("logo", 250, "p2", 1, LBL["logo"]), ("kv", 300, "p2", 3, LBL["kv"]), ("formats", 250, "p2", 1, LBL["formats"]),
 ("lang", 350, "p2", 5, LBL["lang"]), ("subs", 150, "p2", 6, LBL["subs"]), ("rev", 200, "p2", 3, LBL["rev"]), ("rights", 600, "p2", 1, LBL["rights"]),
]
CUSTOM_NAME = L("Понуда по мерка", "Ponuda po meri", "Ofertë e personalizuar", "Ponudba po meri", "Custom offer", "定制方案")

# ------------------------------------------------------------------ UI + PDF strings
UI = {
 "mk": dict(min="Минимум", rec="Препорачано", full="Целосно", total="Вкупно", from_="од", inc="Вклучено", opts="Опции", locked="Минималниот пакет е заклучен.",
            next="Продолжи", back="Назад", close="Затвори", submit="Испрати и преземи понуда", sending="Се испраќа…", done="Вашата понуда е подготвена",
            dl="Преземи ја понудата (PDF)", num="Број на понуда", company="Компанија", name="Име и презиме", email="Е-пошта", country="Земја", address="Адреса (опционално)",
            vat="Даночен број (опционално)", phone="Телефон (опционално)", notes="Забелешки", brief="Опишете што ви треба", custom="Понуда по мерка",
            custom_d="Целиот каталог: изберете само што ви треба или опишете го проектот.", build="Состави понуда", quote="Побарај понуда по мерка", quote_d="Само опис, без цена: ќе ви одговориме со понуда.",
            minorder="Минимална нарачка", above="над опсегот", err="Не успеавме да ја испратиме понудата. Отвораме е-пошта со вашиот избор.", req="Задолжително поле",
            occ="Прилики", vatnote="Цени во евра, без ДДВ и локални даноци. Ова е понуда, не фактура.", per="по", configure="Конфигурирај", step1="1. Избор", step2="2. Податоци", units="Количина",
            consent="Се согласувам податоците да се користат само за оваа понуда.", nopriceq="Без цена: ќе добиете понуда по мерка.", sent="Копија е испратена и до нас."),
 "sr": dict(min="Minimum", rec="Preporučeno", full="Kompletno", total="Ukupno", from_="od", inc="Uključeno", opts="Opcije", locked="Minimalni paket je zaključan.",
            next="Nastavi", back="Nazad", close="Zatvori", submit="Pošalji i preuzmi ponudu", sending="Šalje se…", done="Vaša ponuda je spremna",
            dl="Preuzmite ponudu (PDF)", num="Broj ponude", company="Kompanija", name="Ime i prezime", email="E-pošta", country="Država", address="Adresa (opciono)",
            vat="PIB / poreski broj (opciono)", phone="Telefon (opciono)", notes="Napomene", brief="Opišite šta vam treba", custom="Ponuda po meri",
            custom_d="Ceo katalog: izaberite samo ono što vam treba ili opišite projekat.", build="Sastavi ponudu", quote="Zatraži ponudu po meri", quote_d="Samo opis, bez cene: odgovorićemo vam ponudom.",
            minorder="Minimalna porudžbina", above="iznad opsega", err="Ponudu nije bilo moguće poslati. Otvaramo e-poštu sa vašim izborom.", req="Obavezno polje",
            occ="Prilike", vatnote="Cene u evrima, bez PDV-a i lokalnih poreza. Ovo je ponuda, a ne faktura.", per="po", configure="Konfiguriši", step1="1. Izbor", step2="2. Podaci", units="Količina",
            consent="Slažem se da se podaci koriste samo za ovu ponudu.", nopriceq="Bez cene: dobićete ponudu po meri.", sent="Kopija je poslata i nama."),
 "sq": dict(min="Minimumi", rec="E rekomanduar", full="E plotë", total="Gjithsej", from_="nga", inc="Përfshirë", opts="Opsione", locked="Paketa minimale është e kyçur.",
            next="Vazhdo", back="Prapa", close="Mbyll", submit="Dërgo dhe shkarko ofertën", sending="Po dërgohet…", done="Oferta juaj është gati",
            dl="Shkarko ofertën (PDF)", num="Numri i ofertës", company="Kompania", name="Emri dhe mbiemri", email="E-mail", country="Shteti", address="Adresa (opsionale)",
            vat="Numri tatimor (opsional)", phone="Telefoni (opsional)", notes="Shënime", brief="Përshkruani çfarë ju nevojitet", custom="Ofertë e personalizuar",
            custom_d="I gjithë katalogu: zgjidhni vetëm atë që ju duhet ose përshkruani projektin.", build="Krijo ofertën", quote="Kërko ofertë të personalizuar", quote_d="Vetëm përshkrim, pa çmim: do t'ju përgjigjemi me ofertë.",
            minorder="Porosia minimale", above="mbi intervalin", err="Oferta nuk u dërgua dot. Po hapim e-mailin me zgjedhjen tuaj.", req="Fushë e detyrueshme",
            occ="Rastet", vatnote="Çmimet në euro, pa TVSH dhe taksa lokale. Kjo është ofertë, jo faturë.", per="për", configure="Konfiguro", step1="1. Zgjedhja", step2="2. Të dhënat", units="Sasia",
            consent="Pajtohem që të dhënat të përdoren vetëm për këtë ofertë.", nopriceq="Pa çmim: do të merrni ofertë të personalizuar.", sent="Një kopje na është dërguar edhe neve."),
 "sl": dict(min="Minimum", rec="Priporočeno", full="Celotno", total="Skupaj", from_="od", inc="Vključeno", opts="Možnosti", locked="Minimalni paket je zaklenjen.",
            next="Naprej", back="Nazaj", close="Zapri", submit="Pošlji in prenesi ponudbo", sending="Pošiljanje…", done="Vaša ponudba je pripravljena",
            dl="Prenesite ponudbo (PDF)", num="Številka ponudbe", company="Podjetje", name="Ime in priimek", email="E-pošta", country="Država", address="Naslov (neobvezno)",
            vat="Davčna številka (neobvezno)", phone="Telefon (neobvezno)", notes="Opombe", brief="Opišite, kaj potrebujete", custom="Ponudba po meri",
            custom_d="Celoten katalog: izberite samo, kar potrebujete, ali opišite projekt.", build="Sestavi ponudbo", quote="Zahtevaj ponudbo po meri", quote_d="Samo opis, brez cene: odgovorili vam bomo s ponudbo.",
            minorder="Najmanjše naročilo", above="nad razponom", err="Ponudbe ni bilo mogoče poslati. Odpiramo e-pošto z vašo izbiro.", req="Obvezno polje",
            occ="Priložnosti", vatnote="Cene v evrih, brez DDV in lokalnih davkov. To je ponudba, ne račun.", per="na", configure="Prilagodi", step1="1. Izbira", step2="2. Podatki", units="Količina",
            consent="Strinjam se, da se podatki uporabijo samo za to ponudbo.", nopriceq="Brez cene: prejeli boste ponudbo po meri.", sent="Kopija je bila poslana tudi nam."),
 "en": dict(min="Minimum", rec="Recommended", full="Full", total="Total", from_="from", inc="Included", opts="Options", locked="The minimum package is locked in.",
            next="Continue", back="Back", close="Close", submit="Submit and download offer", sending="Sending…", done="Your offer is ready",
            dl="Download your offer (PDF)", num="Offer number", company="Company", name="Full name", email="E-mail", country="Country", address="Address (optional)",
            vat="Tax / VAT number (optional)", phone="Phone (optional)", notes="Notes", brief="Describe what you need", custom="Custom offer",
            custom_d="The whole catalogue: pick only what you need, or describe the project.", build="Build your offer", quote="Ask for a custom quote", quote_d="Brief only, no price: we reply with an offer.",
            minorder="Minimum order", above="above the range", err="We could not send the offer. Opening an e-mail with your selection.", req="Required field",
            occ="Occasions", vatnote="Prices in EUR, without VAT or other local taxes. This is an offer, not an invoice.", per="per", configure="Configure", step1="1. Selection", step2="2. Details", units="Quantity",
            consent="I agree that my details are used only to prepare this offer.", nopriceq="No price: you will receive a custom quote.", sent="A copy has also been sent to us."),
 "zh": dict(min="基础", rec="推荐", full="完整", total="合计", from_="起", inc="已包含", opts="可选项", locked="基础套餐已锁定。",
            next="继续", back="返回", close="关闭", submit="提交并下载报价单", sending="正在提交…", done="您的报价单已生成",
            dl="下载报价单（PDF）", num="报价编号", company="公司名称", name="联系人姓名", email="电子邮箱", country="国家/地区", address="地址（选填）",
            vat="税号（选填）", phone="电话（选填）", notes="备注", brief="请描述您的需求", custom="定制方案",
            custom_d="完整服务目录：只选您需要的项目，或描述您的项目。", build="自定义报价", quote="申请定制报价", quote_d="仅提交需求说明，不含价格：我们将回复报价。",
            minorder="最低订单金额", above="超出价格区间", err="报价提交失败，正在打开邮件并附上您的选择。", req="必填项",
            occ="节日/场合", vatnote="价格以欧元计，不含增值税及其他当地税费。本文件为报价单，并非发票。", per="每", configure="配置方案", step1="1. 选择", step2="2. 信息", units="数量",
            consent="我同意我的信息仅用于准备本报价单。", nopriceq="不含价格：您将收到定制报价。", sent="副本已同时发送给我们。"),
}
PDF = {
 "mk": dict(title="ПОНУДА", num="Број", date="Датум", valid="Важи до", page="Страница", from_="Од", to="До", desc="Опис", qty="Кол.", unit="Цена", line="Износ",
            sub="Меѓузбир", total="ВКУПНО (EUR)", incl="Вклучено во пакетот", notes="Забелешки", terms="Услови", accept="Прифаќање на понудата", by="Прифатено од (име, функција)",
            sig="Потпис и печат", dt="Датум", brief="Опис од клиентот", studio="онлајн AI видео студио", quote="Барање за понуда по мерка: цената ќе ја потврдиме во писмена понуда.",
            n=["Сите цени се во евра (EUR), без ДДВ и други локални даноци.", "Ова е понуда, а не фактура. Податоците за плаќање се испраќаат со фактурата по прифаќање.", "Понудата важи 15 дена од датумот на издавање."],
            t=["Плаќање: 50 % при прифаќање, 50 % при испорака.", "Испорака: 7–10 работни дена по одобрување на клучните кадри.", "2 рунди корекции, освен ако не се избрани повеќе.", "Права на користење според избраното.",
               "Секој филм е генериран со AI и означен како таков.", "Ништо не се објавува без ваше писмено одобрение.", "Клиентот доставува лого и фотографии и потврдува дека има право да ги користи.", "Личните податоци се користат само за подготовка на оваа понуда."],
            scan="Страницата со вашите филмови", units="Количина", express="Експресна испорака +20 %"),
 "sr": dict(title="PONUDA", num="Broj", date="Datum", valid="Važi do", page="Strana", from_="Od", to="Za", desc="Opis", qty="Kol.", unit="Cena", line="Iznos",
            sub="Međuzbir", total="UKUPNO (EUR)", incl="Uključeno u paket", notes="Napomene", terms="Uslovi", accept="Prihvatanje ponude", by="Prihvatio (ime, funkcija)",
            sig="Potpis i pečat", dt="Datum", brief="Opis klijenta", studio="onlajn AI video studio", quote="Zahtev za ponudu po meri: cenu ćemo potvrditi u pisanoj ponudi.",
            n=["Sve cene su u evrima (EUR), bez PDV-a i drugih lokalnih poreza.", "Ovo je ponuda, a ne faktura. Podaci za plaćanje šalju se uz fakturu nakon prihvatanja.", "Ponuda važi 15 dana od datuma izdavanja."],
            t=["Plaćanje: 50 % pri prihvatanju, 50 % pri isporuci.", "Isporuka: 7–10 radnih dana od odobrenja ključnih kadrova.", "2 runde izmena, osim ako nije izabrano više.", "Prava korišćenja prema izboru.",
               "Svaki film je generisan uz AI i označen kao takav.", "Ništa se ne objavljuje bez vašeg pisanog odobrenja.", "Klijent dostavlja logo i fotografije i potvrđuje pravo njihovog korišćenja.", "Lični podaci koriste se samo za pripremu ove ponude."],
            scan="Stranica sa vašim filmovima", units="Količina", express="Ekspresna isporuka +20 %"),
 "sq": dict(title="OFERTË", num="Numri", date="Data", valid="E vlefshme deri", page="Faqja", from_="Nga", to="Për", desc="Përshkrimi", qty="Sasia", unit="Çmimi", line="Shuma",
            sub="Nëntotali", total="GJITHSEJ (EUR)", incl="Përfshirë në paketë", notes="Shënime", terms="Kushtet", accept="Pranimi i ofertës", by="Pranuar nga (emri, pozita)",
            sig="Nënshkrimi dhe vula", dt="Data", brief="Përshkrimi i klientit", studio="studio online video me AI", quote="Kërkesë për ofertë të personalizuar: çmimin do ta konfirmojmë me ofertë me shkrim.",
            n=["Të gjitha çmimet janë në euro (EUR), pa TVSH dhe taksa të tjera lokale.", "Kjo është ofertë, jo faturë. Të dhënat e pagesës dërgohen me faturën pas pranimit.", "Oferta është e vlefshme 15 ditë nga data e lëshimit."],
            t=["Pagesa: 50 % në pranim, 50 % në dorëzim.", "Dorëzimi: 7–10 ditë pune pas miratimit të kuadrove kryesore.", "2 raunde korrigjimesh, përveç nëse zgjidhen më shumë.", "Të drejtat e përdorimit sipas zgjedhjes.",
               "Çdo film krijohet me AI dhe shënohet si i tillë.", "Asgjë nuk publikohet pa miratimin tuaj me shkrim.", "Klienti siguron logon dhe fotot dhe konfirmon të drejtën për t'i përdorur.", "Të dhënat personale përdoren vetëm për përgatitjen e kësaj oferte."],
            scan="Faqja me filmat tuaj", units="Sasia", express="Dorëzim ekspres +20 %"),
 "sl": dict(title="PONUDBA", num="Številka", date="Datum", valid="Velja do", page="Stran", from_="Od", to="Za", desc="Opis", qty="Kol.", unit="Cena", line="Znesek",
            sub="Vmesni seštevek", total="SKUPAJ (EUR)", incl="Vključeno v paket", notes="Opombe", terms="Pogoji", accept="Sprejem ponudbe", by="Sprejel (ime, funkcija)",
            sig="Podpis in žig", dt="Datum", brief="Opis naročnika", studio="spletni AI video studio", quote="Zahteva za ponudbo po meri: ceno bomo potrdili v pisni ponudbi.",
            n=["Vse cene so v evrih (EUR), brez DDV in drugih lokalnih davkov.", "To je ponudba, ne račun. Podatki za plačilo so poslani z računom po sprejemu.", "Ponudba velja 15 dni od datuma izdaje."],
            t=["Plačilo: 50 % ob sprejemu, 50 % ob dostavi.", "Dostava: 7–10 delovnih dni po potrditvi ključnih kadrov.", "2 kroga popravkov, razen če je izbranih več.", "Pravice uporabe po izbiri.",
               "Vsak film je ustvarjen z umetno inteligenco in tako označen.", "Nič ni objavljeno brez vašega pisnega soglasja.", "Naročnik zagotovi logotip in fotografije ter potrdi pravico do njihove uporabe.", "Osebni podatki se uporabijo samo za pripravo te ponudbe."],
            scan="Stran z vašimi filmi", units="Količina", express="Hitra dostava +20 %"),
 "en": dict(title="OFFER", num="Number", date="Date", valid="Valid until", page="Page", from_="From", to="To", desc="Description", qty="Qty", unit="Unit price", line="Amount",
            sub="Subtotal", total="TOTAL (EUR)", incl="Included in the package", notes="Notes", terms="Terms", accept="Acceptance of the offer", by="Accepted by (name, position)",
            sig="Signature and stamp", dt="Date", brief="Client brief", studio="online AI video studio", quote="Request for a custom quote: we will confirm the price in a written offer.",
            n=["All prices are in euros (EUR), without VAT or other local taxes.", "This is an offer, not an invoice. Payment details are sent with the invoice after acceptance.", "This offer is valid for 15 days from the issue date."],
            t=["Payment: 50 % on acceptance, 50 % on delivery.", "Delivery: 7–10 working days after key-frame approval.", "2 revision rounds unless more are selected.", "Usage rights as selected.",
               "Every film is AI-generated and labelled as such.", "Nothing is published without your written approval.", "The client supplies logos and photos and confirms the right to use them.", "Personal data is used only to prepare this offer."],
            scan="Your private page", units="Quantity", express="Express delivery +20 %"),
 "zh": dict(title="报价单", num="编号", date="日期", valid="有效期至", page="页", from_="报价方", to="客户", desc="项目说明", qty="数量", unit="单价", line="金额",
            sub="小计", total="合计（欧元）", incl="套餐已包含", notes="说明", terms="条款", accept="报价确认", by="确认人（姓名、职务）",
            sig="签字及盖章", dt="日期", brief="客户需求说明", studio="在线AI视频工作室", quote="定制报价申请：我们将以书面报价确认价格。",
            n=["所有价格以欧元（EUR）计，不含增值税及其他当地税费。", "本文件为报价单，并非发票。付款信息将在确认后随发票提供。", "本报价自出具之日起15天内有效。"],
            t=["付款：确认时支付50%，交付时支付50%。", "交付：关键画面确认后7–10个工作日。", "含2轮修改，另选加购除外。", "使用权按所选范围。",
               "所有影片均由AI生成并予以标注。", "未经贵方书面批准，不会发布任何内容。", "客户提供标志和图片，并确认拥有使用权。", "个人信息仅用于准备本报价。"],
            scan="您的专属页面", units="数量", express="加急交付 +20%"),
}

# ------------------------------------------------------------------ build
def rng(s):
    a, b = re.findall(r"[\d.,]+", s)[:2]
    return int(re.sub(r"[.,]", "", a)), int(re.sub(r"[.,]", "", b))
def r10(x): return int(round(x / 10.0)) * 10
def fmt(n, lang):
    s = f"{int(n):,}"
    return "€" + (s if lang in ("en", "zh") else s.replace(",", "."))

def opt_sum(pk, sel, opts):
    """Sum of per-unit options for a preset dict (no pct)."""
    t = 0
    for o in opts:
        v = sel.get(o["id"])
        if v in (None, 0, "", False): continue
        if o["type"] == "toggle": t += o["price"]
        elif o["type"] == "qty": t += o["price"] * int(v)
        elif o["type"] == "choice": t += next(c["price"] for c in o["choices"] if c["id"] == v)
    return t

def build_lang(lang, prices):
    sr = prices["sr"]; P = prices[lang]; out = {}
    for pid, pk in PK.items():
        mn, mx = rng(P[pid + ".a"]); smn, smx = rng(sr[pid + ".a"]); k = (mx - mn) / (smx - smn)
        opts = []
        for o in pk["opts"]:
            q = {kk: vv for kk, vv in o.items() if kk not in ("label", "choices")}; q["label"] = o["label"][lang]
            if "price" in o: q["price"] = r10(o["price"] * k)
            if o["type"] == "choice": q["choices"] = [dict(id=c["id"], price=r10(c["price"] * k), label=c["label"][lang]) for c in o["choices"]]
            if o.get("tags") == "occ": q["tags"] = [dict(id=i, label=l[lang]) for i, l in OCC]
            elif "tags" in q: q.pop("tags")
            opts.append(q)
        # exact Full: put the rounding remainder into the balancer option
        diff = (mx - mn) - opt_sum(pk, pk["full"], opts)
        if diff:
            b = next(o for o in opts if o["id"] == pk["bal"])
            if b["type"] == "choice":
                c = next(c for c in b["choices"] if c["id"] == pk["full"][b["id"]]); c["price"] += diff
            else: b["price"] += diff // (pk["full"][b["id"]] if b["type"] == "qty" else 1)
        assert opt_sum(pk, pk["full"], opts) == mx - mn, (lang, pid)
        per = pk["per"]
        out[pid] = dict(id=pid, name=pk["name"][lang], base=mn, min=mn, max=mx, range=P[pid + ".a"], include=[i[lang] for i in pk["inc"]],
                        units=(dict(id=per["id"], min=per["min"], max=per["max"], label=per["label"][lang], unit=per["unit"][lang]) if per else None),
                        options=opts, presets=dict(min={}, rec=pk["rec"], full=pk["full"]))
    # custom catalogue
    items = []
    for cid, price, src, mxq, lab in CUSTOM:
        mn, _ = rng(P[src + ".a"]); smn, _ = rng(sr[src + ".a"])
        if cid == "express": continue
        items.append(dict(id=cid, type="qty" if mxq > 1 else "toggle", price=r10(price * mn / smn), min=0, max=mxq, label=lab[lang], once=False))
    items.append(dict(id="express", type="pct", pct=20, label=LBL["express"][lang], once=True))
    pmin = rng(P["p1.a"])[0]
    out["custom"] = dict(id="custom", name=CUSTOM_NAME[lang], base=0, min=pmin, max=None, range=None, include=[], units=None, options=items, presets={}, custom=True)
    return out

def build(prices=None):
    prices = prices or json.load(open(PRICES, encoding="utf-8"))
    cat = dict(version=1, currency="EUR", validity_days=15, email="inf.unit@bigdogma.tech", site="bigdogma.tech", brand="BIG DOGMA · AI STUDIO | MK",
               langs={l: dict(packages=build_lang(l, prices), ui=UI[l], pdf=PDF[l]) for l in LANGS})
    return cat

# ------------------------------------------------------------------ pricing (shared by the service; the JS mirrors it)
class Invalid(ValueError): pass
def price(cat, lang, sel):
    """Validate a client selection and return (lines, total). Never trusts any client price."""
    if lang not in cat["langs"]: lang = "en"
    pks = cat["langs"][lang]["packages"]; pid = sel.get("pkg")
    if pid not in pks: raise Invalid("package")
    pk = pks[pid]; opts = {o["id"]: o for o in pk["options"]}; chosen = sel.get("opts") or {}
    if not isinstance(chosen, dict): raise Invalid("opts")
    u = pk["units"]; units = 1
    if u:
        try: units = int(sel.get("units", u["min"]))
        except Exception: raise Invalid("units")
        if not u["min"] <= units <= u["max"]: raise Invalid("units")
    lines = []   # (description, qty, unit_price, amount)
    if not pk.get("custom"):
        lines.append(dict(d=pk["name"] + (" (" + u["unit"] + ")" if u else ""), q=units, u=pk["base"], a=pk["base"] * units, base=True))
    pctv = 0
    for k, v in chosen.items():
        if k not in opts: raise Invalid("option " + str(k)[:20])
        o = opts[k]; mult = 1 if o.get("once") else units
        if o["type"] == "toggle":
            if v in (0, False, None, ""): continue
            if v not in (1, True): raise Invalid(k)
            lines.append(dict(d=o["label"], q=mult, u=o["price"], a=o["price"] * mult))
        elif o["type"] == "qty":
            try: n = int(v)
            except Exception: raise Invalid(k)
            if not o.get("min", 0) <= n <= o["max"]: raise Invalid(k)
            if n: lines.append(dict(d=o["label"], q=n * mult, u=o["price"], a=o["price"] * n * mult))
        elif o["type"] == "choice":
            c = next((c for c in o["choices"] if c["id"] == v), None)
            if c is None: raise Invalid(k)
            if c["price"]: lines.append(dict(d=o["label"] + ": " + c["label"], q=mult, u=c["price"], a=c["price"] * mult))
        elif o["type"] == "pct":
            if v in (1, True): pctv = o["pct"]
    tags = sel.get("tags") or {}
    if not isinstance(tags, dict): raise Invalid("tags")
    for k, v in tags.items():
        o = opts.get(k)
        if not o or not o.get("tags") or not isinstance(v, list): raise Invalid("tags")
        ok = {t["id"]: t["label"] for t in o["tags"]}
        if any(t not in ok for t in v): raise Invalid("tags")
        for l in lines:
            if l["d"] == o["label"] and v: l["d"] += " (" + ", ".join(ok[t] for t in v) + ")"
    sub = sum(l["a"] for l in lines)
    if pctv:
        ex = r10(sub * pctv / 100.0); lines.append(dict(d=opts["express"]["label"] + f" (+{pctv} %)", q=1, u=ex, a=ex));
    total = sum(l["a"] for l in lines)
    quote_only = bool(sel.get("quote_only")) and pk.get("custom")
    if not quote_only:
        floor = pk["min"] * (units if not pk.get("custom") else 1)
        if total < floor: raise Invalid("below minimum")
    return lines, (0 if quote_only else total), quote_only

if __name__ == "__main__":
    cat = build(); s = json.dumps(cat, ensure_ascii=False, separators=(",", ":"))
    json.loads(s); open(os.path.join(HERE, "catalog.json"), "w", encoding="utf-8").write(s)
    print("catalog.json", len(s), "bytes")
    for l in LANGS:
        row = []
        for pid, pk in cat["langs"][l]["packages"].items():
            if pid == "custom": continue
            u = pk["units"]; base = {"pkg": pid, "units": u["min"] if u else 1}
            mn = price(cat, l, dict(base, opts=pk["presets"]["min"]))[1]; fu = price(cat, l, dict(base, opts=pk["presets"]["full"]))[1]
            n = u["min"] if u else 1
            assert mn == pk["min"] * n and fu == pk["max"] * n, (l, pid, mn, fu)
            row.append(f"{pid} {fmt(mn, l)}–{fmt(fu, l)}")
        print(l, " | ".join(row))
