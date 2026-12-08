#!/usr/bin/env python3
"""Sector pitch pages + email drafts (owner 3 Dec 2026: "go with the mix for all 36"). Part 1 companies get a private page with three of our
films from their sector (our concept films for other brands, or the studio's sector films), the offer and an offer PDF; the email opens
with their own news. Same page engine as the showcase pitches (new_pitches -> pitch_v3).
  python3 sector_pitch.py <leads.py> [key ...]     -> /dev/shm/pub/<token>/ and <scratchpad>/email_new/email_<key>.{html,txt,json}
Leads (addresses) and tokens stay private (scratchpad + server), never in the repo. Nothing is sent here."""
import os, sys, json, shutil, subprocess, runpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import new_pitches as N
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "outreach", "email")); import ai_line as AIL
S = N.S; CUT = f"{S}/showcase_cut"; SEC = "/dev/shm/secf"; STAGE = "/dev/shm/sec_fin"
# film id -> (title, {lang: line}); concept films keep their English titles (they are names)
def _c(brand):
    return {"en": f"Concept film for {brand} (not commissioned).", "mk": f"Концепт филм за {brand} (не е нарачан).",
            "sr": f"Koncept film za {brand} (nije naručen).", "sq": f"Film koncept për {brand} (i pa porositur).",
            "fr": f"Film conceptuel pour {brand} (non commandé)."}
def _m(en, mk, sr, sq):
    return {"en": f"Studio film for the {en} sector, with original music.", "mk": f"Студиски филм за {mk}, со оригинална музика.",
            "sr": f"Studijski film za sektor {sr}, sa originalnom muzikom.", "sq": f"Film studioje për sektorin e {sq}, me muzikë origjinale."}
def _s(en, mk, sr, sq):
    return {"en": f"Studio film for the {en} sector, with original music.", "mk": f"Студиски филм за {mk}, со оригинална музика.",
            "sr": f"Studijski film za sektor {sr}, sa originalnom muzikom.", "sq": f"Film studioje për sektorin e {sq}, me muzikë origjinale."}
F = {"riviera": ("Drawn by Water", _c("Riviera")), "riviera_b": ("Golden Hour Lines", _c("Riviera")), "riviera_c": ("Into the Cove", _c("Riviera")),
     "clonakilty": ("A Storm in a Glass", _c("Clonakilty Distillery")), "clonakilty_b": ("From Barley to Bottle", _c("Clonakilty Distillery")),
     "clonakilty_c": ("Atlantic Light", _c("Clonakilty Distillery")),
     "eldrive": ("Rivers of Light", _c("Eldrive")), "eldrive_b": ("Charged at Dawn", _c("Eldrive")), "eldrive_c": ("Four Seasons", _c("Eldrive")),
     "swissarabian": ("Scent You Can See", _c("Swiss Arabian")), "swissarabian_b": ("Oud", _c("Swiss Arabian")), "swissarabian_c": ("Marine", _c("Swiss Arabian")),
     "dyness2": ("Lights Stay On", _c("Dyness")), "dyness_b": ("Quiet Power", _c("Dyness")), "dyness_c": ("Through the Storm", _c("Dyness")),
     "quick2": ("Second Shine", _c("Quick Sigorta")), "quick_b": ("Rain Check", _c("Quick Sigorta")), "quick_c": ("Every Mile", _c("Quick Sigorta")),
     "smokva2": ("Morning in the Bay", _c("Smokva Bay")), "smokva_b": ("Stone and Sea", _c("Smokva Bay")), "smokva_c": ("Slow Days", _c("Smokva Bay")),
     "onedrop": ("One Drop", {"en": "Studio concept film: one drop, one product, no shoot.", "mk": "Студиски концепт филм: една капка, еден производ, без снимање.",
                              "sr": "Studijski koncept film: jedna kap, jedan proizvod, bez snimanja.", "sq": "Film koncept studioje: një pikë, një produkt, pa xhirime."}),
     "flexled_d": ("Light in Motion", {"en": "Concept film for flexible LED: strip, curved wall, column, window, stage."}),
     "flexled_e": ("Shape of Light", {"en": "Concept film for flexible LED: wave panel, sphere, ceiling, staircase, 3D billboard."}),
     "led_showreel": ("Content for transparent and flexible LED", {"en": "Facade, window, column, curved wall and 3D corner: original loops for each shape."}),
     "sector_wine": ("Wineries", _s("wine", "винарии", "vinarija", "verës")), "sector_food": ("Food industry", _s("food", "прехранбената индустрија", "prehrambene industrije", "ushqimit")),
     "sector_pharma": ("Pharma", _s("pharma", "фармацијата", "farmacije", "farmacisë")), "sector_automotive": ("Automotive", _s("automotive", "автомобилската индустрија", "automobilske industrije", "automjeteve")),
     "sector_real_estate": ("Real estate", _s("real estate", "недвижностите", "nekretnina", "pasurive të paluajtshme")),
     "sector_product_launch": ("Product launch", _s("product launch", "лансирање производи", "lansiranja proizvoda", "lansimit të produkteve")),
     "sector_recruitment": ("Recruitment", _s("employer branding", "вработување", "zapošljavanja", "punësimit")),
     "timelapse_solar": ("Solar timelapse", _s("solar", "соларните системи", "solarnih sistema", "sistemeve diellore")),
     "timelapse_developer": ("For developers", _s("real estate", "инвеститорите во градба", "investitora u gradnji", "investitorëve në ndërtim")),
     # wave 3 (3 Dec): eight studio sector films with music, no voice
     "sec_cosmetics": ("First Light", _m("cosmetics", "козметиката", "kozmetike", "kozmetikës")),
     "sec_furniture": ("The Kitchen at Seven", _m("furniture and interiors", "мебелот и ентериерите", "nameštaja i enterijera", "mobilieve dhe interierit")),
     "sec_water": ("Source", _m("bottled water and drinks", "водата и пијалаците", "vode i pića", "ujit dhe pijeve")),
     "sec_spa": ("Steam", _m("spa and wellness", "спа и велнес", "spa i velnesa", "spa dhe mirëqenies")),
     "sec_clinic": ("The Clinic", _m("private clinics", "приватните клиники", "privatnih klinika", "klinikave private")),
     "sec_heatpump": ("Quiet Winter", _m("heating and heat pumps", "греењето и топлинските пумпи", "grejanja i toplotnih pumpi", "ngrohjes dhe pompave të nxehtësisë")),
     "sec_bank": ("Morning in the City", _m("banking", "банкарството", "bankarstva", "bankar")),
     "sec_education": ("First Day", _m("education", "образованието", "obrazovanja", "arsimit"))}
# local titles for the studio's own sector films (concept films for other brands keep their names)
TT = {"sector_wine": dict(mk="Винарии", sr="Vinarije", sq="Kantina vere"), "sector_food": dict(mk="Прехранбена индустрија", sr="Prehrambena industrija", sq="Industria ushqimore"),
      "sector_pharma": dict(mk="Фармација", sr="Farmacija", sq="Farmacia"), "sector_automotive": dict(mk="Автомобили", sr="Automobili", sq="Automjete"),
      "sector_real_estate": dict(mk="Недвижности", sr="Nekretnine", sq="Pasuri të paluajtshme"), "sector_product_launch": dict(mk="Лансирање производ", sr="Lansiranje proizvoda", sq="Lansim produkti"),
      "sector_recruitment": dict(mk="Вработување", sr="Zapošljavanje", sq="Punësimi"), "timelapse_solar": dict(mk="Соларен тајмлапс", sr="Solarni tajmlaps", sq="Timelapse diellor"),
      "timelapse_developer": dict(mk="За инвеститори", sr="Za investitore", sq="Për investitorët"),
      "sec_cosmetics": dict(mk="Прва светлина", sr="Prvi zraci", sq="Drita e parë"), "sec_furniture": dict(mk="Кујната во седум", sr="Kuhinja u sedam", sq="Kuzhina në orën shtatë"),
      "sec_water": dict(mk="Извор", sr="Izvor", sq="Burimi"), "sec_spa": dict(mk="Пареа", sr="Para", sq="Avull"), "sec_clinic": dict(mk="Клиниката", sr="Klinika", sq="Klinika"),
      "sec_heatpump": dict(mk="Тивка зима", sr="Tiha zima", sq="Dimër i qetë"), "sec_bank": dict(mk="Утро во градот", sr="Jutro u gradu", sq="Mëngjes në qytet"),
      "sec_education": dict(mk="Прв ден", sr="Prvi dan", sq="Dita e parë")}
SETS = {"insurance": ["quick2", "quick_b", "quick_c"], "bank": ["quick_c", "smokva_c", "dyness_b"], "residential": ["smokva2", "sector_real_estate", "timelapse_developer"],
        "wine": ["sector_wine", "clonakilty", "clonakilty_c"], "auto": ["quick2", "quick_c", "sector_automotive"], "fmcg": ["sector_food", "sector_product_launch", "onedrop"],
        "solar": ["dyness2", "dyness_c", "timelapse_solar"], "pharma": ["sector_pharma", "sector_recruitment", "sector_product_launch"],
        "resort": ["smokva2", "smokva_b", "smokva_c"], "yacht": ["riviera", "riviera_b", "riviera_c"], "whisky": ["clonakilty", "clonakilty_b", "clonakilty_c"],
        "perfume": ["swissarabian", "swissarabian_b", "swissarabian_c"], "ev": ["eldrive", "eldrive_b", "eldrive_c"], "battery": ["dyness2", "dyness_b", "dyness_c"],
        "led": ["flexled_d", "flexled_e", "led_showreel"], "coastal": ["smokva2", "smokva_b", "sector_real_estate"],
        "cosmetics": ["sec_cosmetics", "swissarabian", "sector_product_launch"], "furniture": ["sec_furniture", "sector_real_estate", "sector_product_launch"],
        "water": ["sec_water", "sector_food", "onedrop"], "spa": ["sec_spa", "smokva_b", "smokva_c"], "clinic": ["sec_clinic", "sec_spa", "sector_pharma"],
        "heatpump": ["sec_heatpump", "timelapse_solar", "dyness_b"], "education": ["sec_education", "sector_recruitment", "sector_product_launch"]}
SETS["bank"] = ["sec_bank", "quick_c", "sector_recruitment"]   # wave 3: the bank set gets its own film (wave-1 pages are already built)
SW = {  # sector words for the email sentence, per email language (every set in every language: no English word in a local email)
 "en": dict(insurance="insurance", bank="banking", residential="real estate", coastal="coastal real estate", wine="wine", auto="automotive",
            fmcg="food and consumer goods", solar="solar energy", pharma="pharma", resort="hotels and resorts", yacht="yachts", whisky="spirits",
            perfume="fragrance", ev="EV charging", battery="home energy storage", led="creative LED"),
 "mk": dict(insurance="осигурувањето", bank="банкарството", residential="недвижностите", coastal="недвижностите на море", wine="винарството",
            auto="автомобилската индустрија", fmcg="прехранбената индустрија", solar="соларната енергија", pharma="фармацијата",
            resort="хотелите и одморалиштата", yacht="јахтите", whisky="жестоките пијалаци", perfume="парфемите", ev="полнењето електрични возила",
            battery="енергијата и складирањето енергија", led="креативните LED екрани"),
 "sr": dict(insurance="osiguranja", bank="bankarstva", residential="nekretnina", coastal="nekretnina na moru", wine="vina", auto="automobilske industrije",
            fmcg="hrane i robe široke potrošnje", solar="solarne energije", pharma="farmacije", resort="hotela i rizorta", yacht="jahti",
            whisky="žestokih pića", perfume="parfema", ev="punjenja električnih vozila", battery="skladištenja energije", led="kreativnih LED ekrana"),
 "hr": dict(insurance="osiguranja", bank="bankarstva", residential="nekretnina", coastal="nekretnina na moru", wine="vina", auto="automobilske industrije",
            fmcg="robe široke potrošnje", solar="solarne energije", pharma="farmacije", resort="hotela i resorta", yacht="jahti",
            whisky="žestokih pića", perfume="parfema", ev="punjenja električnih vozila", battery="pohrane energije", led="kreativnih LED ekrana"),
 "sl": dict(insurance="zavarovalništva", bank="bančništva", residential="nepremičnin", coastal="nepremičnin ob morju", wine="vina", auto="avtomobilske industrije",
            fmcg="živil in izdelkov široke porabe", solar="sončne energije", pharma="farmacije", resort="hotelov in letovišč", yacht="jaht",
            whisky="žganih pijač", perfume="parfumov", ev="polnjenja električnih vozil", battery="hranjenja energije", led="kreativnih LED zaslonov"),
 "sq": dict(insurance="e sigurimeve", bank="bankar", residential="e pasurive të paluajtshme", coastal="e pasurive të paluajtshme bregdetare", wine="e verës",
            auto="e automjeteve", fmcg="e ushqimit dhe mallrave të konsumit", solar="e energjisë diellore", pharma="farmaceutik", resort="e hoteleve dhe resorteve",
            yacht="e jahteve", whisky="e pijeve alkoolike", perfume="e parfumeve", ev="e karikimit të automjeteve elektrike", battery="e ruajtjes së energjisë",
            led="e ekraneve kreative LED")}

for _l, _d in {'en': {'cosmetics': 'cosmetics and skincare', 'furniture': 'furniture and interiors', 'water': 'bottled water and drinks', 'spa': 'spa and wellness', 'clinic': 'private clinics', 'heatpump': 'heating and heat pumps', 'education': 'education'}, 'mk': {'cosmetics': 'козметиката', 'furniture': 'мебелот и ентериерите', 'water': 'водата и пијалаците', 'spa': 'спа и велнес туризмот', 'clinic': 'приватните клиники', 'heatpump': 'греењето и топлинските пумпи', 'education': 'образованието'}, 'sr': {'cosmetics': 'kozmetike', 'furniture': 'nameštaja i enterijera', 'water': 'vode i pića', 'spa': 'spa i velnes turizma', 'clinic': 'privatnih klinika', 'heatpump': 'grejanja i toplotnih pumpi', 'education': 'obrazovanja'}, 'hr': {'cosmetics': 'kozmetike', 'furniture': 'namještaja i interijera', 'water': 'vode i pića', 'spa': 'spa i wellness turizma', 'clinic': 'privatnih klinika', 'heatpump': 'grijanja i dizalica topline', 'education': 'obrazovanja'}, 'sl': {'cosmetics': 'kozmetike', 'furniture': 'pohištva in notranje opreme', 'water': 'vode in pijač', 'spa': 'spa in wellness turizma', 'clinic': 'zasebnih klinik', 'heatpump': 'ogrevanja in toplotnih črpalk', 'education': 'izobraževanja'}, 'sq': {'cosmetics': 'e kozmetikës', 'furniture': 'e mobilieve dhe interierit', 'water': 'e ujit dhe pijeve', 'spa': 'e spa dhe mirëqenies', 'clinic': 'e klinikave private', 'heatpump': 'e ngrohjes dhe pompave të nxehtësisë', 'education': 'e arsimit'}}.items(): SW[_l].update(_d)
E = {
 "en": dict(greeting="Hello,", cta="Watch the films", role="Founder and creative director", closing="Best regards,", sec="s", voice="AI film", vw="video",
   p1="{hook} We put together a private page for {n} with three short AI films from our work in {s}, made without a shoot.",
   p2="From your own photos, renders and products we make new films like these in days. Every film we make for you comes in both 16:9 for screens and vertical 9:16 for mobile, and every bundle is flexible: you can swap any item for another of the same value.",
   p3="Nothing here is published, and nothing will be without your written approval. If one of the films fits, we would be glad to show you in 15 minutes what it looks like with your own material. A pilot film starts from {pr}.",
   subj="{n}: three short AI films for your sector", note="A private page only for {n}: the films, our offer and a PDF to download.",
   opt="This message was sent only to {n}. If you do not want more messages from us, reply with “no, thank you” and we will not write again.",
   pre="Three short AI films from your sector, made without a shoot. A private page for {n}, 2 minutes."),
 "mk": dict(greeting="Почитувани,", cta="Погледнете ги филмовите", role="Основач и креативен директор", closing="Со почит,", sec="сек.", voice="AI филм", vw="видео",
   p1="{hook} За {n} подготвивме приватна страница со три кратки AI филмови од нашата работа во {s}, без снимање.",
   p2="Од вашите фотографии, рендери и производи правиме нови вакви филмови за неколку дена. Секој филм што го правиме за вас доаѓа и во 16:9 за екрани и во вертикален 9:16 за мобилен, а секој пакет е флексибилен: која било ставка може да се замени со друга од иста вредност.",
   p3="Ништо од ова не е објавено и нема да биде без ваша писмена согласност. Ако некој од филмовите ви одговара, со задоволство за 15 минути ќе ви покажеме како изгледа со ваш материјал. Пилот филм чини од {pr}.",
   subj="{n}: три кратки AI филмови за вашиот сектор", note="Приватна страница само за {n}: филмовите, понудата и PDF за преземање.",
   opt="Оваа порака е испратена само до {n}. Ако не сакате повеќе пораки од нас, одговорете со „не, благодарам“ и нема повторно да пишуваме.",
   pre="Три кратки AI филмови од вашиот сектор, без снимање. Приватна страница за {n}, 2 минути."),
 "sr": dict(greeting="Poštovani,", cta="Pogledajte filmove", role="Osnivač i kreativni direktor", closing="Srdačan pozdrav,", sec="sek.", voice="AI film", vw="video",
   p1="{hook} Pripremili smo za vas privatnu stranicu sa tri kratka AI filma iz našeg rada u sektoru {s}, bez snimanja.",
   p2="Od vaših fotografija, rendera i proizvoda pravimo nove ovakve filmove za nekoliko dana. Svaki film koji napravimo za vas dobijate i u formatu 16:9 za ekrane i u vertikalnom 9:16 za mobilni, a svaki paket je fleksibilan: bilo koju stavku možete zameniti drugom iste vrednosti.",
   p3="Ništa od ovoga nije objavljeno i neće biti bez vaše pisane saglasnosti. Ako vam neki od filmova odgovara, rado ćemo vam za 15 minuta pokazati kako izgleda s vašim materijalom. Pilot film košta od {pr}.",
   subj="{n}: tri kratka AI filma za vaš sektor", note="Privatna stranica samo za vas: filmovi, ponuda i PDF za preuzimanje.",
   opt="Ova poruka je poslata samo vama. Ako ne želite više poruka od nas, odgovorite sa „ne, hvala“ i nećemo vam više pisati.",
   pre="Tri kratka AI filma iz vašeg sektora, bez snimanja. Privatna stranica samo za vas, 2 minuta."),
 "hr": dict(greeting="Poštovani,", cta="Pogledajte filmove", role="Osnivač i kreativni direktor", closing="Srdačan pozdrav,", sec="s", voice="AI film", vw="video",
   p1="{hook} Pripremili smo za vas privatnu stranicu s tri kratka AI filma iz našeg rada u sektoru {s}, bez snimanja. Stranica je na engleskom.",
   p2="Od vaših fotografija, rendera i proizvoda radimo nove ovakve filmove za nekoliko dana. Svaki film koji napravimo za vas dobivate i u formatu 16:9 za ekrane i u okomitom 9:16 za mobitel, a svaki je paket fleksibilan: bilo koju stavku možete zamijeniti drugom iste vrijednosti.",
   p3="Ništa od ovoga nije objavljeno i neće biti bez vaše pisane suglasnosti. Ako vam neki od filmova odgovara, rado ćemo vam u 15 minuta pokazati kako izgleda s vašim materijalom. Pilot film stoji od {pr}.",
   subj="{n}: tri kratka AI filma za vaš sektor", note="Privatna stranica samo za vas: filmovi, ponuda i PDF za preuzimanje.",
   opt="Ova poruka poslana je samo vama. Ako ne želite više poruka od nas, odgovorite s „ne, hvala“ i nećemo vam više pisati.",
   pre="Tri kratka AI filma iz vašeg sektora, bez snimanja. Privatna stranica samo za vas, 2 minute."),
 "sl": dict(greeting="Spoštovani,", cta="Oglejte si filme", role="Ustanovitelj in kreativni direktor", closing="Lep pozdrav,", sec="s", voice="AI film", vw="video",
   p1="{hook} Za {n} smo pripravili zasebno stran s tremi kratkimi AI filmi iz našega dela na področju {s}, brez snemanja. Stran je v angleščini.",
   p2="Iz vaših fotografij, upodobitev in izdelkov v nekaj dneh naredimo nove takšne filme. Vsak film, ki ga naredimo za vas, dobite v formatu 16:9 za zaslone in v pokončnem 9:16 za mobilne telefone, vsak paket pa je prilagodljiv: katerokoli postavko lahko zamenjate z drugo enake vrednosti.",
   p3="Nič od tega ni objavljeno in ne bo brez vašega pisnega soglasja. Če vam kateri od filmov ustreza, vam bomo v 15 minutah z veseljem pokazali, kako bi bil videti z vašim gradivom. Pilotni film stane od {pr}.",
   subj="{n}: trije kratki AI filmi za vašo panogo", note="Zasebna stran samo za {n}: filmi, ponudba in PDF za prenos.",
   opt="To sporočilo je bilo poslano samo podjetju {n}. Če ne želite več sporočil od nas, odgovorite z »ne, hvala« in vam ne bomo več pisali.",
   pre="Trije kratki AI filmi iz vaše panoge, brez snemanja. Zasebna stran za {n}, 2 minuti."),
 "sq": dict(greeting="Të nderuar,", cta="Shikoni filmat", role="Themelues dhe drejtor kreativ", closing="Me respekt,", sec="sek.", voice="film AI", vw="video",
   p1="{hook} Për {n} përgatitëm një faqe private me tre filma të shkurtër AI nga puna jonë në sektorin {s}, pa xhirime.",
   p2="Nga fotot, renderat dhe produktet tuaja bëjmë filma të rinj si këta brenda pak ditësh. Çdo film që bëjmë për ju vjen si në 16:9 për ekrane, ashtu edhe në 9:16 vertikal për celular, dhe çdo paketë është fleksibël: çdo zë mund të zëvendësohet me një tjetër me të njëjtën vlerë.",
   p3="Asgjë këtu nuk është publikuar dhe nuk do të publikohet pa miratimin tuaj me shkrim. Nëse ndonjë film ju përshtatet, me kënaqësi do t'ju tregojmë në 15 minuta si duket me materialin tuaj. Një film pilot fillon nga {pr}.",
   subj="{n}: tre filma të shkurtër AI për sektorin tuaj", note="Faqe private vetëm për {n}: filmat, oferta dhe një PDF për shkarkim.",
   opt="Ky mesazh iu dërgua vetëm {n}. Nëse nuk dëshironi më mesazhe nga ne, përgjigjuni me „jo, faleminderit“ dhe nuk do t'ju shkruajmë më.",
   pre="Tre filma të shkurtër AI nga sektori juaj, pa xhirime. Faqe private për {n}, 2 minuta.")}
UI = {
 "en": dict(lead="BIG DOGMA · AI STUDIO | MK. Examples of our AI work for your sector, made without a shoot.",
            pts=["{n} AI films from your sector", "16:9 for screens and the web, 9:16 for social", "The offer as a PDF"],
            nav=[["films", "Films"], ["offer", "Offer"], ["dl", "Download"], ["bd", "BD gallery"]], c_e="Offer", h1="AI films for <em>{c}</em>",
            sub="Examples of our work in your sector. We make the same with your own products and places, every film in 16:9 and vertical 9:16. Bundles are flexible: swap any item for another of the same value.", f_h="{n} films from your sector",
            f_p="The films in 16:9 for screens, trade fairs and the web, and where available in 9:16 for Reels, TikTok and Stories.",
            end_p="Online. Tell us which film you like and we will make it with your own material."),
 "mk": dict(lead="BIG DOGMA · AI STUDIO | MK. Примери од нашата AI работа за вашиот сектор, без снимање.",
            pts=["{n} AI филмови од вашиот сектор", "16:9 за екрани и веб, 9:16 за социјални мрежи", "Понудата како PDF"],
            nav=[["films", "Филмови"], ["offer", "Понуда"], ["dl", "Преземи"], ["bd", "BD галерија"]], c_e="Понуда", h1="AI филмови за <em>{c}</em>",
            sub="Примери од нашата работа во вашиот сектор. Истото го правиме со вашите производи и простори, секој филм во 16:9 и вертикален 9:16. Пакетите се флексибилни: заменете која било ставка со друга од иста вредност.", f_h="{n} филмови од вашиот сектор",
            f_p="Филмовите во 16:9 за екрани, саеми и веб, а каде што е достапно и во 9:16 за Reels, TikTok и Stories.",
            end_p="Онлајн. Кажете ни кој филм ви се допаѓа и ќе го направиме со вашиот материјал."),
 "sr": dict(lead="BIG DOGMA · AI STUDIO | MK. Primeri našeg AI rada za vaš sektor, bez snimanja.",
            pts=["{n} AI filma iz vašeg sektora", "16:9 za ekrane i web, 9:16 za društvene mreže", "Ponuda kao PDF"],
            nav=[["films", "Filmovi"], ["offer", "Ponuda"], ["dl", "Preuzimanje"], ["bd", "BD galerija"]], c_e="Ponuda", h1="AI filmovi za <em>{c}</em>",
            sub="Primeri našeg rada u vašem sektoru. Isto radimo s vašim proizvodima i prostorima, svaki film u formatu 16:9 i vertikalnom 9:16. Paketi su fleksibilni: zamenite bilo koju stavku drugom iste vrednosti.", f_h="{n} filma iz vašeg sektora",
            f_p="Filmovi u formatu 16:9 za ekrane, sajmove i web, a gde je dostupno i 9:16 za Reels, TikTok i Stories.",
            end_p="Onlajn. Recite nam koji vam se film dopada i napravićemo ga s vašim materijalom."),
 "sq": dict(lead="BIG DOGMA · AI STUDIO | MK. Shembuj të punës sonë me AI për sektorin tuaj, pa xhirime.",
            pts=["{n} filma AI nga sektori juaj", "16:9 për ekrane dhe web, 9:16 për rrjetet sociale", "Oferta si PDF"],
            nav=[["films", "Filma"], ["offer", "Oferta"], ["dl", "Shkarko"], ["bd", "Galeria BD"]], c_e="Oferta", h1="Filma AI për <em>{c}</em>",
            sub="Shembuj të punës sonë në sektorin tuaj. E njëjta gjë me produktet dhe hapësirat tuaja, çdo film në 16:9 dhe 9:16 vertikal. Paketat janë fleksibël: zëvendësoni çdo zë me një tjetër me të njëjtën vlerë.", f_h="{n} filma nga sektori juaj",
            f_p="Filmat në 16:9 për ekrane, panaire dhe web, dhe ku është e mundur edhe 9:16 për Reels, TikTok dhe Stories.",
            end_p="Online. Na tregoni cili film ju pëlqen dhe do ta bëjmë me materialin tuaj.")}
for u in UI.values(): u.update(sub_ns=u["sub"], f_p_nv=u["f_p"])
# offer section text for Serbian and Albanian pages (new_pitches has mk / sl / en)
N.OFFER_TXT["sr"] = dict(N.OFFER_TXT["en"], eb="Ponuda", pil="Pilot", pild="1 film 20–30 s, 16:9 + 9:16, muzika, logo, poziv na akciju", hot="Najčešći izbor", lan="Lansiranje",
    land="Glavni film 45–60 s + 3 spota + 10 kratkih klipova za mreže", mon="Mesečni sadržaj", mond="6–8 novih klipova mesečno, najmanje 3 meseca", mo="mesec",
    head="Paketi za vaš sektor", terms="Rok: 7–10 dana od odobrenja ključnih kadrova · 2 runde izmena · prava: web, društvene mreže, ekrani (TV i plaćene kampanje po dogovoru) · svaki video je označen kao napravljen pomoću AI. Cene u evrima bez PDV-a.",
    pk=dict(b5=("Sezonska kampanja", "po kampanji", "Reklamni film brenda, film o proizvodu ili objektu i kratki spotovi za sajmove i lansiranja.")))
N.OFFER_TXT["sq"] = dict(N.OFFER_TXT["en"], eb="Oferta", pil="Pilot", pild="1 film 20–30 s, 16:9 + 9:16, muzikë, logo, thirrje për veprim", hot="Zgjedhja më e shpeshtë", lan="Lansim",
    land="Film kryesor 45–60 s + 3 spote + 10 klipe të shkurtra për rrjetet", mon="Përmbajtje mujore", mond="6–8 klipe të reja në muaj, minimumi 3 muaj", mo="muaj",
    head="Paketa për sektorin tuaj", terms="Afati: 7–10 ditë pas miratimit të kuadrove kryesore · 2 raunde korrigjimesh · të drejtat: web, rrjete sociale, ekrane (TV dhe fushata me pagesë sipas marrëveshjes) · çdo video shënohet si e bërë me AI. Çmimet në euro pa TVSH.",
    pk=dict(b5=("Fushatë sezonale", "për fushatë", "Film reklamues i markës, film për produktin ose objektin dhe spote të shkurtra për panaire dhe lansime.")))
# Montenegro and Bosnia: the Serbian texts in ijekavian (the hooks are already written that way)
IJ = [("Mesečni", "Mjesečni"), ("mesečno", "mjesečno"), ("meseca", "mjeseca"), ("mesec", "mjesec"), ("izmena", "izmjena"), ("Cene", "Cijene"),
      ("vrednosti", "vrijednosti"), ("zameniti", "zamijeniti"), ("zamenite", "zamijenite"), ("Primeri", "Primjeri"), ("nameštaja", "namještaja"),
      ("grejanja", "grijanja"), ("spa i velnes turizma", "spa i velnes turizma")]
def ijek(t):
    for a, b in IJ: t = t.replace(a, b)
    return t
# Wave 4, held companies (owner 4 Dec): 18 companies were held because no film fitted their sector. The 17 studio sector films
# rendered 4 Dec (showcase/make_showcase.py ORDER7/ORDER8, final cuts with music in <scratchpad>/showcase_cut) give them sets.
# Only studio sector films are used as companions (no concept films for brands that have not been pitched yet). English only:
# all 18 leads are English pages and emails.
# film title + the sector words in each page language (en, mk, sr, sq); the grammatical case follows each _m template
F.update({
 "sec_jewellery": ("Fine Light", _m("fine jewellery", "накит", "nakita", "bizhuterisë")),
 "sec_industrial": ("Made Here", _m("industry and manufacturing", "индустрија и производство", "industrije i proizvodnje", "industrisë dhe prodhimit")),
 "sec_tech": ("Small Wonders", _m("consumer technology", "потрошувачка технологија", "potrošačke tehnologije", "teknologjisë së konsumit")),
 "sec_ebike": ("City in Motion", _m("e-bikes and urban mobility", "електрични велосипеди", "električnih bicikala", "biçikletave elektrike")),
 "sec_it": ("Signal", _m("IT and telecoms", "IT и телекомуникации", "IT-a i telekomunikacija", "IT-së dhe telekomunikacionit")),
 "sec_logistics": ("On Time", _m("logistics", "логистика", "logistike", "logjistikës")),
 "sec_fashion": ("Thread", _m("fashion", "мода", "mode", "modës")),
 "sec_tiles": ("Stone, Water, Light", _m("tiles and building materials", "плочки и камен", "pločica i kamena", "pllakave dhe gurit")),
 "sec_outdoor": ("The Outdoor Room", _m("outdoor living", "надворешен простор", "spoljnog prostora", "hapësirave të jashtme")),
 "sec_gear": ("Into the Wild", _m("outdoor gear", "опрема за природа", "opreme za prirodu", "pajisjeve për natyrë")),
 "sec_packaging": ("Made to Hold", _m("packaging", "пакување", "ambalaže", "paketimit")),
 "sec_origin": ("Origin", _m("origin products", "производи со потекло", "proizvoda sa poreklom", "produkteve me origjinë")),
 "sec_agri": ("The Season", _m("agriculture", "земјоделство", "poljoprivrede", "bujqësisë")),
})
SETS.update(jewellery=["sec_jewellery", "sec_fashion", "swissarabian"], ebike=["sec_ebike", "sec_outdoor", "sec_gear"],
            tech=["sec_tech", "sec_it", "sector_product_launch"], fashion=["sec_fashion", "sec_jewellery", "sec_cosmetics"],
            industrial=["sec_industrial", "sec_tiles", "sec_packaging"], packaging=["sec_packaging", "sec_industrial", "sector_product_launch"],
            it=["sec_it", "sec_tech", "sec_logistics"])
# 5 Dec 2026 (owner: "proceed" with the analysis of the live pages). The sets above reused concept films made for named brands
# (Smokva Bay, Clonakilty, Riviera, Eldrive, Swiss Arabian, Dyness, Quick Sigorta). Their line "Concept film for <brand>" was printed
# on the pages of OTHER companies, i.e. a rival saw another client's concept film. Those brand films are removed from every
# sector set; each set now uses only generic studio films (no brand name). Sets still have three films (the page copy says three).
# The brand films remain in the studio's own gallery only where they are the brand's own pitch (Riviera/Eldrive/... pages).
SETS.update(
    resort=["sec_spa", "sec_water", "sec_outdoor"], coastal=["sec_outdoor", "sec_water", "sector_real_estate"],
    residential=["sector_real_estate", "timelapse_developer", "sec_furniture"], spa=["sec_spa", "sec_water", "sec_outdoor"],
    whisky=["sec_origin", "sec_water", "sec_packaging"], wine=["sector_wine", "sec_origin", "sec_agri"],
    yacht=["sec_water", "sec_outdoor", "sector_product_launch"], ev=["sector_automotive", "timelapse_solar", "sec_ebike"],
    cosmetics=["sec_cosmetics", "sector_product_launch", "sec_fashion"], perfume=["sec_cosmetics", "sec_origin", "sector_product_launch"],
    battery=["sec_tech", "sec_industrial", "timelapse_solar"], solar=["timelapse_solar", "sec_industrial", "sec_outdoor"],
    heatpump=["sec_heatpump", "timelapse_solar", "sec_industrial"], insurance=["sec_bank", "sector_recruitment", "sec_clinic"],
    auto=["sector_automotive", "sec_ebike", "sec_industrial"], bank=["sec_bank", "sector_recruitment", "sec_it"],
    jewellery=["sec_jewellery", "sec_cosmetics", "sec_fashion"], ebike=["sec_ebike", "sec_industrial", "sec_tech"],
    it=["sec_it", "sec_tech", "sec_industrial"], packaging=["sec_packaging", "sec_industrial", "sec_tiles"])
SW["en"].update(jewellery="fine jewellery", ebike="e-bikes and urban mobility", tech="consumer technology", fashion="fashion",
                industrial="industry and building materials", packaging="packaging and materials", it="telecoms and IT")
# French sector-page localization (9 Dec 2026). Generic studio films get local titles and descriptions;
# court ranks and the names of concept films remain unchanged.
F["onedrop"][1]["fr"] = "Film conceptuel de studio : une goutte, un produit, sans tournage."
F["flexled_d"][1]["fr"] = "Film conceptuel pour LED flexible : bandeau, mur incurvé, colonne, vitrine, scène."
F["flexled_e"][1]["fr"] = "Film conceptuel pour LED flexible : panneau ondulé, sphère, plafond, escalier, affichage 3D."
F["led_showreel"][1]["fr"] = "Façade, vitrine, colonne, mur incurvé et angle 3D : des boucles originales pour chaque forme."
FR_FILMS = {
 "sector_wine": ("Vignobles", "Film de studio consacré au vin, avec une musique originale."),
 "sector_food": ("Industrie agroalimentaire", "Film de studio consacré à l’industrie agroalimentaire, avec une musique originale."),
 "sector_pharma": ("Pharmacie", "Film de studio consacré à l’industrie pharmaceutique, avec une musique originale."),
 "sector_automotive": ("Automobile", "Film de studio consacré à l’automobile, avec une musique originale."),
 "sector_real_estate": ("Immobilier", "Film de studio consacré à l’immobilier, avec une musique originale."),
 "sector_product_launch": ("Lancement de produit", "Film de studio consacré au lancement de produits, avec une musique originale."),
 "sector_recruitment": ("Recrutement", "Film de studio consacré à la marque employeur, avec une musique originale."),
 "timelapse_solar": ("Accéléré solaire", "Film de studio consacré à l’énergie solaire, avec une musique originale."),
 "timelapse_developer": ("Pour les promoteurs", "Film de studio consacré à la promotion immobilière, avec une musique originale."),
 "sec_cosmetics": ("Première lumière", "Film de studio consacré à la cosmétique, avec une musique originale."),
 "sec_furniture": ("La cuisine à sept heures", "Film de studio consacré au mobilier et à l’aménagement intérieur, avec une musique originale."),
 "sec_water": ("Source", "Film de studio consacré à l’eau embouteillée et aux boissons, avec une musique originale."),
 "sec_spa": ("Vapeur", "Film de studio consacré au spa et au bien-être, avec une musique originale."),
 "sec_clinic": ("La clinique", "Film de studio consacré aux cliniques privées, avec une musique originale."),
 "sec_heatpump": ("Hiver silencieux", "Film de studio consacré au chauffage et aux pompes à chaleur, avec une musique originale."),
 "sec_bank": ("Matin en ville", "Film de studio consacré à la banque, avec une musique originale."),
 "sec_education": ("Premier jour", "Film de studio consacré à l’éducation, avec une musique originale."),
 "sec_jewellery": ("Lumière précieuse", "Film de studio consacré à la haute joaillerie, avec une musique originale."),
 "sec_industrial": ("Fabriqué ici", "Film de studio consacré à l’industrie et à la production, avec une musique originale."),
 "sec_tech": ("Petites merveilles", "Film de studio consacré aux technologies grand public, avec une musique originale."),
 "sec_ebike": ("La ville en mouvement", "Film de studio consacré aux vélos électriques et à la mobilité urbaine, avec une musique originale."),
 "sec_it": ("Signal", "Film de studio consacré à l’informatique et aux télécommunications, avec une musique originale."),
 "sec_logistics": ("À l’heure", "Film de studio consacré à la logistique, avec une musique originale."),
 "sec_fashion": ("Fil", "Film de studio consacré à la mode, avec une musique originale."),
 "sec_tiles": ("Pierre, eau, lumière", "Film de studio consacré au carrelage et aux matériaux de construction, avec une musique originale."),
 "sec_outdoor": ("La pièce extérieure", "Film de studio consacré à l’aménagement extérieur, avec une musique originale."),
 "sec_gear": ("Dans la nature", "Film de studio consacré à l’équipement de plein air, avec une musique originale."),
 "sec_packaging": ("Conçu pour contenir", "Film de studio consacré à l’emballage, avec une musique originale."),
 "sec_origin": ("Origine", "Film de studio consacré aux produits d’origine, avec une musique originale."),
 "sec_agri": ("La saison", "Film de studio consacré à l’agriculture, avec une musique originale.")}
for _fid, (_title, _line) in FR_FILMS.items():
    F[_fid][1]["fr"] = _line
    TT.setdefault(_fid, {})["fr"] = _title
SW["fr"] = dict(insurance="l’assurance", bank="la banque", residential="l’immobilier", coastal="l’immobilier côtier", wine="le vin", auto="l’automobile",
                fmcg="l’agroalimentaire et les biens de consommation", solar="l’énergie solaire", pharma="l’industrie pharmaceutique", resort="l’hôtellerie et les resorts", yacht="le yachting", whisky="les spiritueux",
                perfume="la parfumerie", ev="la recharge de véhicules électriques", battery="le stockage d’énergie à domicile", led="les écrans LED créatifs",
                cosmetics="la cosmétique et les soins", furniture="le mobilier et l’aménagement intérieur", water="l’eau embouteillée et les boissons", spa="le spa et le bien-être", clinic="les cliniques privées", heatpump="le chauffage et les pompes à chaleur", education="l’éducation",
                jewellery="la haute joaillerie", ebike="les vélos électriques et la mobilité urbaine", tech="les technologies grand public", fashion="la mode",
                industrial="l’industrie et les matériaux de construction", packaging="l’emballage et les matériaux", it="les télécommunications et l’informatique")
E["fr"] = dict(greeting="Bonjour,", cta="Voir les films", role="Fondateur et directeur de la création", closing="Bien cordialement,", sec="s", voice="Film IA", vw="vidéo",
   p1="{hook} Nous avons préparé pour {n} une page privée présentant trois courts films IA issus de notre travail pour {s}, réalisés sans tournage.",
   p2="À partir de vos propres photos, rendus et produits, nous créons de nouveaux films de ce type en quelques jours. Chaque film réalisé pour vous est livré en 16:9 pour les écrans et en 9:16 vertical pour le mobile. Chaque pack est flexible : vous pouvez remplacer tout élément par un autre de même valeur.",
   p3="Rien de ce qui figure ici n’est publié, et rien ne le sera sans votre accord écrit. Si l’un de ces films vous intéresse, nous serions heureux de vous montrer en 15 minutes le résultat avec vos propres contenus. Un film pilote est proposé à partir de {pr}.",
   subj="{n} : trois courts films IA pour votre secteur", note="Une page privée réservée à {n} : les films, notre offre et un PDF à télécharger.",
   opt="Ce message a été envoyé uniquement à {n}. Si vous ne souhaitez plus recevoir de messages de notre part, répondez simplement « non, merci » et nous ne vous écrirons plus.",
   pre="Trois courts films IA de votre secteur, réalisés sans tournage. Une page privée pour {n}, 2 minutes.")
UI["fr"] = dict(lead="BIG DOGMA · AI STUDIO | MK. Exemples de nos réalisations IA pour votre secteur, sans tournage.",
            pts=["{n} films IA de votre secteur", "16:9 pour les écrans et le web, 9:16 pour les réseaux sociaux", "L’offre au format PDF"],
            nav=[["films", "Films"], ["offer", "Offre"], ["dl", "Téléchargement"], ["bd", "Galerie BD"]], c_e="Offre", h1="Films IA pour <em>{c}</em>",
            sub="Exemples de notre travail dans votre secteur. Nous réalisons la même chose avec vos propres produits et lieux, chaque film en 16:9 et en 9:16 vertical. Les packs sont flexibles : remplacez tout élément par un autre de même valeur.", f_h="{n} films de votre secteur",
            f_p="Les films en 16:9 pour les écrans, les salons et le web et, lorsqu’ils sont disponibles, en 9:16 pour Reels, TikTok et les Stories.",
            end_p="En ligne. Dites-nous quel film vous plaît et nous le réaliserons avec vos propres contenus.")
UI["fr"].update(sub_ns=UI["fr"]["sub"], f_p_nv=UI["fr"]["f_p"])

def src_file(fid, ar, page_lang):
    if fid.startswith(("sector_", "timelapse_")):   # owner 3 Dec: no speech in any film, music only (scratchpad/secf_music, made by tools/remove_speech.py)
        m = f"{N.S}/secf_music/{fid}.mp4"
        if ar != "16x9": return None
        assert os.path.exists(m), f"music-only copy missing: {m}"
        return m
    if fid == "led_showreel": return f"{SEC}/led_showreel.mp4" if ar == "16x9" else None
    return f"{CUT}/{fid}_{ar}.mp4"
def setup(k, row):
    name, cc, to, srcurl, pl, el, sector, part, hook = row
    films = SETS[sector]
    sys.path.insert(0, f"{N.P}/offer"); import catalog as CAT            # pilot (SQUIRE) price of the client's market, not of the page language
    v = CAT.SQUIRE_V3[CAT.region_of_country(cc)]; pr = CAT.fmt(v, el)
    e = E[el]; s = SW.get(el, {}).get(sector) or SW["en"][sector]
    if el == "sr" and cc in ("ME", "BA"): e = {x: ijek(y) for x, y in e.items()}; s = ijek(s)
    N.CO[k] = dict(key=k, name=name, lang=pl, accent="#f2c14e", cats=["product_launch"], tags="#AIfilm #BIGDOGMA", site=None, pk=["b5"] if pl != "en" else ["b4", "b5"], cc=[],
        dur={f"x_{f}": 0 for f in films}, films=[(f"{f}_film", f"x_{f}", TT.get(f, {}).get(pl) or F[f][0], F[f][1].get(pl) or F[f][1]["en"]) for f in films], to=[to],
        subject=e["subj"].format(n=name), paras=[e["p1"].format(hook=hook, n=name, s=s), e["p2"], e["p3"].format(pr=pr)],
        note=e["note"].format(n=name), optout=e["opt"].format(n=name), pre=e["pre"].format(n=name),
        **{x: e[x] for x in ("greeting", "cta", "role", "closing", "sec", "voice", "vw")})
    if part == 3: special(k, name)
    N.CO[k]["_ui"] = UI[pl]; N.CO[k]["_cc"] = cc; return films, pl
# Lamda Development (The Ellinikon): intl market prices SQUIRE 900 / DUKE 3,750 / BARON 1,100 per month (offer/catalog.py)
SPECIAL = dict(until="31 January 2027", items=[
    ("First film free", "€0", "instead of €900", "One 20–30 s concept film for your next residential release, made from your public renders, delivered within 7 days of your yes. Yours to use on the web and social media, with no obligation."),
    ("Developer bundle", "€2,650", "instead of €3,750", "Six films and an animated logo: a 45 s hero film, five 20–30 s films, six 15 s cut-downs and four short spin-offs. The free film counts as the first of the six."),
    ("Monthly content", "€880 / month", "instead of €1,100, first 3 months", "Two new films and three short clips every month, timed to your release calendar.")])
def special(k, name):
    c = N.CO[k]; c["subject"] = f"{name}: a free AI film for your next Ellinikon release"
    c["pre"] = f"One concept film for your next release, free and with no obligation. A private page for {name}."
    c["paras"] = [f"We read that The Ellinikon has passed 1,000 homes sold and that another 300–350 units are due for release by the end of the year. For {name} we put together a private page with three short AI films from our real-estate work, made without a shoot.",
        f"Our offer to you: we make the first film free. One 20–30 second concept film for your next residential release, built from your public renders and delivered within 7 days of your yes. It comes in 16:9 and vertical 9:16 and is yours to use on the web and social media, with no obligation.",
        f"If you like it, the full developer bundle (six films and an animated logo) is €2,650 instead of €3,750, and monthly content is €880 instead of €1,100 for the first three months. Every film comes in 16:9 and vertical 9:16, and you can swap any item in a bundle for another of the same value. The offer is valid until {SPECIAL['until']}. Nothing is published without your written approval."]
    c["note"] = f"A private page only for {name}: the films, this offer and a PDF to download."; c["_special"] = True
def special_html():
    cards = "".join(f'<div class="card rv"><h3>{t}</h3><div class="amt">{a}</div><span class="u">{u}</span><p>{d}</p></div>' for t, a, u, d in SPECIAL["items"])
    return (f'<section id="special"><div class="wrap"><div class="eyebrow rv">Only for Lamda Development</div><h2 class="sh rv">An opening offer for The Ellinikon</h2>'
            f'<p class="sp rv">Valid until {SPECIAL["until"]}. Every film in 16:9 and vertical 9:16. Any item can be swapped for another of the same value. Prices in euros excluding VAT.</p><div class="price">{cards}</div></div></section>')
_orig = N.PV.build
def _build(key, out):
    c = N.CO.get(key, {})
    if "_ui" in c:
        f = N.PV.COMPANIES[key]; N.PV.COMPANIES[key] = lambda: dict(f(), ui=c["_ui"], country=c["_cc"])   # prices of the company's market
    r = _orig(key, out)
    if "_ui" in c:
        import re
        p = f"{out}/index.html"; h = open(p, encoding="utf-8").read()
        h = re.sub(r'<section id="campaign".*?</section>', "", h, count=1, flags=re.S).replace('href="#campaign"', 'href="#offer"')
        if c.get("_special"): i = h.index('<section id="offer"'); h = h[:i] + special_html() + h[i:]
        if c.get("lang") == "sr" and c.get("_cc") in ("ME", "BA"): h = ijek(h)
        al = "sr_ij" if c.get("lang") == "sr" and c.get("_cc") in ("ME", "BA") else (c.get("lang") if c.get("lang") in AIL.AI else "en")
        j = h.find("<br>©", h.find("<footer>"))
        if j > 0 and AIL.AI[al] not in h: h = h[:j] + " " + AIL.AI[al] + h[j:]   # EU AI Act Art. 50 line (owner 3 Dec)
        open(p, "w", encoding="utf-8").write(h)
    return r
N.PV.build = _build
def page_pdf(pub, name, lang):
    import re
    h = open(f"{pub}/index.html", encoding="utf-8").read(); parts = []
    for sid in ("special", "offer"):
        m = re.search(r'<section id="%s".*?</section>' % sid, h, re.S)
        if m: parts.append(re.sub(r"<(a|button)\b[^>]*>.*?</\1>", "", m.group(0), flags=re.S))
    doc = N.pdf_html(lang, name, "".join(parts))
    f = f"{pub}/offer.html"; open(f, "w", encoding="utf-8").write(doc)
    js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--disable-dev-shm-usage']});const p=await b.newPage();await p.goto('file://'+process.argv[1]);await p.pdf({path:process.argv[1].replace('offer.html','offer.pdf'),format:'A4',printBackground:true});await b.close()})()"
    subprocess.run(["node", "-e", js, f], check=True, env=dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip(), TMPDIR="/dev/shm"))
    os.remove(f)
    if os.path.exists(f"{pub}/classic.html"): os.remove(f"{pub}/classic.html")
if __name__ == "__main__":
    L = runpy.run_path(sys.argv[1])["L"]; keys = sys.argv[2:] or [k for k, r in L.items() if r[7] == 1]
    os.makedirs(STAGE, exist_ok=True); os.environ["PITCH_FIN"] = STAGE
    import offer_pdf
    for k in keys:
        films, pl = setup(k, L[k])
        for f in films:
            for ar in ("16x9", "9x16"):
                s = src_file(f, ar, pl); d = f"{STAGE}/x_{f}_{ar}.mp4"
                if os.path.exists(d): os.remove(d)
                if s and os.path.exists(s): shutil.copy(s, d)
            N.CO[k]["dur"][f"x_{f}"] = round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{STAGE}/x_{f}_16x9.mp4"], capture_output=True, text=True).stdout))
        N.main(k)
        pub = f"/dev/shm/pub/{json.load(open(f'{S}/cut/page_tokens_new.json'))[k]}"; h1 = f"{pub}/{films[0]}_film.mp4"
        page_pdf(pub, L[k][0], pl)
        el = L[k][5]; AIL.patch(f"{S}/email_new", {k: "sr_ij" if el == "sr" and L[k][1] in ("ME", "BA") else el})
        shutil.copy(f"{N.P}/brand/fonts/RussoOne-400.ttf", f"{pub}/russo.ttf")   # heading font (pitch_v3 @font-face url(russo.ttf))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-t", "8", "-i", h1, "-an", "-vf", "scale=1280:-2", "-c:v", "libx264", "-crf", "27", "-preset", "medium", "-movflags", "+faststart", f"{pub}/hero.mp4"], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "4", "-i", h1, "-frames:v", "1", "-vf", "scale=1280:-2", f"{pub}/hero.jpg"], check=True)
