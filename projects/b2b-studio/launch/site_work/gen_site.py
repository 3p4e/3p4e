# BIG DOGMA public studio website generator (one long page, MK primary + EN toggle).
# All copy lives in TX (key -> (mk, en)); the template marks elements with @="key" (text), @h="key" (HTML)
# and @a="attr:key;attr2:key2" (attributes). MK is rendered into the HTML, both languages go to i18n.js.
# Run:  /usr/bin/python3 gen_site.py    (media is built separately by build_media.py)
import os, re, json, html, shutil, subprocess, hashlib, glob
SITE_V2 = os.environ.get("SITE_V2") == "1"   # owner 2026-11-28: new showreel, video gallery and pricing only in the v2 build until approved
S = "/tmp/claude-0/-home-user-3p4e/50442171-da10-52d9-9948-b5cc07f6bc8a/scratchpad"
OUT = os.environ.get("SITE_OUT", f"{S}/launch/site"); WORK = os.environ.get("SITE_WORK", f"{S}/launch/site_work")   # env overrides: build a preview elsewhere
PAGE_NAME = os.environ.get("SITE_PAGE", "classic.html")   # SITE_PAGE=index.html only if v3 is ever taken down again
ROBOTS = "index,follow,max-image-preview:large" if PAGE_NAME == "index.html" else "noindex,follow"
SITE_URL = "https://bigdogma.tech"
E = html.escape
import sys; sys.path.insert(0, f"{S}/launch/site_work"); import gallery_data as G

# ------------------------------------------------------------------ contact details: brand/brand.json is the only source
# Only fields that hold a real value are rendered. A field that still looks like a placeholder (an example.* domain, XXX digits)
# is dropped with a warning, so the page never links to someone else's domain or to a made-up phone number.
BRAND = json.load(open(f"{S}/brand/brand.json", encoding="utf-8"))
def _field(k):
    v = str(BRAND.get(k) or "").strip()
    if v and ("example." in v.lower() or "XXX" in v.upper()):
        print(f"WARNING: brand.json {k!r} looks like a placeholder ({v}); left off the site"); return ""
    return v
CONTACT = {k: _field(k) for k in ("email", "phone", "whatsapp", "web")}
CONTACT["tel"] = ("+" + re.sub(r"\D", "", CONTACT["phone"])) if CONTACT["phone"] else ""
CONTACT["wa"] = re.sub(r"\D", "", CONTACT["whatsapp"])
CONTACT["web_href"] = (CONTACT["web"] if CONTACT["web"].startswith("http") else "https://" + CONTACT["web"]) if CONTACT["web"] else ""
if not CONTACT["email"]: print("WARNING: no email in brand.json: the quote form is left out")

# ------------------------------------------------------------------ films (public-safe studio demos only)
FILMS = [  # id, category, title mk, title en, line mk, line en
 # timelapse_renovation is left out on purpose: its VO lines land on "before" shots (it was pulled from the social kit too)
 ("sector_automotive", "sec", "Автомобилска индустрија", "Automotive industry", "Направено во Македонија, возено низ Европа.", "Made in North Macedonia, driven across Europe."),
 ("sector_food", "sec", "Прехранбена индустрија", "Food industry", "Вкусот што го знаете.", "The taste you know."),
 ("sector_pharma", "sec", "Фармација", "Pharma", "Спакувано за пациентите.", "Packed for patients."),
 ("sector_wine", "sec", "Винарии", "Wineries", "Секое шише, една приказна.", "Every bottle, a story."),
 ("sector_steel_cement", "sec", "Челик и цемент", "Steel and cement", "Материјал на кој градиме.", "The material we build on."),
 ("sector_real_estate", "sec", "Недвижности", "Real estate", "Живот над градот.", "Life above the city."),
 ("sector_recruitment", "sec", "Вработување", "Recruitment", "Работа на која сте горди.", "Work you can be proud of."),
 ("sector_product_launch", "sec", "Лансирање производ", "Product launch", "Направено за вашиот живот.", "Made for your life."),
 ("showreel_macedonian_industry", "sec", "Македонска индустрија", "Industry of North Macedonia", "Македонија произведува. Ние го покажуваме.", "North Macedonia makes it. We show it."),
 ("timelapse_construction", "tl", "Градба", "Construction", "Од празен плац до вашите клучеви.", "From an empty plot to your keys."),
 ("timelapse_developer", "tl", "Инвеститори", "Property developers", "Резервирајте пред да се изгради.", "Reserve before it is built."),
 ("timelapse_apartment_staging", "tl", "Опремување станови", "Apartment staging", "Дом од првиот ден.", "Home from day one."),
 ("timelapse_interior_design", "tl", "Внатрешен дизајн", "Interior design", "Простор што личи на вас.", "A space that feels like you."),
 ("timelapse_office_fitout", "tl", "Опремување канцеларии", "Office fit-out", "Подготвено за вселување.", "Ready to move in."),
 ("timelapse_store_fitout", "tl", "Опремување продавници", "Store fit-out", "Подготвено за отворање.", "Ready to open."),
 ("timelapse_expo_stand", "tl", "Саемски штандови", "Expo stands", "Штанд што привлекува погледи.", "A stand that draws the eye."),
 ("timelapse_landscaping", "tl", "Хортикултура", "Landscaping", "Градина за уживање.", "A garden to enjoy."),
 ("timelapse_solar", "tl", "Соларни системи", "Solar systems", "Енергија од сонцето, секој ден.", "Energy from the sun, every day."),
 ("timelapse_road", "tl", "Патна инфраструктура", "Road infrastructure", "Пат што ги поврзува луѓето.", "A road that connects people."),
]
# card labels come from the web encodes that are served (durations.txt holds the master durations, ~0.15 s longer,
# which rounded up to one second too many); floored like a video player shows them
def _probe(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True, check=True).stdout)
DUR = {f[0]: _probe(f"{OUT}/films/{f[0]}.mp4") for f in FILMS}
def mmss(s): s = int(s); return f"{s // 60}:{s % 60:02d}"

# ------------------------------------------------------------------ copy
TX = {
 "meta.title": ("BIG DOGMA · AI STUDIO | MK", "BIG DOGMA · AI STUDIO | MK"),
 "meta.desc": ("AI видео за вашиот бизнис: реклами и брендирани филмови без снимање, готови за 7–10 дена по одобрување на клучните кадри. Онлајн AI студио за Македонија, Србија, Албанија и Косово.",
               "AI video for your business: ads and branded films with no filming, ready 7–10 days after key-frame approval. An online AI studio for North Macedonia, Serbia, Albania and Kosovo."),
 "skip": ("Прескокнете до содржината", "Skip to content"),
 "pre.skip": ("Прескокнете", "Skip"),
 "nav.label": ("Главна навигација", "Main navigation"),
 "nav.home": ("BIG DOGMA, на почеток", "BIG DOGMA, back to top"),
 "nav.reel": ("Шоурил", "Showreel"), "nav.work": ("Филмови", "Films"), "nav.how": ("Процес", "Process"),
 "nav.price": ("Цени", "Pricing"), "nav.faq": ("Прашања", "FAQ"), "nav.contact": ("Контакт", "Contact"),
 "nav.cta": ("Побарајте понуда", "Get a quote"),
 "nav.menu": ("Мени", "Menu"), "nav.lang": ("Јазик", "Language"),
 "hud.tag": ("AI рендер · 720p · 24 fps", "AI render · 720p · 24 fps"),
 "hud.prompt": ("Сцена", "Scene"),
 "hud.gen": ("Генерирање…", "Generating…"), "hud.done": ("Готово ✓", "Done ✓"),
 "hud.text": ("Лого филм: знакот BD излеан во злато, издлабен во мраз, нацртан со огномет, тетовиран на кожа. Секој кадар е генериран со AI.",
              "Logo film: the BD mark cast in gold, carved in ice, drawn by fireworks, tattooed on skin. Every shot generated with AI."),
 "hero.pill": ("AI STUDIO | MK", "AI STUDIO | MK"),
 "hero.h1": ("AI видео за <em>вашиот бизнис</em>", "AI video for <em>your business</em>"),
 "hero.sub": ("Готова реклама за 7–10 дена по одобрување на клучните кадри, без снимање.", "A finished ad 7–10 days after you approve the key frames, with no filming."),
 "hero.cta1": ("Погледнете го шоурилот", "Watch the showreel"), "hero.cta2": ("Побарајте понуда", "Get a quote"),
 "hero.ai": ("Сите кадри на оваа страница се генерирани со вештачка интелигенција.", "Every shot on this page is generated with artificial intelligence."),
 "m1": ("Текст → Видео", "Text → Video"), "m2": ("Слика → Видео", "Image → Video"), "m3": ("AI глас на македонски", "AI voice in Macedonian"),
 "m4": ("Оригинална музика", "Original music"), "m5": ("16:9 · 9:16", "16:9 · 9:16"), "m6": ("Вие ги одобрувате клучните кадри", "You approve the key frames"),
 "m7": ("MK · SR · SQ", "MK · SR · SQ"), "m8": ("Испорака во Full HD", "Full HD delivery"), "m9": ("Титлови", "Subtitles"),
 "st1": ("дена од одобрени клучни кадри до готов филм", "days from approved key frames to a finished film"), "st2": ("дена снимање", "days of filming"),
 "st3": ("формати: 16:9 и 9:16", "formats: 16:9 and 9:16"), "st4": ("јазици: MK · SR · SQ", "languages: MK · SR · SQ"),
 "reel.e": ("Шоурил", "Showreel"),
 "reel.h": ("56 секунди. Ниту еден снимен кадар.", "56 seconds. Not a single filmed shot."),
 "reel.p": ("Градба, недвижности, ентериери, храна, вино, челик, енергија, производи, туризам: сè што ќе видите е генерирано со вештачка интелигенција. Без камера, без екипа, без локација.",
            "Construction, real estate, interiors, food, wine, steel, energy, products, tourism: everything you see is generated with artificial intelligence. No camera, no crew, no location. (On-screen text in Macedonian.)"),
 "reel.t": ("Шоурил на студиото", "Studio showreel"),
 "reel.h169": ("16:9 хоризонтално", "16:9 landscape"), "reel.v916": ("9:16 вертикално", "9:16 vertical"),
 "reel.fmt": ("Формат на видеото", "Video format"),
 "reel.vid": ("Шоурил на BIG DOGMA, AI-генерирано видео со музика", "BIG DOGMA showreel, AI-generated video with music"),
 "reel.note": ("Видео изработено со вештачка интелигенција · AI-generated video.", "AI-generated video · Видео изработено со вештачка интелигенција."),
 "work.e": ("Демо филмови", "Demo films"),
 "work.h": ("Филм за секој сектор", "A film for every sector"),
 "work.p": ("Демо концепти на студиото, генерирани со вештачка интелигенција, без ниту еден ден снимање. Кликнете на филм за да го пуштите со оригинална музика.",
            "Studio demo concepts, generated with AI, without a single day of filming. Click a film to play it with original music."),
 "work.filter": ("Филтер по тип", "Filter by type"),
 "f.all": ("Сите", "All"), "f.sec": ("Сектори", "Sectors"), "f.tl": ("Тајмлапс", "Timelapse"),
 "cat.sec": ("Сектор", "Sector"), "cat.tl": ("Тајмлапс", "Timelapse"),
 "work.play": ("Пуштете го филмот", "Play film"),
 "work.note": ("Сите филмови се демо концепти на студиото: сцените се генерирани и не прикажуваат вистински објекти, производи или луѓе.",
               "All films are studio demo concepts: the scenes are generated and do not show real sites, products or people."),
 "lb.close": ("Затворете", "Close"), "lb.prev": ("Претходен филм", "Previous film"), "lb.next": ("Следен филм", "Next film"),
 "lb.ai": ("Демо концепт на студиото · Видео изработено со вештачка интелигенција", "Studio demo concept · AI-generated video"),
 "how.e": ("Процес", "Process"),
 "how.h": ("Од бриф до готов филм", "From brief to finished film"),
 "how.p": ("Вие не снимате ништо. Ни треба само идеја, неколку фотографии или рендери и вашето лого. Готовиот филм го добивате за 7–10 дена по одобрувањето на клучните кадри.",
            "You do not film anything. All we need is an idea, a few photos or renders and your logo. You get the finished film 7–10 days after you approve the key frames."),
 "s1.h": ("Бриф", "Brief"), "s1.p": ("15 минути разговор, во живо или онлајн: цел, публика, порака. Ни праќате фотографии, рендери или производи.",
                                  "A 15-minute call, in person or online: goal, audience, message. You send us photos, renders or products."),
 "s2.h": ("Клучни кадри", "Key frames"), "s2.p": ("Пишуваме сценарио и подготвуваме клучни кадри. Вие ги одобрувате пред да почне анимацијата.",
                                              "We write the script and prepare the key frames. You approve them before any animation starts."),
 "s3.h": ("AI продукција", "AI production"), "s3.p": ("AI анимација на кадрите, глас, оригинална музика, титлови и вашиот завршен кадар.",
                                                   "AI animation of every shot, voice-over, original music, subtitles and your end card."),
 "s4.h": ("Испорака", "Delivery"), "s4.p": ("Готови формати 16:9 и 9:16 за веб, мрежи и екрани. Една рунда корекции е вклучена.",
                                         "Finished 16:9 and 9:16 files for web, social and screens. One round of revisions is included."),
 "how.vt": ("Како настанува рекламата", "How an ad is made"),
 "how.vc": ("Пример од градежништво: од фотографија на плацот до готова реклама (видеото е на македонски).",
            "A construction example: from a photo of the plot to a finished ad (video in Macedonian)."),
 "how.vid": ("Видео: како настанува AI реклама за градежништво", "Video: how an AI construction ad is made"),
 "cmp.t": ("Од една слика до AI видео", "From one image to AI video"),
 "cmp.c": ("Лево е клучниот кадар, десно истиот кадар оживеан со AI: светлото минува од зајдисонце во вечер. Повлечете ја линијата.",
           "On the left is the key frame, on the right the same frame brought to life with AI: the light turns from sunset to evening. Drag the line."),
 "cmp.l": ("Слика", "Image"), "cmp.r": ("AI видео", "AI video"),
 "cmp.aria": ("Споредба: клучен кадар наспроти AI видео", "Comparison: key frame versus AI video"),
 "cmp.alt": ("Клучен кадар: кровна тераса со маслинови дрвца и лежалки над градот на зајдисонце", "Key frame: a rooftop terrace with olive trees and loungers above the city at sunset"),
 "price.e": ("Цени", "Pricing"),
 "price.h": ("Јасни пакети, без изненадувања", "Clear packages, no surprises"),
 "price.p": ("Почнете со пилот-филм. Ако ви се допадне, продолжуваме со кампања или месечна содржина.", "Start with a pilot film. If you like it, we continue with a campaign or monthly content."),
 "p1.n": ("Пилот", "Pilot"), "p1.a": ("€600–900", "€600–900"),
 "p1.l1": ("1 филм, 20–30 секунди", "1 film, 20–30 seconds"), "p1.l2": ("Формати 16:9 и 9:16", "16:9 and 9:16 formats"),
 "p1.l3": ("Музика, вашето лого и повик за акција", "Music, your logo and a call to action"), "p1.l4": ("Готово за 7–10 дена по одобрување на клучните кадри", "Ready 7–10 days after key-frame approval"),
 "p2.n": ("Лансирање", "Launch"), "p2.a": ("€1.800–3.500", "€1,800–3,500"), "p2.tag": ("Препорачан", "Recommended"),
 "p2.l1": ("Главен филм, 45–60 секунди", "Hero film, 45–60 seconds"), "p2.l2": ("3 рекламни спота", "3 ad spots"),
 "p2.l3": ("10 кратки клипови за мрежи", "10 short clips for social media"), "p2.l4": ("Сите формати за кампања", "Every format for the campaign"),
 "p3.n": ("Месечна содржина", "Monthly content"), "p3.a": ("€400–900", "€400–900"), "p3.per": ("месечно", "per month"),
 "p3.l1": ("6–8 нови клипови секој месец", "6–8 new clips every month"), "p3.l2": ("Формати за Reels, TikTok и Stories", "Formats for Reels, TikTok and Stories"),
 "p3.l3": ("Минимум 3 месеци", "Minimum 3 months"), "p3.l4": ("Постојан визуелен стил", "A consistent visual style"),
 "price.vat": ("без ДДВ", "excl. VAT"),
 "bund.h": ("Пакети по сектор", "Packages by sector"),
 "bund.p": ("Готови пакети за најчестите проекти. Секој почнува со вашите фотографии, планови или рендери.", "Ready-made packages for the most common projects. Each one starts from your own photos, plans or renders."),
 "b1.n": ("Девелопер", "Developer"), "b1.a": ("€1.500–4.000", "€1,500–4,000"), "b1.u": ("по проект", "per project"),
 "b1.l1": ("Тајмлапс на градбата, од ископ до клучеви", "Construction timelapse, from excavation to keys"), "b1.l2": ("Продажен филм за станови пред изградба", "Sales film for off-plan apartments"), "b1.l3": ("Формати за огласи, мрежи и продажна канцеларија", "Formats for ads, social media and the sales office"),
 "b2.n": ("Опремување станови", "Apartment staging"), "b2.a": ("€200–600", "€200–600"), "b2.u": ("по стан", "per apartment"),
 "b2.l1": ("Од празен до целосно опремен стан", "From an empty to a fully furnished apartment"), "b2.l2": ("Од фотографиите на вашите станови", "From photos of your apartments"), "b2.l3": ("Пакет од 5 станови: €1.200", "Bundle of 5 apartments: €1,200"),
 "b3.n": ("Ентериер и реновирање", "Interiors and renovation"), "b3.a": ("€300–1.000", "€300–1,000"), "b3.u": ("по простор", "per space"),
 "b3.l1": ("Пред и потоа, во еден тајмлапс", "Before and after in one timelapse"), "b3.l2": ("Од голи ѕидови до готов простор", "From bare walls to a finished space"), "b3.l3": ("За студија за ентериер, кујни и бањи", "For interior studios, kitchens and bathrooms"),
 "b4.n": ("Тајмлапс проект", "Project timelapse"), "b4.a": ("€500–2.000", "€500–2,000"), "b4.u": ("по проект", "per project"),
 "b4.l1": ("Сончеви централи, патишта и дворови", "Solar plants, roads and gardens"), "b4.l2": ("Уредување продавници и саемски штандови", "Shop fit-outs and exhibition stands"), "b4.l3": ("Фаза по фаза, со вашето лого", "Stage by stage, with your logo"),
 "b5.n": ("Сезонска кампања", "Seasonal campaign"), "b5.a": ("€2.500–6.000", "€2,500–6,000"), "b5.u": ("по кампања", "per campaign"),
 "b5.l1": ("Семеен рекламен филм", "A family ad film"), "b5.l2": ("Филм од производството", "A film from your production"), "b5.l3": ("Сезонски спотови за празници и акции", "Seasonal spots for holidays and promotions"),
 "b6.n": ("Бренд на работодавач", "Employer branding"), "b6.a": ("€1.500–3.500", "€1,500–3,500"), "b6.u": ("по пакет", "per package"),
 "b6.l1": ("Филм за вработување", "A recruitment film"), "b6.l2": ("Филм за вашиот тим и процес", "A film about your team and process"), "b6.l3": ("Кратки клипови за огласи за работа", "Short clips for job ads"),
 "price.cta": ("Побарајте понуда", "Get a quote"),
 "price.terms": ("Цените се во евра, без ДДВ. Рок 7–10 дена од одобрувањето на клучните кадри · 2 рунди корекции · права за веб, социјални мрежи и екрани (ТВ и платени кампањи по договор) · секое видео е означено како изработено со AI.",
                 "Prices in euro, excluding VAT. Delivery 7–10 days after key-frame approval · 2 rounds of revisions · usage rights for web, social media and screens (TV and paid campaigns by agreement) · every video is labelled as AI-generated."),
 "faq.e": ("Прашања", "FAQ"), "faq.h": ("Често поставувани прашања", "Frequently asked questions"),
 "q1": ("Што е AI видео?", "What is AI video?"),
 "a1": ("Видео во кое кадрите не се снимаат со камера, туку се генерираат со модели за вештачка интелигенција. Ние го пишуваме сценариото, ги создаваме клучните кадри, ги анимираме и додаваме глас, музика и титлови, па монтираме готов филм со вашиот бренд.",
        "Video where the shots are not filmed with a camera but generated with artificial intelligence models. We write the script, create the key frames, animate them, add voice-over, music and subtitles, and edit a finished film with your brand."),
 "q2": ("Дали треба да снимаме нешто?", "Do we need to film anything?"),
 "a2": ("Не. Доволни се идеја, неколку фотографии или рендери, вашето лого и кратко објаснување. Ако веќе имате фотографии од производ или објект, ги користиме како појдовна точка.",
        "No. An idea, a few photos or renders, your logo and a short explanation are enough. If you already have photos of a product or site, we use them as the starting point."),
 "q3": ("Колку трае изработката?", "How long does it take?"),
 "a3": ("Филмот е готов 7–10 работни дена по одобрувањето на клучните кадри (експресно: 5). Вклучени се два круга измени.",
        "A film is delivered 7–10 working days after you approve the key frames (express: 5). Two revision rounds are included."),
 "q4": ("Можеме ли да ги користиме нашите производи и лого?", "Can we use our own products and logo?"),
 "a4": ("Да. Вашето лого, боите и завршниот кадар се дел од секој филм, а производите ги поставуваме врз основа на ваши фотографии. Секој клучен кадар го одобрувате пред анимацијата, па на екранот оди само она што сте го потврдиле.",
        "Yes. Your logo, colours and end card are part of every film, and we build your products from your own photos. You approve every key frame before animation, so only what you have signed off goes on screen."),
 "q5": ("Кој ги има правата и дали видеото е означено како AI?", "Who owns the rights, and is the video labelled as AI?"),
 "a5": ("Добивате неексклузивно, трајно право на користење на веб, социјални мрежи, ваши екрани, салони и саеми; ТВ, билборди и кино со проширени права. Секое видео е јасно означено како изработено со вештачка интелигенција, како што бараат и платформите (Meta, TikTok, YouTube).",
        "You get non-exclusive, perpetual usage rights for web, social media, your own screens, showrooms and trade fairs; TV, outdoor and cinema with extended rights. Every video is clearly labelled as made with artificial intelligence, as the platforms (Meta, TikTok, YouTube) also require."),
 "q6": ("На кои јазици работите?", "Which languages do you work in?"),
 "a6": ("Глас на македонски и англиски (кинески за дел од филмовите), со титлови. Други јазици по барање: секој готов филм може да се локализира на нов јазик.",
        "Voice-over in Macedonian and English (Chinese for selected films), with subtitles. Other languages on request: every finished film can be localised into a new language."),
 "c.e": ("Контакт", "Contact"),
 "c.h": ("Да го направиме вашиот прв AI филм", "Let's make your first AI film"),
 "c.p": ("Следен чекор: 15 минути разговор, онлајн. Кажете ни што продавате и каде сакате да го прикажете.",
         "Next step: a 15-minute call, online. Tell us what you sell and where you want to show it."),
 "c.phone": ("Телефон", "Phone"), "c.mail": ("Е-пошта", "Email"), "c.wa": ("WhatsApp", "WhatsApp"), "c.wa.v": ("Пишете ни порака", "Send us a message"),
 "c.web": ("Веб", "Web"), "c.where": ("Студио", "Studio"), "c.where.v": ("Онлајн студио", "Online studio"),
 "fm.h": ("Побарајте понуда", "Request a quote"),
 "fm.name": ("Име и презиме", "Full name"), "fm.company": ("Компанија", "Company"), "fm.email": ("Е-пошта", "Email"), "fm.phone": ("Телефон (по желба)", "Phone (optional)"),
 "fm.pkg": ("Пакет", "Package"), "fm.pkg0": ("Сè уште не знам", "Not sure yet"),
 "fm.msg": ("Што сакате да прикажеме?", "What would you like us to show?"),
 "fm.msg.ph": ("На пр. нов производ, градба, вработување, кампања за празници…", "E.g. a new product, a building project, recruitment, a holiday campaign…"),
 "fm.send": ("Испратете барање", "Send request"),
 "fm.note": ("Копчето ја отвора вашата апликација за е-пошта со пополнета порака. Ништо не се зачувува на оваа страница.", "The button opens your email app with the message filled in. Nothing is stored on this website."),
 "fm.subj": ("Барање за понуда", "Quote request"),
 "fm.err": ("Пополнете име, е-пошта и порака.", "Please fill in your name, email and message."),
 "ft.ai": ("Видео изработено со вештачка интелигенција · AI-generated video. Сите филмови и кадри на оваа страница се демо концепти на студиото, генерирани со AI; не прикажуваат вистински објекти, производи или луѓе.",
           "AI-generated video · Видео изработено со вештачка интелигенција. All films and shots on this page are studio demo concepts generated with AI; they do not show real sites, products or people."),
 "ft.rights": ("© 2026 BIG DOGMA · AI STUDIO | MK", "© 2026 BIG DOGMA · AI STUDIO | MK"),
 "ft.top": ("Нагоре", "Back to top"),
 "logo.alt": ("BIG DOGMA · AI STUDIO | MK", "BIG DOGMA · AI STUDIO | MK"),
}
for k, f in (("c.phone", "phone"), ("c.wa", "whatsapp"), ("c.wa.v", "whatsapp"), ("c.web", "web")):
    if not CONTACT[f]: TX.pop(k)
TX.update({
 "nav.gal": ("Галерија", "Gallery"),
 "ai.note": ("Видео изработено со вештачка интелигенција · AI-generated video.", "AI-generated video · Видео изработено со вештачка интелигенција."),
 "sec.e": ("Сектори", "Sectors"),
 "sec.h": ("Вашиот сектор, кадар по кадар", "Your sector, shot by shot"),
 "sec.p": ("Покрај секој демо филм има уште кадри од истиот свет. Од ваков материјал ја монтираме вашата реклама, само со вашите производи, простори и лого.",
           "Beside every demo film are more shots from the same world. This is the kind of material we cut your ad from, only with your products, sites and logo."),
 "sec.tabs": ("Изберете сектор", "Choose a sector"),
 "sec.film": ("Демо филм · оригинална музика", "Demo film · original music"),
 "sec.shots": ("Уште кадри од истиот сектор", "More shots from the same sector"),
 "gal.e": ("AI галерија", "AI gallery"),
 "gal.h": (f"{len(G.CLIPS)} кадри. Ниту една камера.", f"{len(G.CLIPS)} shots. Not one camera."),
 "gal.p": ("Кратки кадри генерирани со вештачка интелигенција за различни индустрии. Се пуштаат сами, без звук, кога ќе се појават на екранот.",
           "Short AI-generated shots for different industries. They play on their own, muted, as they scroll into view."),
 "gal.filter": ("Филтер по сектор", "Filter by sector"),
 "gal.more": (f"Прикажете ги сите {len(G.CLIPS)} кадри", f"Show all {len(G.CLIPS)} shots"),
 "i2v.e": ("Слика → движење", "Image → motion"),
 "i2v.h": ("Од една слика до живо видео", "From one image to living video"),
 "i2v.p": ("Секој кадар почнува како слика: ваша фотографија, рендер или клучен кадар што вие го одобрувате. Потоа AI ја анимира според краток опис на движењето.",
           "Every shot starts as an image: your photo, a render or a key frame you approve. AI then animates it from a short description of the motion."),
 "i2v.img": ("Клучен кадар", "Key frame"), "i2v.vid": ("AI видео", "AI video"), "i2v.prompt": ("Додадено движење:", "Added motion:"),
 "bu.e": ("Тајмлапс", "Timelapse"),
 "bu.h": ("Фаза по фаза, од нула до клучеви", "Stage by stage, from zero to the keys"),
 "bu.p": ("Секоја фаза е клучен кадар, а AI го анимира преминот до следната. Изберете проект, па гледајте како расте или кликнете на која било фаза.",
          "Each stage is a key frame, and AI animates the move to the next one. Choose a project and watch it grow, or click any stage."),
 "bu.tabs": ("Изберете проект", "Choose a project"),
 "bu.steps": ("Фази на проектот", "Project stages"),
 "bu.pause": ("Паузирајте", "Pause"), "bu.play": ("Пуштете", "Play"),
})
for k, mk_, en_ in G.SECTORS: TX[f"g.{k}"] = (mk_, en_)
for cid, _src, _sec, cmk, cen in G.CLIPS: TX[f"cl.{cid}"] = (cmk, cen)
for cid, _k, tmk, ten, pmk, pen in G.I2V: TX[f"i2v.{cid}.t"] = (tmk, ten); TX[f"i2v.{cid}.p"] = (pmk, pen)
for bk, bmk, ben, stages in G.BUILDS:
    TX[f"bu.{bk}"] = (bmk, ben)
    for i, (_k, _c, smk, sen) in enumerate(stages): TX[f"bu.{bk}.{i}"] = (smk, sen)
for fid, cat, tmk, ten, lmk, len_ in FILMS:
    TX[f"{fid}.t"] = (tmk, ten); TX[f"{fid}.l"] = (lmk, len_)
    TX[f"{fid}.alt"] = (f"Кадар од демо филмот: {tmk}", f"Still from the demo film: {ten}")

# ------------------------------------------------------------------ cache-busting
# nginx serves media for 30 days without revalidation, so every media URL carries ?v=<content hash>: a rebuilt file gets a new URL.
def u(rel):
    return f"{rel}?v={hashlib.md5(open(f'{OUT}/{rel}', 'rb').read()).hexdigest()[:10]}"

# ------------------------------------------------------------------ template
mk = lambda k: TX[k][0]
# language menu: MK and EN always; sq/sr/hr/sl/bg once translate_site.py has translated at least 95 % of the strings
_XL = json.load(open(f"{WORK}/i18n_extra.json", encoding="utf-8")) if os.path.exists(f"{WORK}/i18n_extra.json") else {}
LANGS_ON = ["mk", "en"] + [l for l in ("sq", "sr", "hr", "sl", "bg", "zh") if len(_XL.get(l, {})) >= .85 * len(TX)]   # missing keys fall back to English
LANG_OPTS = "".join(f'<option value="{l}" lang="{l}">{l.upper()}</option>' for l in LANGS_ON)
# ------------------------------------------------------------------ category films v2 (catfilms/: plans, cuts; catfilms/site_media.py encodes)
CF_PLAN = "/home/user/3p4e/projects/b2b-studio/catfilms/plan"
CF_CATS, CF = [], []
for _p in sorted(glob.glob(f"{CF_PLAN}/*.json"), key=lambda p: json.load(open(p))["mk"]):
    _d = json.load(open(_p))
    # round-2 sector films (catfilms/plan_more, local only: prompts stay out of git) join their category once cut and encoded
    _d["films"] = _d["films"] + [json.load(open(q, encoding="utf-8")) for q in sorted(glob.glob(f"{CF_PLAN}_more/cf_{_d['key']}_*.json"))]
    _fs = [f for f in _d["films"] if os.path.exists(f"{OUT}/films/{f['id']}.mp4")]
    if not _fs: continue
    CF_CATS.append((_d["key"], _d["mk"], _d["en"], len(_fs))); TX[f"cc.{_d['key']}"] = (_d["mk"], _d["en"])
    for f in _fs:
        CF.append(f); TX[f"{f['id']}.t"] = (f["title_mk"], f["title_en"]); TX[f"{f['id']}.l"] = (f["line_mk"], f["line_en"])
        TX[f"{f['id']}.alt"] = (f"{f['title_mk']}: кадар од AI филмот", f"{f['title_en']}: a frame from the AI film")
TX.update({"cf.e": ("Нови AI филмови", "New AI films"), "cf.h": (f"{len(CF)} филмови за {len(CF_CATS)} индустрии + BD лого", f"{len(CF)} films for {len(CF_CATS)} industries + the BD logo"),
           "cf.p": ("Пет формати за секоја индустрија: реклами од 30 секунди, социјална реклама 9:16, објаснувачки филм, приказна за брендот и пред/потоа. Изберете индустрија.",
                    "Five formats for every industry: 30-second commercials, a 9:16 social ad, an explainer, a brand story and a before/after. Pick an industry."),
           "cf.filter": ("Филтер по индустрија", "Filter by industry"),
           "ty.social": ("Социјална 9:16", "Social 9:16"), "ty.explainer": ("Објаснувачки", "Explainer"), "ty.story": ("Приказна", "Brand story"), "ty.transform": ("Пред / потоа", "Before / after"), "ty.commercial": ("Реклама", "Commercial")})
# "BD logo" gallery (owner, 2026-11-26): every AI logo film (media/intro) and logo-only effect (media/bd), with the industry films
sys.path.insert(0, "/home/user/3p4e/projects/b2b-studio/logo_ai"); import bd_titles as BDT
BD = [("bd_" + k, f"media/intro/{k}", BDT.FILMS[k], "bdfilm") for k in BDT.FILMS if os.path.exists(f"{OUT}/media/intro/{k}.mp4")] + \
     [("bdx_" + k, f"media/bd/{k}", BDT.FX[k], "bdfx") for k in BDT.FX if os.path.exists(f"{OUT}/media/bd/{k}.mp4")]
for _id, _p, (_m, _e), _t in BD:
    TX[f"{_id}.t"] = (f"BD · {_m}", f"BD · {_e}"); TX[f"{_id}.l"] = (("AI лого филм" if _t == "bdfilm" else "AI ефект на логото"), ("AI logo film" if _t == "bdfilm" else "AI logo effect"))
    TX[f"{_id}.alt"] = (f"Логото BD: {_m}", f"The BD logo: {_e}")
TX.update({"cf.more": ("Покажи уште", "Show more"), "cc.bd": ("BD лого", "BD logo"), "ty.bdfilm": ("Лого филм", "Logo film"), "ty.bdfx": ("Лого ефект", "Logo effect")})
CF_CATS.append(("bd", "BD лого", "BD logo", len(BD)))   # industry chips first, the BD logo chip last
CF_CHIPS = f'<button type="button" class="chip" data-c="all" aria-pressed="true"><span @="f.all"></span> <b>{len(CF) + len(BD)}</b></button>' + "".join(
    f'<button type="button" class="chip" data-c="{k}" aria-pressed="false"><span @="cc.{k}"></span> <b>{n}</b></button>' for k, _m, _e, n in CF_CATS)
FILM_CARDS = "\n".join(f"""<li class="fc rv" data-cat="{cat}"><a href="{u(f'films/{fid}.mp4')}" data-film="{fid}">
<span class="im"><img src="{u(f'films/{fid}.jpg')}" @a="alt:{fid}.alt" width="960" height="540" loading="lazy" decoding="async"><span class="ct" @="cat.{cat}"></span><span class="pl" aria-hidden="true"></span><span class="du">{mmss(DUR[fid])}</span></span>
<span class="tx"><span class="h3" @="{fid}.t"></span><span class="ln" @="{fid}.l"></span></span><span class="sr" @="work.play"></span></a></li>""" for fid, cat, *_ in FILMS)
n_sec = sum(1 for f in FILMS if f[1] == "sec"); n_tl = len(FILMS) - n_sec
FILM_JSON = json.dumps([{"id": f[0], "src": u(f"films/{f[0]}.mp4"), "poster": u(f"films/{f[0]}.jpg"),
                         "sub": {}} for f in FILMS])   # owner 2026-12-03: music only, the voice-over subtitles are gone
def _cfdur(fid): return _probe(f"{OUT}/films/{fid}.mp4")
CF_CARDS = "\n".join(f"""<li class="fc rv{' vt' if f['type'] == 'social' else ''}" data-c="{f['cat']}"><a href="{u(f'films/{f["id"]}.mp4')}" data-film="{f['id']}">
<span class="im"><img src="{u(f'films/{f["id"]}.jpg')}" @a="alt:{f['id']}.alt" loading="lazy" decoding="async"><span class="ct" @="ty.{f['type']}"></span><span class="pl" aria-hidden="true"></span><span class="du">{mmss(_cfdur(f['id']))}</span></span>
<span class="tx"><span class="h3" @="{f['id']}.t"></span><span class="ln" @="{f['id']}.l"></span></span><span class="sr" @="work.play"></span></a></li>""" for f in CF)
_CF_BY = {}
for _ln in CF_CARDS.split("\n<li "):
    _ln = _ln if _ln.startswith("<li ") else "<li " + _ln
    _m = re.search(r'data-c="([^"]+)"', _ln); _CF_BY.setdefault(_m.group(1) if _m else "", []).append(_ln)
CF_CARDS = CF_CARDS + "\n" + "\n".join(f"""<li class="fc rv" data-c="bd"><a href="{u(p + '.mp4')}" data-film="{i}">
<span class="im"><img src="{u(p + '.jpg')}" @a="alt:{i}.alt" loading="lazy" decoding="async"><span class="ct" @="ty.{t}"></span><span class="pl" aria-hidden="true"></span><span class="du">{mmss(_probe(f"{OUT}/{p}.mp4"))}</span></span>
<span class="tx"><span class="h3" @="{i}.t"></span><span class="ln" @="{i}.l"></span></span><span class="sr" @="work.play"></span></a></li>""" for i, p, _n, t in BD)
if SITE_V2:   # VGAL: every category under its own heading, all videos visible
    _bd_cards = [c for c in CF_CARDS.split("\n<li ") if 'data-c="bd"' in c]
    _bd_cards = [c if c.startswith("<li ") else "<li " + c for c in _bd_cards]
    _parts = []
    for _k, _mk, _en, _n in CF_CATS:
        _cards = _bd_cards if _k == "bd" else _CF_BY.get(_k, [])
        if not _cards: continue
        _parts.append(f'<li class="vgh" data-c="{_k}"><h3><span @="cc.{_k}"></span> <b>{len(_cards)}</b></h3></li>')
        _parts += _cards
    CF_CARDS = "\n".join(_parts)
FILM_JSON = FILM_JSON[:-1] + "".join(", " + json.dumps({"id": i, "src": u(p + ".mp4"), "poster": u(p + ".jpg"), "sub": {}}) for i, p, _n, _t in BD) + "]"
FILM_JSON = FILM_JSON[:-1] + "".join(", " + json.dumps({"id": f["id"], "src": u(f"films/{f['id']}.mp4"), "poster": u(f"films/{f['id']}.jpg"), "sub": {}}) for f in CF) + "]"   # owner 2026-12-03: music only, no voice-over subtitles
MARQ = "".join(f'<span @="m{i}"></span>' for i in range(1, 10))
CHECK = '<svg aria-hidden="true" viewBox="0 0 20 20" width="18" height="18"><path d="M4 10.5l4 4 8-9" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
# ------------------------------------------------------------------ showreel v2 (owner 2026-11-28): rotating player over every non-branded film
# industry films (cf_*) + sector / timelapse demos; BD logo films are not in it. n industries is counted at build time.
N_IND = len([c for c in CF_CATS if c[0] != "bd"]) or len({f[0] for f in FILMS})
SHOWREEL_JSON = json.dumps([{"id": f[0], "src": u(f"films/{f[0]}.mp4"), "poster": u(f"films/{f[0]}.jpg"), "cat": f[1]} for f in FILMS]
                           + [{"id": f["id"], "src": u(f"films/{f['id']}.mp4"), "poster": u(f"films/{f['id']}.jpg"), "cat": f["cat"]} for f in CF], ensure_ascii=False)
N_REEL = len(FILMS) + len(CF)
REEL_TX = {   # headline + one line, 8 languages (no durations, no "56 seconds", no note about Macedonian on-screen text)
 "mk": ("Секој кадар е AI. Без камера, без екипа, без локација.", f"Филмови од {N_IND} индустрии, нов секој пат кога ќе дојдете."),
 "en": ("Every frame is AI. No camera, no crew, no location.", f"Films from {N_IND} industries, a new one every time you visit."),
 "sq": ("Çdo kuadër është AI. Pa kamerë, pa ekip, pa lokacion.", f"Filma nga {N_IND} industri, një i ri sa herë që vini."),
 "sr": ("Svaki kadar je AI. Bez kamere, bez ekipe, bez lokacije.", f"Filmovi iz {N_IND} industrija, novi svaki put kad dođete."),
 "hr": ("Svaki kadar je AI. Bez kamere, bez ekipe, bez lokacije.", f"Filmovi iz {N_IND} industrija, novi svaki put kad dođete."),
 "sl": ("Vsak kader je UI. Brez kamere, brez ekipe, brez lokacije.", f"Filmi iz {N_IND} panog, nov ob vsakem obisku."),
 "bg": ("Всеки кадър е AI. Без камера, без екип, без локация.", f"Филми от {N_IND} индустрии, нов при всяко посещение."),
 "zh": ("每一帧都由AI生成。无需摄影机、摄制组或外景。", f"来自{N_IND}个行业的影片，每次访问都会播放新的一部。"),
}
REEL_UI = {"reel.prev": ("Претходен филм", "Previous film"), "reel.next": ("Следен филм", "Next film"), "reel.snd": ("Звук", "Sound"), "reel.play": ("Пушти", "Play")}
if SITE_V2: TX.update({"reel.h": REEL_TX["mk"][:1] + REEL_TX["en"][:1], "reel.p": (REEL_TX["mk"][1], REEL_TX["en"][1])}); TX.update(REEL_UI)
REEL_UI_X = {"sq": ("Filmi i mëparshëm", "Filmi tjetër", "Zëri", "Luaj"), "sr": ("Prethodni film", "Sledeći film", "Zvuk", "Pusti"), "hr": ("Prethodni film", "Sljedeći film", "Zvuk", "Pokreni"),
             "sl": ("Prejšnji film", "Naslednji film", "Zvok", "Predvajaj"), "bg": ("Предишен филм", "Следващ филм", "Звук", "Пусни"), "zh": ("上一部", "下一部", "声音", "播放")}

REEL_HTML = (f'''  <div class="sreel rv" id="sreel">
   <div class="vw"><video muted playsinline preload="none" disablepictureinpicture @a="aria-label:reel.vid"></video>
    <button type="button" class="sr-play" @a="aria-label:reel.play"><span aria-hidden="true">▶</span></button></div>
   <div class="sr-bar">
    <div class="sr-meta"><span class="sr-c"></span><b class="sr-t"></b></div>
    <div class="sr-ctl"><span class="sr-n" aria-hidden="true"></span>
     <button type="button" class="sr-prev" @a="aria-label:reel.prev"><span aria-hidden="true">‹</span></button>
     <button type="button" class="sr-snd" aria-pressed="false" @a="aria-label:reel.snd"><span aria-hidden="true">♪</span></button>
     <button type="button" class="sr-next" @a="aria-label:reel.next"><span aria-hidden="true">›</span></button></div>
   </div>
  </div>
''') if SITE_V2 else (f'''  <article class="film rv">
   <div class="vw"><video controls playsinline controlslist="nodownload noplaybackrate" disablepictureinpicture preload="none" poster="{u('media/showreel.jpg')}" src="{u('media/showreel.mp4')}" @a="aria-label:reel.vid"></video></div>
   <div class="meta"><h3 @="reel.t"></h3><span class="du">0:56</span>
    <div class="seg" role="group" @a="aria-label:reel.fmt"><button type="button" class="on" data-src="{u('media/showreel.mp4')}" data-poster="{u('media/showreel.jpg')}" @="reel.h169"></button><button type="button" data-v="1" data-src="{u('media/showreel_9x16.mp4')}" data-poster="{u('media/showreel_9x16.jpg')}" @="reel.v916"></button></div>
   </div>
  </article>
''')
REEL_JS = (f'<script>window.BD_SHOWREEL={SHOWREEL_JSON};</script><script src="showreel.js?v={{V}}" defer></script>') if SITE_V2 else ''
GAL_NAV = '#industries' if SITE_V2 else '#gallery'
VG_CLS, VG_ATTR = (' vgal', ' data-all="1"') if SITE_V2 else ('', '')
GAL_SECTION = '' if SITE_V2 else (f'''<section id="gallery" class="alt gal-s">
 <div class="wrap">
  <div class="eyebrow rv" @="gal.e"></div>
  <h2 class="sh rv" @="gal.h"></h2>
  <p class="sp rv" @="gal.p"></p>
  <div class="chips gchips rv" role="group" @a="aria-label:gal.filter">{GAL_CHIPS}</div>
  <ul class="gw" id="gw">
{GAL}
  </ul>
  <div class="gmore"><button type="button" class="btn b" id="gmore" hidden @="gal.more"></button></div>
  <p class="hint rv" @="ai.note"></p>
 </div>
</section>''')
# ------------------------------------------------------------------ v4 offer: court-rank ladder + configurator (offer/catalog.py is the only source)
# Prices are NOT in the HTML: the offer service picks the visitor's market from its IP (server side) and configurator.js fills
# [data-price-for]; without JS the cards say "Prices on request". Rank names stay English in every language.
OFFER = "/home/user/3p4e/projects/b2b-studio/offer"
sys.path.insert(0, OFFER); import catalog as OCAT, inject as OINJ
OC = OCAT.build()
RANK_IDS = OC["ladder_ids"] + ["custom"]
def _ot(l): return OC["langs"][l]
for _k in RANK_IDS:
    _mk, _en = _ot("mk"), _ot("en")
    if _k == "custom":
        TX["rk.custom.n"] = (_mk["ui"]["custom"], _en["ui"]["custom"]); TX["rk.custom.l1"] = (_mk["ui"]["custom_d"], _en["ui"]["custom_d"])
    else:
        TX[f"rk.{_k}.n"] = (_mk["packages"][_k]["name"], _en["packages"][_k]["name"])
        for _i, (_a, _b) in enumerate(zip(_mk["packages"][_k]["include"][:-1], _en["packages"][_k]["include"][:-1]), 1): TX[f"rk.{_k}.l{_i}"] = (_a, _b)
for _k in OC["ladder_ids"]:
    TX[f"rk.{_k}.o"] = (f'{OC["rank"][_k]} · {_mk["packages"][_k]["name"]}', f'{OC["rank"][_k]} · {_en["packages"][_k]["name"]}')
TX["rk.custom.o"] = (f'EMPEROR · {_mk["ui"]["custom"]}', f'EMPEROR · {_en["ui"]["custom"]}')
TX["rk.loading"] = (_ot("mk")["ui"]["loading"], _ot("en")["ui"]["loading"]); TX["rk.onreq"] = (_ot("mk")["ui"]["onreq"], _ot("en")["ui"]["onreq"])
TX["rk.market"] = (_ot("mk")["ui"]["market"], _ot("en")["ui"]["market"]); TX["rk.cta"] = (_ot("mk")["ui"]["configure"] if "configure" in _ot("mk")["ui"] else "Конфигурирај", "Configure")
TX["ft.priv"] = ("Приватност", "Privacy")
TX["ft.acct"] = ("Мој профил", "My account")
TX["nav.hunt"] = ("Лов на грешки", "Slop Hunt")
TX["rk.std"] = (_mk["packages"]["squire"]["include"][-1], _en["packages"]["squire"]["include"][-1])
TX["price.terms"] = (OINJ.TERMS["mk"], OINJ.TERMS["en"])
TX["price.p"] = ("Секој пакет е составен од ставките од ценовникот, со попуст за пакет. Можете да го зголемите или намалите секој пакет или да составите своја понуда (EMPEROR).",
                 "Every package is built from the items on our price list, with a package discount. Raise or lower any package, or build your own offer (EMPEROR).")
RANK_LANGS = {"mk": "mk", "en": "en", "sq": "sq", "sr": "sr", "sl": "sl", "zh": "zh", "hr": "hr", "bg": "bg"}   # site language -> catalogue language
def rank_tx(l):
    """Rank card strings for one site language, straight from the offer catalogue."""
    T = _ot(RANK_LANGS[l]); out = {"rk.loading": T["ui"]["loading"], "rk.onreq": T["ui"]["onreq"], "rk.market": T["ui"]["market"], "price.terms": OINJ.TERMS[RANK_LANGS[l]],
                                  "rk.std": T["packages"]["squire"]["include"][-1], "rk.custom.n": T["ui"]["custom"], "rk.custom.l1": T["ui"]["custom_d"]}
    out["rk.custom.o"] = f'EMPEROR · {T["ui"]["custom"]}'
    out["rk.cta"] = dict(mk="Конфигурирај", sr="Konfiguriši", sq="Konfiguro", sl="Prilagodi", en="Configure", zh="配置方案", hr="Konfiguriraj", bg="Конфигурирай")[RANK_LANGS[l]]
    for k in OC["ladder_ids"]:
        out[f"rk.{k}.n"] = T["packages"][k]["name"]
        out[f"rk.{k}.o"] = f'{OC["rank"][k]} · {T["packages"][k]["name"]}'
        for i, x in enumerate(T["packages"][k]["include"][:-1], 1): out[f"rk.{k}.l{i}"] = x
    return out
def rank_card(k):
    n = 1 if k == "custom" else len(OC["langs"]["en"]["packages"][k]["include"]) - 1
    lis = "".join(f'<li>{CHECK}<span @="rk.{k}.l{i}"></span></li>' for i in range(1, n + 1))
    hot = k == "prince"
    return (f'<article class="plan sm rk rv{" hot" if hot else ""}" data-pkg="{k}" data-rank="{OC["rank"][k]}">' + ('<span class="tag" @="p2.tag"></span>' if hot else "")
            + f'<h3 class="rkn">{OC["rank"][k]}</h3><div class="rks" @="rk.{k}.n"></div><div class="amt" data-price-for="{k}"><span class="ph" @="rk.loading"></span></div>'
            + f'<ul>{lis}</ul><a class="btn {"a" if hot else "b"} want" href="#contact" @="rk.cta"></a></article>')
RANKCARDS = "".join(rank_card(k) for k in RANK_IDS)
RANK_OPTS = "".join(f'<option value="{k}" @="rk.{k}.o"></option>' for k in RANK_IDS)

def plan(n, hot=False):
    per = f'<span class="per"><span @="p3.per"></span> · <span @="price.vat"></span></span>' if n == 3 else '<span class="per" @="price.vat"></span>'
    tag = '<span class="tag" @="p2.tag"></span>' if hot else ""
    lis = "".join(f'<li>{CHECK}<span @="p{n}.l{i}"></span></li>' for i in range(1, 5))
    return f"""<article class="plan rv{' hot' if hot else ''}">{tag}<h3 @="p{n}.n"></h3><div class="amt" @="p{n}.a"></div>{per}<ul>{lis}</ul>
<a class="btn {'a' if hot else 'b'}" href="#contact" data-pkg="p{n}.n" @="price.cta"></a></article>"""
def bundle(n):
    lis = "".join(f'<li>{CHECK}<span @="b{n}.l{i}"></span></li>' for i in range(1, 4))
    return f"""<article class="plan sm rv"><h3 @="b{n}.n"></h3><div class="amt" @="b{n}.a"></div><span class="per"><span @="b{n}.u"></span> · <span @="price.vat"></span></span><ul>{lis}</ul>
<a class="btn b" href="#contact" data-pkg="b{n}.n" @="price.cta"></a></article>"""
BUNDLES = "".join(bundle(i) for i in range(1, 7))
FAQ = "".join(f'<details class="rv"><summary><span @="q{i}"></span><i aria-hidden="true"></i></summary><p @="a{i}"></p></details>' for i in range(1, 7))
STEPS = "".join(f'<li class="step rv"><span class="n">0{i}</span><h3 @="s{i}.h"></h3><p @="s{i}.p"></p></li>' for i in range(1, 5))
I_PHONE = '<svg aria-hidden="true" viewBox="0 0 24 24" width="22" height="22"><path fill="currentColor" d="M6.6 10.8a15.1 15.1 0 006.6 6.6l2.2-2.2a1 1 0 011-.25 11.4 11.4 0 003.6.57 1 1 0 011 1V20a1 1 0 01-1 1A17 17 0 013 4a1 1 0 011-1h3.5a1 1 0 011 1c0 1.25.2 2.45.57 3.57a1 1 0 01-.25 1z"/></svg>'
I_MAIL = '<svg aria-hidden="true" viewBox="0 0 24 24" width="22" height="22"><path fill="currentColor" d="M20 4H4a2 2 0 00-2 2v12a2 2 0 002 2h16a2 2 0 002-2V6a2 2 0 00-2-2zm0 4.2l-8 5-8-5V6l8 5 8-5z"/></svg>'
I_WA = '<svg aria-hidden="true" viewBox="0 0 24 24" width="22" height="22"><path fill="currentColor" d="M12 2a10 10 0 00-8.6 15.1L2 22l5-1.3A10 10 0 1012 2zm0 18.2a8.2 8.2 0 01-4.2-1.15l-.3-.18-3 .78.8-2.9-.2-.3A8.2 8.2 0 1112 20.2zm4.5-6.1c-.25-.12-1.47-.72-1.7-.8s-.39-.12-.56.12-.64.8-.78.97-.29.18-.54.06a6.7 6.7 0 01-3.3-2.9c-.25-.43.25-.4.71-1.33a.45.45 0 00-.02-.42c-.06-.12-.56-1.34-.76-1.84s-.4-.42-.56-.43h-.48a.92.92 0 00-.66.31 2.8 2.8 0 00-.87 2.07 4.86 4.86 0 001 2.58 11.1 11.1 0 004.27 3.77c1.58.68 2.2.74 3 .62a2.55 2.55 0 001.68-1.18 2.1 2.1 0 00.14-1.18c-.06-.1-.23-.16-.48-.28z"/></svg>'
I_WEB = '<svg aria-hidden="true" viewBox="0 0 24 24" width="22" height="22"><path fill="currentColor" d="M12 2a10 10 0 100 20 10 10 0 000-20zm6.9 6h-2.95a15.7 15.7 0 00-1.38-3.56A8.03 8.03 0 0118.9 8zM12 4.04c.83 1.2 1.48 2.53 1.91 3.96h-3.82A13.6 13.6 0 0112 4.04zM4.26 14a8.2 8.2 0 010-4h3.38a16.5 16.5 0 000 4H4.26zm.82 2h2.95c.32 1.25.78 2.45 1.38 3.56A7.99 7.99 0 015.08 16zM8.03 8H5.08a7.99 7.99 0 014.33-3.56A15.7 15.7 0 008.03 8zM12 19.96A13.6 13.6 0 0110.09 16h3.82A13.6 13.6 0 0112 19.96zM14.34 14H9.66a14.7 14.7 0 010-4h4.68a14.7 14.7 0 010 4zm.25 5.56c.6-1.11 1.06-2.31 1.38-3.56h2.95a8.03 8.03 0 01-4.33 3.56zM16.36 14a16.5 16.5 0 000-4h3.38a8.2 8.2 0 010 4h-3.38z"/></svg>'
I_PIN = '<svg aria-hidden="true" viewBox="0 0 24 24" width="22" height="22"><path fill="currentColor" d="M12 2a7 7 0 00-7 7c0 5.25 7 13 7 13s7-7.75 7-13a7 7 0 00-7-7zm0 9.5A2.5 2.5 0 1114.5 9 2.5 2.5 0 0112 11.5z"/></svg>'
C = {k: E(v) for k, v in CONTACT.items()}
WAYS = "".join(x for x in (
    C["phone"] and f'<li class="rv"><a href="tel:{C["tel"]}">{I_PHONE}<span><small @="c.phone"></small><b>{C["phone"]}</b></span></a></li>',
    C["email"] and f'<li class="rv"><a href="mailto:{C["email"]}">{I_MAIL}<span><small @="c.mail"></small><b>{C["email"]}</b></span></a></li>',
    C["wa"] and f'<li class="rv"><a href="https://wa.me/{C["wa"]}" rel="noopener">{I_WA}<span><small @="c.wa"></small><b @="c.wa.v"></b></span></a></li>',
    C["web"] and f'<li class="rv"><a href="{C["web_href"]}" rel="noopener">{I_WEB}<span><small @="c.web"></small><b>{C["web"]}</b></span></a></li>',
    f'<li class="rv"><div>{I_PIN}<span><small @="c.where"></small><b @="c.where.v"></b></span></div></li>') if x)
FOOT_CT = "".join(x for x in (C["phone"] and f'<a href="tel:{C["tel"]}">{C["phone"]}</a>', C["email"] and f'<a href="mailto:{C["email"]}">{C["email"]}</a>',
                              C["web"] and f'<a href="{C["web_href"]}" rel="noopener">{C["web"]}</a>') if x)
CT_JS = json.dumps({k: CONTACT[k] for k in ("email",) if CONTACT[k]})

# ------------------------------------------------------------------ AI gallery, sectors, image -> motion, build-up
CLIP = {c[0]: c for c in G.CLIPS}
_INTRO = sorted(os.path.basename(f) for f in glob.glob(f"{OUT}/media/intro/*.mp4"))
_HC = {k: [f"media/g/{c[0]}.mp4" for c in G.CLIPS if c[2] == k] for k, *_ in G.SECTORS}
_HC["sec"] = [x for k in ("food", "wine", "steel", "auto", "pharma", "rec", "prod") for x in _HC[k]]
_HC["tl"] = [x for k in ("con", "re", "int", "energy") for x in _HC[k]]
for _k, *_x in CF_CATS: _HC[_k] = [f"films/{f['id']}.mp4" for f in CF if f["cat"] == _k]
_HC["bd"] = [p + ".mp4" for _i, p, _n, _t in BD]
subprocess.run([sys.executable, f"{WORK}/lite_encode.py", OUT], check=True)   # light copies for hero, splash and screensaver (gallery keeps full quality)
HERO_JSON = json.dumps({"intro": [f"media/lite/intro/{f}" for f in _INTRO], "cat": _HC}, separators=(",", ":"))
def loop(cid, cls="lv", poster=None):
    # muted in-view loop: no src until site.js sees it near the viewport; the poster shows first
    return f'<video class="{cls}" muted loop playsinline preload="none" poster="{u(poster or f"media/g/{cid}.jpg")}" data-loop="{u(f"media/g/{cid}.mp4")}" aria-hidden="true" tabindex="-1"></video>'
# gallery order: round-robin over the sectors, so the first rows already show the range
_by = {k: [c for c in G.CLIPS if c[2] == k] for k, *_ in G.SECTORS}; ORDER = []
while any(_by.values()):
    for k, *_ in G.SECTORS:
        if _by[k]: ORDER.append(_by[k].pop(0))
GAL_N0 = 12
GAL = "\n".join(f'''<li class="gt{' x' if i >= GAL_N0 else ''}{' w' if i % 9 == 0 else ''}" data-sec="{sec}"><figure>{loop(cid)}<span class="aib" aria-hidden="true">AI</span><figcaption><b @="g.{sec}"></b><span @="cl.{cid}"></span></figcaption></figure></li>''' for i, (cid, _s, sec, *_r) in enumerate(ORDER))
GAL_CHIPS = f'<button type="button" class="chip" data-g="all" aria-pressed="true"><span @="f.all"></span> <b>{len(G.CLIPS)}</b></button>' + "".join(
    f'<button type="button" class="chip" data-g="{k}" aria-pressed="false"><span @="g.{k}"></span> <b>{sum(1 for c in G.CLIPS if c[2] == k)}</b></button>' for k, *_ in G.SECTORS)
FILM_BY = {f[0]: f for f in FILMS}
SEC_TABS = "".join(f'<button type="button" role="tab" id="st-{fid}" aria-controls="sp-{fid}" aria-selected="{str(i == 0).lower()}" tabindex="{0 if i == 0 else -1}" @="{fid}.t"></button>' for i, (fid, _sh) in enumerate(G.SECTOR_SHOTS))
SEC_PANELS = "\n".join(f'''<div class="spanel" role="tabpanel" id="sp-{fid}" aria-labelledby="st-{fid}"{'' if i == 0 else ' hidden'}>
 <a class="sfilm" href="{u(f'films/{fid}.mp4')}" data-film="{fid}"><span class="im"><img src="{u(f'films/{fid}.jpg')}" @a="alt:{fid}.alt" width="960" height="540" loading="lazy" decoding="async"><span class="pl" aria-hidden="true"></span><span class="du">{mmss(DUR[fid])}</span></span>
  <span class="tx"><small @="sec.film"></small><span class="h3" @="{fid}.t"></span><span class="ln" @="{fid}.l"></span></span><span class="sr" @="work.play"></span></a>
 <div class="sside"><p class="sl" @="sec.shots"></p><ul class="sshots">{"".join(f'<li><figure>{loop(c)}<figcaption @="cl.{c}"></figcaption></figure></li>' for c in shots)}</ul></div>
</div>''' for i, (fid, shots) in enumerate(G.SECTOR_SHOTS))
I2V_CARDS = "\n".join(f'''<li class="pair rv"><div class="pp">
 <figure class="pi"><img src="{u(f'media/k/{G.kf_id(k)}.jpg')}" @a="alt:i2v.{cid}.t" width="960" height="528" loading="lazy" decoding="async"><span class="t" @="i2v.img"></span></figure>
 <span class="arr" aria-hidden="true"></span>
 <figure class="pv">{loop(cid, poster=f"media/g/{cid}_end.jpg")}<span class="t" @="i2v.vid"></span></figure></div>
 <div class="pc"><b @="i2v.{cid}.t"></b><p><small @="i2v.prompt"></small> <span @="i2v.{cid}.p"></span></p></div></li>''' for cid, k, *_ in G.I2V)
BU_TABS = "".join(f'<button type="button" role="tab" id="bt-{bk}" aria-controls="bv-{bk}" aria-selected="{str(i == 0).lower()}" tabindex="{0 if i == 0 else -1}" @="bu.{bk}"></button>' for i, (bk, *_r) in enumerate(G.BUILDS))
def bview(i, bk, stages):
    k0 = u(f"media/k/{G.kf_id(stages[0][0])}.jpg"); n = len(stages)
    steps = "".join(f'''<li><button type="button" data-kf="{u(f'media/k/{G.kf_id(k)}.jpg')}" data-clip="{u(f'media/g/{c}.mp4') if c else ''}"{' aria-current="step"' if j == 0 else ''}><img src="{u(f'media/k/{G.kf_id(k)}_t.jpg')}" alt="" width="320" height="176" loading="lazy" decoding="async"><span><i>{j + 1:02d}</i> <span @="bu.{bk}.{j}"></span></span></button></li>''' for j, (k, c, *_r) in enumerate(stages))
    return f'''<div class="bview{' few' if n <= 3 else ''}" role="tabpanel" id="bv-{bk}" aria-labelledby="bt-{bk}"{'' if i == 0 else ' hidden'}>
 <div class="bstage"><img class="bk" src="{k0}" alt="" width="960" height="528" loading="lazy" decoding="async"><video muted playsinline preload="none" aria-hidden="true" tabindex="-1"></video>
  <span class="bn" aria-hidden="true"><b>01</b> / {n:02d}</span><span class="bl" aria-live="polite"></span><span class="aib" aria-hidden="true">AI</span>
  <button type="button" class="bp" @a="aria-label:bu.pause;data-pause:bu.pause;data-play:bu.play"></button><div class="bprog"><i></i></div></div>
 <ol class="bsteps" style="--n:{n}" @a="aria-label:bu.steps">{steps}</ol>
</div>'''
BU_VIEWS = "\n".join(bview(i, bk, st) for i, (bk, _m, _e, st) in enumerate(G.BUILDS))

# site.js validates the form and opens a mailto: link (no backend). The form ships `hidden` and site.js shows it only after the submit
# handler is attached; the mailto: action is a second safety net, so a native submit can never send the fields to this web server.
FORM_OPEN, FORM_CLOSE = (f'<form class="form rv" id="qf" novalidate hidden>', '') if CONTACT["email"] else ('<!-- no email in brand.json: quote form left out', ' -->')
PAGE = f"""<!doctype html>
<html lang="mk">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="{ROBOTS}">
<link rel="canonical" href="{SITE_URL}/">
<title @="meta.title"></title>
<meta name="description" @a="content:meta.desc">
<meta name="theme-color" content="#0d0d0f">
<meta property="og:type" content="website">
<meta property="og:site_name" content="BIG DOGMA">
<meta property="og:title" @a="content:meta.title">
<meta property="og:description" @a="content:meta.desc">
<meta property="og:image" content="{SITE_URL}/media/og.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:url" content="{SITE_URL}/">
<meta property="og:locale" content="mk_MK"><meta property="og:locale:alternate" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{{"@context":"https://schema.org","@graph":[{{"@type":"Organization","@id":"{SITE_URL}/#org","name":"BIG DOGMA · AI STUDIO | MK","url":"{SITE_URL}/","logo":"{SITE_URL}/media/logo.png","email":"inf.unit@bigdogma.tech","founder":{{"@type":"Person","name":"Blagoj N."}},"description":"Online AI video studio: ads and branded films with no filming."}},{{"@type":"WebSite","@id":"{SITE_URL}/#site","url":"{SITE_URL}/","name":"BIG DOGMA","publisher":{{"@id":"{SITE_URL}/#org"}},"inLanguage":["mk","en","sq","sr","hr","sl","bg","zh"]}}]}}</script>
<link rel="icon" type="image/png" sizes="32x32" href="i32.png"><link rel="icon" type="image/png" sizes="64x64" href="i64.png"><link rel="apple-touch-icon" href="icon.png">
<link rel="preload" href="manrope-cyr.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="russo.ttf" as="font" type="font/ttf" crossorigin>
<link rel="preload" href="{u('media/hero.jpg')}" as="image">
<link rel="stylesheet" href="fx.css?v={{V}}">
<link rel="stylesheet" href="site.css?v={{V}}">
<script>try{{if(!sessionStorage.getItem('dogma_pre')&&!matchMedia('(prefers-reduced-motion: reduce)').matches&&!(navigator.connection&&navigator.connection.saveData))document.documentElement.classList.add('reel1')}}catch(e){{}}</script>
<noscript><style>.reel1 body::after{{display:none}}.pre{{display:none}}.rv{{opacity:1;transform:none}}#qf{{display:none}}</style></noscript>
<script>try{{var l=new URLSearchParams(location.search).get('lang')||localStorage.getItem('bd_lang');if(l&&l!=='mk'&&['en','sq','sr','hr','sl','bg','zh'].indexOf(l)>=0){{var d=document.documentElement;d.classList.add('l-en');setTimeout(function(){{d.classList.add('i18n')}},2500)}}}}catch(e){{}}</script>
</head>
<body>
<div id="bdbg" aria-hidden="true"><video autoplay muted loop playsinline preload="auto" poster="{u('media/hero.jpg')}" aria-hidden="true" tabindex="-1"><source src="{u('media/hero.mp4')}" type="video/mp4"></video></div>
<a class="skip" href="#main" @="skip"></a>
<span hidden @="pre.skip"></span>
<div class="aurora" aria-hidden="true"><i></i><i></i><i></i><i></i></div><div class="grain" aria-hidden="true"></div><div class="spot" aria-hidden="true"></div>

<nav class="nav" @a="aria-label:nav.label">
 <div class="wrap">
  <a class="brand" href="#top" @a="aria-label:nav.home"><span class="lfx" aria-hidden="true"><span class="lfx-in"></span></span><span class="bt"><b>BIG</b><b>DOGMA</b><small>AI STUDIO<i class="sep"></i>MK</small></span></a>
  <div class="links" id="menu">
   <a href="#showreel" @="nav.reel"></a><a href="#films" @="nav.work"></a><a href="{GAL_NAV}" @="nav.gal"></a><a href="#process" @="nav.how"></a><a href="#pricing" @="nav.price"></a><a href="#faq" @="nav.faq"></a><a href="slophunt.html" @="nav.hunt"></a><a href="#contact" @="nav.contact"></a>
   <a class="btn a mcta" href="#contact" @="nav.cta"></a>
  </div>
  <label class="lang"><span class="sr" @="nav.lang"></span><select class="langsel" @a="aria-label:nav.lang">{LANG_OPTS}</select></label>
  <a class="btn a cta" href="#contact" @="nav.cta"></a>
  <button class="burger" type="button" aria-expanded="false" aria-controls="menu" @a="aria-label:nav.menu"><i></i><i></i><i></i></button>
 </div>
</nav>

<header class="hero" id="top">
 <canvas class="embers" aria-hidden="true"></canvas>
 <div class="hud" aria-hidden="true"><i class="c c1"></i><i class="c c2"></i><i class="c c3"></i><i class="c c4"></i><div class="scan"></div>
  <div class="tag"><span class="rec"></span><span @="hud.tag"></span></div><div class="tc">TC 00:00:00:00</div>
  <div class="prompt"><div class="lbl"><span @="hud.prompt"></span><span class="st" @a="data-gen:hud.gen;data-done:hud.done">{E(mk('hud.gen'))}</span></div><div class="txt" @a="data-text:hud.text"></div><div class="bar"><i></i></div></div>
 </div>
 <div class="wrap">
  <span class="pill" @="hero.pill"></span>
  <h1 @h="hero.h1"></h1>
  <p class="sub" @="hero.sub"></p>
  <div class="btns"><a class="btn a" href="#showreel" @="hero.cta1"></a><a class="btn b" href="#contact" @="hero.cta2"></a></div>
  <p class="aino"><span class="dot" aria-hidden="true"></span><span @="hero.ai"></span></p>
 </div>
</header>

<main id="main">
<div class="marq" aria-hidden="true"><div class="row">{MARQ}{MARQ}</div></div>

<section class="stats-s">
 <div class="wrap"><div class="stats">
  <div class="stat rv"><div class="v"><span>7–</span><span data-to="10">10</span></div><div class="l" @="st1"></div></div>
  <div class="stat rv"><div class="v" data-to="0">0</div><div class="l" @="st2"></div></div>
  <div class="stat rv"><div class="v" data-to="2">2</div><div class="l" @="st3"></div></div>
  <div class="stat rv"><div class="v" data-to="3">3</div><div class="l" @="st4"></div></div>
 </div></div>
</section>

<section id="showreel" class="reel-s">
 <div class="wrap">
  <div class="eyebrow rv" @="reel.e"></div>
  <h2 class="sh rv" @="reel.h"></h2>
  <p class="sp rv" @="reel.p"></p>
{REEL_HTML}  <p class="hint rv" @="reel.note"></p>
 </div>
</section>

<section id="films" class="alt">
 <div class="wrap">
  <div class="eyebrow rv" @="work.e"></div>
  <h2 class="sh rv" @="work.h"></h2>
  <p class="sp rv" @="work.p"></p>
  <div class="chips rv" role="group" @a="aria-label:work.filter">
   <button type="button" class="chip" data-f="all" aria-pressed="true"><span @="f.all"></span> <b>{len(FILMS)}</b></button>
   <button type="button" class="chip" data-f="sec" aria-pressed="false"><span @="f.sec"></span> <b>{n_sec}</b></button>
   <button type="button" class="chip" data-f="tl" aria-pressed="false"><span @="f.tl"></span> <b>{n_tl}</b></button>
  </div>
  <ul class="grid" id="grid">
{FILM_CARDS}
  </ul>
  <p class="hint rv" @="work.note"></p>
 </div>
</section>
<section id="industries" class="sec cfs">
 <div class="wrap">
  <div class="eyebrow rv" @="cf.e"></div>
  <h2 class="sh rv" @="cf.h"></h2>
  <p class="sp rv" @="cf.p"></p>
  <div class="chips cchips rv" role="group" @a="aria-label:cf.filter">{CF_CHIPS}</div>
  <ul class="grid{VG_CLS}" id="cgrid"{VG_ATTR}>
{CF_CARDS}
  </ul>
  <div class="more-wrap"><button type="button" class="btn b cmore" hidden><span @="cf.more"></span> <b></b></button></div>
 </div>
</section>

<section id="sectors" class="sec-s">
 <div class="wrap">
  <div class="eyebrow rv" @="sec.e"></div>
  <h2 class="sh rv" @="sec.h"></h2>
  <p class="sp rv" @="sec.p"></p>
  <div class="tabs stabs rv" role="tablist" @a="aria-label:sec.tabs">{SEC_TABS}</div>
  <div class="spanels rv">
{SEC_PANELS}
  </div>
  <p class="hint rv" @="ai.note"></p>
 </div>
</section>

{GAL_SECTION}

<section id="i2v" class="i2v-s">
 <div class="wrap">
  <div class="eyebrow rv" @="i2v.e"></div>
  <h2 class="sh rv" @="i2v.h"></h2>
  <p class="sp rv" @="i2v.p"></p>
  <ul class="pairs">
{I2V_CARDS}
  </ul>
  <p class="hint rv" @="ai.note"></p>
 </div>
</section>

<section id="buildup" class="alt bu-s">
 <div class="wrap">
  <div class="eyebrow rv" @="bu.e"></div>
  <h2 class="sh rv" @="bu.h"></h2>
  <p class="sp rv" @="bu.p"></p>
  <div class="tabs btabs rv" role="tablist" @a="aria-label:bu.tabs">{BU_TABS}</div>
  <div class="bviews rv">
{BU_VIEWS}
  </div>
  <p class="hint rv" @="ai.note"></p>
 </div>
</section>

<section id="process">
 <div class="wrap">
  <div class="eyebrow rv" @="how.e"></div>
  <h2 class="sh rv" @="how.h"></h2>
  <p class="sp rv" @="how.p"></p>
  <ol class="steps">{STEPS}</ol>
  <div class="pm">
   <figure class="rv">
    <div class="box"><video controls playsinline controlslist="nodownload noplaybackrate" disablepictureinpicture preload="none" poster="{u('media/howto.jpg')}" src="{u('media/howto.mp4')}" @a="aria-label:how.vid"></video></div>
    <figcaption><b @="how.vt"></b><span @="how.vc"></span></figcaption>
   </figure>
   <figure class="rv">
    <div class="cmp" @a="aria-label:cmp.aria" role="group"><video muted loop playsinline preload="none" poster="{u('media/kf_terrace.jpg')}" data-src="{u('media/ai_terrace.mp4')}" aria-hidden="true"></video><img src="{u('media/kf_terrace.jpg')}" @a="alt:cmp.alt" width="1280" height="704" loading="lazy"><div class="hd"></div><span class="t t1" @="cmp.l"></span><span class="t t2" @="cmp.r"></span>
     <input type="range" min="0" max="100" value="50" @a="aria-label:cmp.aria"></div>
    <figcaption><b @="cmp.t"></b><span @="cmp.c"></span></figcaption>
   </figure>
  </div>
 </div>
</section>

<section id="pricing" class="alt">
 <div class="wrap">
  <div class="eyebrow rv" @="price.e"></div>
  <h2 class="sh rv" @="price.h"></h2>
  <p class="sp rv" @="price.p"></p>
  <p class="mkt rv" data-bd-market><span @="rk.market"></span></p>
  <noscript><p class="terms" @="rk.onreq"></p></noscript>
  <div class="plans bundles ranks">{RANKCARDS}</div>
  <p class="terms rv" @="rk.std"></p>
  <p class="terms rv" @="price.terms"></p>
 </div>
</section>

<section id="faq">
 <div class="wrap narrow">
  <div class="eyebrow rv" @="faq.e"></div>
  <h2 class="sh rv" @="faq.h"></h2>
  <div class="faq">{FAQ}</div>
 </div>
</section>

<section id="contact" class="contact alt">
 <div class="wrap">
  <!-- AI logo render instead of the drawn canvas ignition (owner 2026-11-27); loads when scrolled into view (fx.js video[data-src]) -->
  <video class="logo-film" muted loop playsinline preload="none" poster="media/intro/smoke_reveal.jpg" data-src="media/lite/intro/smoke_reveal.mp4" aria-hidden="true"></video>
  <div class="eyebrow rv" @="c.e"></div>
  <h2 class="sh rv" @="c.h"></h2>
  <p class="sp rv" @="c.p"></p>
  <div class="cgrid">
   <!-- contact details come from brand/brand.json (only filled-in fields are shown); edit it there and re-run gen_site.py -->
   <ul class="ways">{WAYS}</ul>
   {FORM_OPEN}
    <h3 @="fm.h"></h3>
    <div class="row2">
     <label><span @="fm.name"></span><input name="name" autocomplete="name" required></label>
     <label><span @="fm.company"></span><input name="company" autocomplete="organization"></label>
    </div>
    <div class="row2">
     <label><span @="fm.email"></span><input name="email" type="email" autocomplete="email" required></label>
     <label><span @="fm.phone"></span><input name="phone" type="tel" autocomplete="tel"></label>
    </div>
    <label><span @="fm.pkg"></span><select name="package"><option value="p0" @="fm.pkg0"></option>{RANK_OPTS}</select></label>
    <label><span @="fm.msg"></span><textarea name="message" rows="4" required @a="placeholder:fm.msg.ph"></textarea></label>
    <p class="err" role="alert" hidden @="fm.err"></p>
    <button class="btn a" type="submit" @="fm.send"></button>
    <p class="fnote" @="fm.note"></p>
   </form>{FORM_CLOSE}
  </div>
 </div>
</section>
</main>

<footer class="foot">
 <div class="wrap">
  <div class="fg">
   <div><img src="{u('media/logo.png')}" width="1600" height="400" @a="alt:logo.alt" loading="lazy"><p class="ai" @="ft.ai"></p></div>
   <div class="fc2">
    {FOOT_CT}
   </div>
   <div class="fnl"><a href="#showreel" @="nav.reel"></a><a href="#films" @="nav.work"></a><a href="{GAL_NAV}" @="nav.gal"></a><a href="#process" @="nav.how"></a><a href="#pricing" @="nav.price"></a><a href="#faq" @="nav.faq"></a><a href="#contact" @="nav.contact"></a></div>
  </div>
  <div class="fb"><span @="ft.rights"></span><a href="privacy.html" @="ft.priv"></a><a href="account.html" @="ft.acct"></a><a href="slophunt.html" @="nav.hunt"></a><a href="#top" @="ft.top"></a></div>
 </div>
</footer>

<dialog class="lb" id="lb" aria-labelledby="lbT">
 <div class="in">
  <button class="x" type="button" data-close @a="aria-label:lb.close">×</button>
  <div class="lv"><video controls playsinline controlslist="nodownload noplaybackrate" disablepictureinpicture preload="metadata"></video></div>
  <div class="meta"><div class="mt"><h3 id="lbT"></h3><p></p></div>
   <div class="pn"><button type="button" data-step="-1" @a="aria-label:lb.prev">‹</button><button type="button" data-step="1" @a="aria-label:lb.next">›</button></div></div>
  <p class="ai" @="lb.ai"></p>
 </div>
</dialog>

<script>window.BD_FILMS={FILM_JSON};window.BD_CONTACT={CT_JS};</script>
<script src="i18n.js?v={{V}}"></script>
<script src="dogma_logo.js?v={{V}}"></script><script src="mark.js?v={{V}}"></script><script src="fx.js?v={{V}}"></script><script src="reel.js?v={{V}}"></script><script src="vplay.js?v={{V}}"></script><script src="site.js?v={{V}}"></script><script src="slop.js?v={{V}}"></script>
<script src="logo_fx/mark_data.js?v={{V}}"></script><script src="logo_fx/logo_fx.js?v={{V}}"></script><script src="logo_fx/hdr/list.js?v={{V}}"></script><script src="logo_fx/reel_bb.js?v={{V}}"></script><script src="logo_fx/hdr.js?v={{V}}"></script>
<link rel="stylesheet" id="bd-offer-css" href="/api/offer/static/configurator.css?v={OINJ.VERSION}"><script defer id="bd-offer-js" src="/api/offer/static/configurator.js?v={OINJ.VERSION}" data-api="/api/offer" data-site="1"></script>
{REEL_JS}
<script>window.DOGMA_HERO={HERO_JSON};</script><script src="logo_fx/hero_bg.js?v={{V}}"></script><script src="chat.js?v={{V}}" defer></script>
</body>
</html>
"""

# ------------------------------------------------------------------ expand @ markers
used = set()
def val(k):
    if k not in TX: raise KeyError(k)
    used.add(k); return TX[k][0]
def expand(page):
    # attributes: @a="attr:key;attr2:key2"  -> attr="mk" ... data-ia="..."
    def fa(m):
        spec = m.group(1); out = []
        for p in spec.split(";"):
            a, k = p.split(":"); out.append(f'{a}="{E(val(k))}"')
        return " ".join(out) + f' data-ia="{spec}"'
    page = re.sub(r'@a="([^"]+)"', fa, page)
    # text / html content: <tag ... @="key" ...></tag>  (empty element in the template)
    def fc(m):
        tag, pre, kind, key, post = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
        v = val(key); attr = "data-ih" if kind == "h" else "data-i"
        body = v if kind == "h" else E(v, quote=False)
        return f'<{tag}{pre} {attr}="{key}"{post}>{body}</{tag}>'
    page = re.sub(r'<(\w+)([^<>]*?)\s@(h?)="([^"]+)"([^<>]*)></\1>', fc, page)
    # void/option elements handled above; anything left is a bug
    left = re.findall(r'\s@h?="[^"]+"', page)
    if left: raise SystemExit(f"unexpanded markers: {left[:5]}")
    return page

V = subprocess.run(["date", "+%Y%m%d%H%M"], capture_output=True, text=True).stdout.strip()
page = expand(PAGE.replace("{V}", V))
missing = set(TX) - used
# Since the v3 go-live (5 Dec 2026) index.html is the v3 home page (v3/dist/index.html, built by v3/prerender.js).
# This build is the content source that v3 reads, so it is written as classic.html and kept out of search results.
open(f"{OUT}/{PAGE_NAME}", "w", encoding="utf-8").write(page)
i18n = {"mk": {k: v[0] for k, v in TX.items()}, "en": {k: v[1] for k, v in TX.items()}}
# five more languages (owner, 2026-11-26): sq, sr, hr, sl, bg come from translate_site.py (Gemini, cached per English string);
# the source strings are exported here, and a key without a translation yet falls back to English
json.dump({k: list(v) for k, v in TX.items()}, open(f"{WORK}/tx_src.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
_X = json.load(open(f"{WORK}/i18n_extra.json", encoding="utf-8")) if os.path.exists(f"{WORK}/i18n_extra.json") else {}
for _l in ("sq", "sr", "hr", "sl", "bg", "zh"): i18n[_l] = {k: _X.get(_l, {}).get(k) or v[1] for k, v in TX.items()}
# per-market prices (owner 2026-11-27, prices_by_lang.json): each language shows its own country's prices, over the translations
_P = json.load(open(f"{WORK}/prices_by_lang.json", encoding="utf-8")) if os.path.exists(f"{WORK}/prices_by_lang.json") else {}
for _l, _kv in _P.items():
    if _l in i18n: i18n[_l].update({k: v for k, v in _kv.items() if k in TX})
for _l in i18n: i18n[_l].update(rank_tx(_l))
VG_TX = {"mk": ("Видео галерија", "Видео галерија", "Сите наши AI филмови по индустрија. Изберете индустрија или разгледајте ги сите.", "Видео галерија"),
 "en": ("Video gallery", "Video gallery", "All our AI films by industry. Pick an industry or browse them all.", "Video gallery"),
 "sq": ("Galeria e videove", "Galeria e videove", "Të gjithë filmat tanë AI sipas industrisë. Zgjidhni një industri ose shikojini të gjithë.", "Galeria e videove"),
 "sr": ("Video galerija", "Video galerija", "Svi naši AI filmovi po industriji. Izaberite industriju ili pogledajte sve.", "Video galerija"),
 "hr": ("Video galerija", "Video galerija", "Svi naši AI filmovi po industriji. Odaberite industriju ili pogledajte sve.", "Video galerija"),
 "sl": ("Video galerija", "Video galerija", "Vsi naši AI filmi po panogah. Izberite panogo ali si oglejte vse.", "Video galerija"),
 "bg": ("Видео галерия", "Видео галерия", "Всички наши AI филми по индустрии. Изберете индустрия или разгледайте всички.", "Видео галерия"),
 "zh": ("视频库", "视频库", "按行业浏览我们的全部AI影片。选择一个行业，或浏览全部。", "视频库")}
for _l in (i18n if SITE_V2 else ()):
    i18n[_l]["cf.e"], i18n[_l]["cf.h"], i18n[_l]["cf.p"], i18n[_l]["nav.gal"] = VG_TX[_l]
for _l in (i18n if SITE_V2 else ()):   # showreel copy in all 8 languages (v2 build only)
    i18n[_l]["reel.h"], i18n[_l]["reel.p"] = REEL_TX[_l]
    if _l in REEL_UI_X: i18n[_l].update(dict(zip(("reel.prev", "reel.next", "reel.snd", "reel.play"), REEL_UI_X[_l])))   # v4: rank cards from the offer catalogue (prices come from the offer service)
NOCITY_TX = {   # owner 2026-11-28: online studio, no city anywhere; brand line only
 "mk": ("BIG DOGMA · AI STUDIO | MK", "AI видео за вашиот бизнис: реклами и брендирани филмови без снимање, готови за 7–10 дена по одобрување на клучните кадри. Онлајн AI студио за Македонија, Балканот и Европа.", "AI STUDIO | MK", "Следен чекор: 15 минути онлајн разговор. Кажете ни што продавате и каде сакате да го прикажете.", "Онлајн студио", "BIG DOGMA · AI STUDIO | MK"),
 "en": ("BIG DOGMA · AI STUDIO | MK", "AI video for your business: ads and branded films with no filming, ready 7–10 days after key-frame approval. An online AI studio for North Macedonia, the Balkans and Europe.", "AI STUDIO | MK", "Next step: a 15-minute online call. Tell us what you sell and where you want to show it.", "Online studio", "BIG DOGMA · AI STUDIO | MK"),
 "sq": ("BIG DOGMA · AI STUDIO | MK", "Video AI për biznesin tuaj: reklama dhe filma të markës pa xhirime, gati 7–10 ditë pas miratimit të kuadrove kryesore. Studio AI online për Maqedoninë e Veriut, Ballkanin dhe Evropën.", "AI STUDIO | MK", "Hapi i radhës: një bisedë online 15-minutëshe. Na tregoni çfarë shitni dhe ku dëshironi ta shfaqni.", "Studio online", "BIG DOGMA · AI STUDIO | MK"),
 "sr": ("BIG DOGMA · AI STUDIO | MK", "AI video za vaš biznis: reklame i brendirani filmovi bez snimanja, gotovi za 7–10 dana po odobrenju ključnih kadrova. Onlajn AI studio za Makedoniju, Balkan i Evropu.", "AI STUDIO | MK", "Sledeći korak: 15 minuta onlajn razgovora. Recite nam šta prodajete i gde želite da to prikažete.", "Onlajn studio", "BIG DOGMA · AI STUDIO | MK"),
 "hr": ("BIG DOGMA · AI STUDIO | MK", "AI video za vaše poslovanje: reklame i brendirani filmovi bez snimanja, gotovi 7–10 dana nakon odobrenja ključnih kadrova. Online AI studio za Makedoniju, Balkan i Europu.", "AI STUDIO | MK", "Sljedeći korak: 15 minuta online razgovora. Recite nam što prodajete i gdje to želite prikazati.", "Online studio", "BIG DOGMA · AI STUDIO | MK"),
 "sl": ("BIG DOGMA · AI STUDIO | MK", "AI video za vaše podjetje: oglasi in blagovni filmi brez snemanja, pripravljeni 7–10 dni po potrditvi ključnih kadrov. Spletni AI studio za Makedonijo, Balkan in Evropo.", "AI STUDIO | MK", "Naslednji korak: 15-minutni spletni pogovor. Povejte nam, kaj prodajate in kje želite to pokazati.", "Spletni studio", "BIG DOGMA · AI STUDIO | MK"),
 "bg": ("BIG DOGMA · AI STUDIO | MK", "AI видео за вашия бизнес: реклами и брандирани филми без снимане, готови 7–10 дни след одобрение на ключовите кадри. Онлайн AI студио за Македония, Балканите и Европа.", "AI STUDIO | MK", "Следваща стъпка: 15-минутен онлайн разговор. Кажете ни какво продавате и къде искате да го покажете.", "Онлайн студио", "BIG DOGMA · AI STUDIO | MK"),
 "zh": ("BIG DOGMA · AI STUDIO | MK", "为您的业务打造AI视频：无需实拍的广告与品牌影片，关键画面确认后7–10天交付。面向北马其顿、巴尔干和欧洲的在线AI工作室。", "AI STUDIO | MK", "下一步：15分钟在线沟通。告诉我们您销售什么、希望在哪里展示。", "在线工作室", "BIG DOGMA · AI STUDIO | MK")}
for _l in i18n:
    if _l in NOCITY_TX:
        i18n[_l]["meta.title"], i18n[_l]["meta.desc"], i18n[_l]["hero.pill"], i18n[_l]["c.p"], i18n[_l]["c.where.v"], i18n[_l]["logo.alt"] = NOCITY_TX[_l]
PRIV_L = dict(mk="Приватност", en="Privacy", sq="Privatësia", sr="Privatnost", hr="Privatnost", sl="Zasebnost", bg="Поверителност", zh="隐私")
for _l in i18n: i18n[_l]["ft.priv"] = PRIV_L.get(_l, "Privacy")
HUNT_L = dict(mk="Лов на грешки", en="Slop Hunt", sq="Gjueti gabimesh", sr="Lov na greške", hr="Lov na greške", sl="Lov na napake", bg="Лов на грешки", zh="找瑕疵")
for _l in i18n: i18n[_l]["nav.hunt"] = HUNT_L.get(_l, "Slop Hunt")
CATALL_L = dict(mk="Сите {n} →", en="All {n} →", sq="Të gjitha {n} →", sr="Svih {n} →", hr="Svih {n} →", sl="Vseh {n} →", bg="Всички {n} →", zh="全部 {n} 部 →")
MORECAT_L = dict(mk="Уште индустрии", en="More industries", sq="Më shumë industri", sr="Još industrija", hr="Još industrija", sl="Več panog", bg="Още индустрии", zh="更多行业")
for _l in i18n: i18n[_l]["cf.catall"] = CATALL_L.get(_l, CATALL_L["en"]); i18n[_l]["cf.morecat"] = MORECAT_L.get(_l, MORECAT_L["en"])
ACCT_L = dict(mk="Мој профил", en="My account", sr="Moj nalog", hr="Moj račun", sl="Moj račun", sq="Llogaria ime", bg="Моят профил", zh="我的账户")
for _l in i18n: i18n[_l]["ft.acct"] = ACCT_L.get(_l, "My account")
open(f"{OUT}/i18n.js", "w", encoding="utf-8").write("window.BD_I18N=" + json.dumps(i18n, ensure_ascii=False, separators=(",", ":")) + ";\n")

# fx layer: copy, with three small adaptations (re-read the HUD prompt per run so the language toggle reaches it,
# swap the poster with the showreel format, nav selector)
fx = open(f"{S}/fx/fx.js", encoding="utf-8").read()
a1 = "st = hp.querySelector('.st'), full = txt.dataset.text, lab = st.textContent, ok = st.dataset.done;\n    const run = () => { st.textContent = lab; typeInto(txt, full, RM ? 0 : 28, bar, () => { st.textContent = ok; setTimeout(run, 5200); }); };"
# HUD: re-read the prompt per run and make the loop restartable (window.BD_HUD.restart), so the language switch retypes it at once
b1 = ("st = hp.querySelector('.st'); let tok = 0, tm = 0;\n"
      "    const run = () => { const my = ++tok, text = txt.dataset.text; let i = 0; clearTimeout(tm); st.textContent = st.dataset.gen; txt.classList.add('typing');\n"
      "      const step = () => { if (my !== tok) return; txt.textContent = text.slice(0, i); bar.style.width = (100 * i / text.length) + '%';\n"
      "        if (i++ < text.length) tm = setTimeout(step, RM ? 0 : 28); else { txt.classList.remove('typing'); st.textContent = st.dataset.done; tm = setTimeout(run, 5200); } }; step(); };\n"
      "    window.BD_HUD = { restart: run };")
# preloader: schedule the auto-hide first and never let a missing logo script (dogma_logo.js / mark.js) leave the overlay up
a4 = "let L = null; fontReady.then(() => { L = logo(cv, { lite: innerWidth < 800, transparent: true }); L.play(0); setTimeout(hide, 4700); });"
b4 = "let L = null; fontReady.then(() => { setTimeout(hide, 4700); try { L = logo(cv, { lite: innerWidth < 800, transparent: true }); L.play(0); } catch (e) { hide(); } });"
a5 = "setTimeout(() => { L && L.stop(); pre.remove(); }, 1000); };"; b5 = "setTimeout(() => { try { L && L.stop(); } catch (e) {} pre.remove(); }, 1000); };"
a2 = "v.src = b.dataset.src;"; b2 = "if (b.dataset.poster) v.poster = b.dataset.poster; if (window.BDV) BDV.attach(v, b.dataset.src, true); else v.src = b.dataset.src;"
a3 = "const nav = $('nav');"; b3 = "const nav = $('.nav');"
# reveal: .rv is hidden only under html.rvjs, set here once the IntersectionObserver exists, so a failed fx.js leaves everything visible
a6 = "$$('.rv,[data-to],video[data-src],[data-type]').forEach(el => io.observe(el));"; b6 = "document.documentElement.classList.add('rvjs');\n  " + a6
for a, b in ((a1, b1), (a2, b2), (a3, b3), (a4, b4), (a5, b5), (a6, b6)):
    assert fx.count(a) == 1, a[:40]; fx = fx.replace(a, b)
open(f"{OUT}/fx.js", "w", encoding="utf-8").write(fx)
fx = fx.replace("DOGMA pitch-site effects (shared).", "BIG DOGMA web effects.")
open(f"{OUT}/fx.js", "w", encoding="utf-8").write(fx)
css = open(f"{S}/fx/fx.css", encoding="utf-8").read().replace("DOGMA pitch-site effects layer (shared by all 12 pages).", "BIG DOGMA web effects layer.")
open(f"{OUT}/fx.css", "w", encoding="utf-8").write(css)
for f in ("dogma_logo.js", "mark.js"): shutil.copy(f"{S}/fx/{f}", f"{OUT}/{f}")
os.makedirs(f"{OUT}/logo_fx", exist_ok=True)
for f in ("mark_data.js", "logo_fx.js", "skins.js", "hdr.js", "hero_bg.js", "reel_bb.js"): shutil.copy(f"{WORK}/logo_fx/{f}", f"{OUT}/logo_fx/{f}")
shutil.rmtree(f"{OUT}/logo_fx/hdr", ignore_errors=True); shutil.copytree(f"{WORK}/logo_fx/hdr", f"{OUT}/logo_fx/hdr")
shutil.copy(f"{S}/brand/fonts/RussoOne-400.ttf", f"{OUT}/russo.ttf")
for f in ("manrope-cyr.woff2", "manrope-lat.woff2", "manrope-latx.woff2"): shutil.copy(f"{WORK}/fonts/{f}", f"{OUT}/{f}")
for f in ("site.css", "site.js", "slop.js", "reel.js", "vplay.js", "showreel.js", "robots.txt", "404.html", "privacy.html", "account.html", "slophunt.html", "hunt.js"): shutil.copy(f"{WORK}/{f}", f"{OUT}/{f}")
shutil.copy("/home/user/3p4e/projects/b2b-studio/chat/chat.js", f"{OUT}/chat.js")   # chat avatar widget (chat/chat.py serves /api/chat)
os.makedirs(f"{OUT}/vendor", exist_ok=True)   # hls.js for adaptive streaming (Apache-2.0)
for f in ("hls.light.min.js", "README.txt"): shutil.copy(f"{WORK}/vendor/{f}", f"{OUT}/vendor/{f}")
os.makedirs(f"{OUT}/media", exist_ok=True); shutil.copy(f"{WORK}/h3_mark.png", f"{OUT}/media/h3_mark.png")   # the MiniMax H3 mark for H3 thumbnails (site + pitch pages)
import datetime
open(f"{OUT}/sitemap.xml", "w").write(f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{SITE_URL}/</loc><lastmod>{datetime.date.today()}</lastmod></url><url><loc>{SITE_URL}/v3/privacy.html</loc><lastmod>{datetime.date.today()}</lastmod></url><url><loc>{SITE_URL}/v3/slophunt.html</loc><lastmod>{datetime.date.today()}</lastmod></url></urlset>
''')
pub = page + open(f"{OUT}/i18n.js", encoding="utf-8").read()
bad = ["example.mk", "example.com", "XXX", "googleapis", "gstatic"] + [x for x, f in (("tel:", "phone"), ("WhatsApp", "whatsapp"), ("wa.me", "whatsapp")) if not CONTACT[f]]
leak = [x for x in bad if x.lower() in pub.lower()]
if leak: raise SystemExit(f"placeholder / unused contact text or third-party host in the page or i18n.js: {leak}")
print("OK", len(page), "bytes;", len(TX), "keys; unused:", sorted(missing))
