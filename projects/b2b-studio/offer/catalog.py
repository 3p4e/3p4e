# Offer catalogue v2 for the pitch-page configurator and the offer PDF.
#
# Model (see scratchpad OFFER_REVIEW.md for the rationale):
#   * 3 packages:   starter (1 film), campaign (hero film + spots + clips), monthly (6 clips / month, min 3 months)
#   * 1 shared add-on price list (the same deliverable costs the same in every package)
#   * "custom": add-ons only, minimum order = the region's Starter price, or a brief-only quote request
#   * sector bundles (developer, seasonal, employer, LED, ...) are only PRESETS of a package + add-ons:
#     no separate sector price list, their price is always the sum of the same price list
#   * volume discount on production (5 / 10 / 15 %), monthly commitment discount (6 months -10 %, 12 months -15 %)
#   * express (+20 %) and extended rights (+25 %) are both computed on the discounted production subtotal (no compounding)
#   * prices depend on the client's REGION (market), not on the page language. Base prices are the North Macedonia /
#     Albania / Kosovo / Bosnia / Montenegro / Bulgaria level; every other region is a single factor.
#   python3 catalog.py   -> writes catalog.json and prints the per-region price table
import os, re, json, math

HERE = os.path.dirname(os.path.abspath(__file__))
LANGS = ["mk", "sr", "sq", "sl", "en", "zh"]
def L(mk, sr, sq, sl, en, zh): return dict(mk=mk, sr=sr, sq=sq, sl=sl, en=en, zh=zh)

# ------------------------------------------------------------------ regions (market price level)
REGIONS = {
    "base": dict(f=1.00, countries=["MK", "AL", "XK", "BA", "ME", "BG"]),
    "rs":   dict(f=1.15, countries=["RS"]),
    "hr":   dict(f=1.30, countries=["HR"]),
    "si":   dict(f=1.45, countries=["SI"]),
    "em":   dict(f=1.25, countries=["TR", "GE", "AM", "MD", "UA", "AZ"]),
    "intl": dict(f=1.50, countries=["CN", "HK", "TW", "AE", "SA", "IL", "PL", "CZ", "SK", "HU", "RO", "GR", "CY", "PT", "ES", "IT", "EE", "LV", "LT"]),
    "west": dict(f=2.00, countries=["GB", "UK", "CH", "NO", "IS", "DE", "AT", "NL", "BE", "LU", "DK", "SE", "FI", "IE", "FR", "US", "CA", "AU"]),
}
DEFAULT_REGION = "intl"
LANG_REGION = dict(mk="base", sq="base", sr="rs", sl="si", en="intl", zh="intl", fr="west")   # fallback when a page carries no region
def region_of_country(cc):
    cc = (cc or "").upper()
    return next((r for r, v in REGIONS.items() if cc in v["countries"]), DEFAULT_REGION)

def r10(x): return int(round(x / 10.0)) * 10
def rh10(x): return int(math.floor(x / 10.0 + 0.5)) * 10      # half up, same as the browser (Math.round): used for discounts and surcharges in price()
def r50(x): return int(round(x / 50.0)) * 50

# ------------------------------------------------------------------ what every film includes
SEC = L("сек.", "sek.", "sek.", "s", "s", "秒")
STD = L("секој филм во 16:9 и вертикален 9:16 · глас на 1 јазик · лиценцирана музика · лого · постер и GIF тизер · 2 рунди корекции · права: веб, мрежи, ваши екрани, салони и саеми · испорака 7–10 работни дена по одобрување на клучните кадри",
        "svaki film u 16:9 i vertikalnom 9:16 · glas na 1 jeziku · licencirana muzika · logo · poster i GIF tizer · 2 runde izmena · prava: web, mreže, vaši ekrani, saloni i sajmovi · isporuka 7–10 radnih dana od odobrenja ključnih kadrova",
        "çdo film në 16:9 dhe vertikal 9:16 · zë në 1 gjuhë · muzikë e licencuar · logo · poster dhe GIF teaser · 2 raunde korrigjimesh · të drejta: web, rrjete, ekranet tuaja, sallone dhe panaire · dorëzim 7–10 ditë pune pas miratimit të kuadrove kryesore",
        "vsak film v 16:9 in navpičnem 9:16 · glas v 1 jeziku · licencirana glasba · logotip · plakat in GIF napovednik · 2 kroga popravkov · pravice: splet, omrežja, vaši zasloni, saloni in sejmi · dostava 7–10 delovnih dni po potrditvi ključnih kadrov",
        "every film in 16:9 and vertical 9:16 · voice-over in 1 language · licensed music · logo · poster and GIF teaser · 2 revision rounds · rights: web, social, your own screens, showrooms and trade fairs · delivery 7–10 working days after key-frame approval",
        "每部影片 16:9 及竖屏 9:16 · 1种语言配音 · 正版授权音乐 · 品牌标志 · 海报及GIF预告 · 2轮修改 · 使用权：网站、社交媒体、自有屏幕、展厅及展会 · 关键画面确认后7–10个工作日交付")
UNIT = dict(month=dict(label=L("Број на месеци", "Broj meseci", "Numri i muajve", "Število mesecev", "Number of months", "月数"), unit=L("месец", "mesec", "muaj", "mesec", "month", "月")))

# ------------------------------------------------------------------ shared add-on / component price list (id, base EUR, max, group, label)
# Every rank package is built from these items; the same item costs the same everywhere (à la carte = EMPEROR).
ADDONS = [
 ("film30", 570, 30, "film", L("Филм 20–30 сек. (16:9 + вертикален 9:16)", "Film 20–30 sek. (16:9 + vertikalni 9:16)", "Film 20–30 sek. (16:9 + vertikal 9:16)", "Film 20–30 s (16:9 + navpični 9:16)", "Film 20–30 s (16:9 + vertical 9:16)", "20–30秒影片（16:9 + 竖屏9:16）")),
 ("hero45", 1070, 5, "film", L("Главен / продажен филм 45 сек. (16:9 + вертикален 9:16)", "Glavni / prodajni film 45 sek. (16:9 + vertikalni 9:16)", "Film kryesor / shitjeje 45 sek. (16:9 + vertikal 9:16)", "Glavni / prodajni film 45 s (16:9 + navpični 9:16)", "Hero / sales film 45 s (16:9 + vertical 9:16)", "45秒主片 / 销售影片（16:9 + 竖屏9:16）")),
 ("hero60", 200, 5, "film", L("Главен филм 60 наместо 45 сек.", "Glavni film 60 umesto 45 sek.", "Film kryesor 60 në vend të 45 sek.", "Glavni film 60 namesto 45 s", "Hero film 60 s instead of 45 s", "主片延长至60秒")),
 ("spot15", 350, 20, "film", L("Нов спот 15 сек.", "Novi spot 15 sek.", "Spot i ri 15 sek.", "Nov spot 15 s", "New 15 s spot", "新15秒短片")),
 ("cut15", 90, 20, "film", L("Скратена верзија 15 сек. од истиот филм", "Skraćena verzija 15 sek. istog filma", "Version i shkurtuar 15 sek. i të njëjtit film", "Skrajšana različica 15 s istega filma", "15 s cut-down of the same film", "同片15秒精简版")),
 ("spin", 90, 30, "film", L("Кратка изведба 6–10 сек. (нов агол или варијанта)", "Kratka izvedba 6–10 sek. (novi ugao ili varijanta)", "Klip i shkurtër 6–10 sek. (kënd i ri ose variant)", "Kratek posnetek 6–10 s (nov kot ali različica)", "Spin-off clip 6–10 s (new angle or variant)", "6–10秒衍生短片（新角度或变体）")),
 ("kv", 30, 20, "ver", L("6 дополнителни слики (полна резолуција)", "6 dodatnih slika (puna rezolucija)", "6 imazhe shtesë (rezolucion i plotë)", "6 dodatnih slik (polna ločljivost)", "6 extra stills (full resolution)", "额外6张静帧（原始分辨率）")),
 ("kfx", 40, 20, "ver", L("3 дополнителни клучни кадри за избор (по филм)", "3 dodatna ključna kadra za izbor (po filmu)", "3 kuadro kryesore shtesë për zgjedhje (për film)", "3 dodatni ključni kadri za izbor (na film)", "3 more key frames to choose from (per film)", "额外3个关键画面供选择（每部影片）")),
 ("clips5", 300, 10, "film", L("5 кратки клипови за мрежи (9:16)", "5 kratkih klipova za mreže (9:16)", "5 klipe të shkurtra për rrjete (9:16)", "5 kratkih posnetkov za omrežja (9:16)", "5 short social clips (9:16)", "5条社交短视频（9:16）")),
 ("factory", 700, 5, "sector", L("Филм од производството / приказна за брендот 45 сек.", "Film iz proizvodnje / priča o brendu 45 sek.", "Film nga prodhimi / historia e markës 45 sek.", "Film iz proizvodnje / zgodba blagovne znamke 45 s", "Production / brand-story film 45 s", "45秒生产 / 品牌故事影片")),
 ("store", 500, 5, "sector", L("Филм од продавница / салон / објект 30 сек.", "Film iz prodavnice / salona / objekta 30 sek.", "Film nga dyqani / salloni / objekti 30 sek.", "Film iz trgovine / salona / objekta 30 s", "Store / showroom / venue film 30 s", "30秒门店 / 展厅 / 场所影片")),
 ("timelapse", 450, 5, "sector", L("Тајмлапс на градба / проект 30 сек.", "Tajmlaps izgradnje / projekta 30 sek.", "Timelapse ndërtimi / projekti 30 sek.", "Časovni zamik gradnje / projekta 30 s", "Construction / project timelapse 30 s", "30秒施工 / 项目延时影片")),
 ("tlupdate", 150, 8, "sector", L("Ажурирање на тајмлапс по фаза", "Ažuriranje tajmlapsa po fazi", "Përditësim timelapse për fazë", "Posodobitev časovnega zamika po fazi", "Timelapse update per phase", "延时影片阶段更新")),
 ("walk", 200, 8, "sector", L("Прошетка низ стан / простор 20 сек. (по тип)", "Šetnja kroz stan / prostor 20 sek. (po tipu)", "Shëtitje në apartament / hapësirë 20 sek. (për tip)", "Sprehod po stanovanju / prostoru 20 s (na tip)", "Interior walk-through 20 s (per apartment type)", "20秒户型漫游（每种）")),
 ("staging", 200, 30, "sector", L("Опремување стан: празен → опремен (по стан)", "Opremanje stana: prazan → opremljen (po stanu)", "Mobilim apartamenti: bosh → i mobiluar (për apartament)", "Opremljanje stanovanja: prazno → opremljeno (na stanovanje)", "Apartment staging: empty → furnished (per apartment)", "公寓软装：空房 → 精装（每套）")),
 ("interior", 340, 10, "sector", L("Ентериер пред / потоа 20–30 сек. (по простор)", "Enterijer pre / posle 20–30 sek. (po prostoru)", "Interier para / pas 20–30 sek. (për hapësirë)", "Notranjost prej / potem 20–30 s (na prostor)", "Interior before / after 20–30 s (per space)", "20–30秒室内前后对比（每个空间）")),
 ("loop", 500, 5, "sector", L("Видео-луп 2 мин. за екран / LED / саем", "Video-luk 2 min. za ekran / LED / sajam", "Video në qark 2 min. për ekran / LED / panair", "Video zanka 2 min za zaslon / LED / sejem", "2-min loop for screens / LED walls / fairs", "2分钟循环视频（屏幕 / LED / 展会）")),
 ("recruit", 700, 3, "sector", L("Филм за вработување 45 сек.", "Film za zapošljavanje 45 sek.", "Film rekrutimi 45 sek.", "Film za zaposlovanje 45 s", "Recruitment film 45 s", "45秒招聘影片")),
 ("portrait", 200, 10, "sector", L("Портрет на вработен 20 сек. (од ваши фотографии)", "Portret zaposlenog 20 sek. (iz vaših fotografija)", "Portret punonjësi 20 sek. (nga fotot tuaja)", "Portret zaposlenega 20 s (iz vaših fotografij)", "Employee portrait 20 s (from your photos)", "20秒员工肖像（基于贵方照片）")),
 ("localise", 150, 40, "ver", L("Локализација на готов филм (нов јазик, по филм)", "Lokalizacija gotovog filma (novi jezik, po filmu)", "Lokalizim i filmit të gatshëm (gjuhë e re, për film)", "Lokalizacija končanega filma (nov jezik, na film)", "Localise a finished film (new language, per film)", "成片本地化（新语言，每部）")),
 ("subs", 80, 6, "ver", L("Вградени титлови (по јазик)", "Ugrađeni titlovi (po jeziku)", "Titra të integruara (për gjuhë)", "Vžgani podnapisi (na jezik)", "Burned-in subtitles (per language)", "内嵌字幕（每种语言）")),
 ("formats", 150, 1, "ver", L("Дополнителни формати 1:1 + 4:5", "Dodatni formati 1:1 + 4:5", "Formate shtesë 1:1 + 4:5", "Dodatna formata 1:1 + 4:5", "Extra formats 1:1 + 4:5", "额外画幅 1:1 + 4:5")),
 ("logo", 150, 1, "ver", L("Анимирано лого (интро / крај)", "Animirani logo (uvod / kraj)", "Logo e animuar (hyrje / fund)", "Animiran logotip (uvod / konec)", "Animated logo (intro / outro)", "动态标志（片头 / 片尾）")),
 ("rev", 120, 3, "ver", L("Дополнителна рунда корекции", "Dodatna runda izmena", "Raund shtesë korrigjimesh", "Dodatni krog popravkov", "Extra revision round", "额外一轮修改")),
 ("bumper6", 150, 20, "film", L("Бампер 6 сек. (YouTube / pre-roll)", "Bamper 6 sek. (YouTube / pre-roll)", "Bumper 6 sek. (YouTube / pre-roll)", "Odbijač 6 s (YouTube / pre-roll)", "6 s bumper (YouTube / pre-roll)", "6秒贴片广告（YouTube / 前贴片）")),
 ("plan4w", 250, 1, "ver", L("План за објава за 4 недели со готови текстови", "Plan objava za 4 nedelje sa gotovim tekstovima", "Plan publikimi për 4 javë me tekste të gatshme", "Načrt objav za 4 tedne z že pripravljenimi besedili", "4-week publishing plan with ready post texts", "4周发布计划（含现成文案）")),
 ("trend3", 450, 5, "film", L("Пакет трендови: 3 вертикални трендовски видеа (9:16)", "Paket trendova: 3 vertikalna trend videa (9:16)", "Paketë trendesh: 3 video vertikale trendi (9:16)", "Paket trendov: 3 navpični trendovski videi (9:16)", "Trend reel pack: 3 vertical trend videos (9:16)", "潮流短视频包：3条竖屏潮流视频（9:16）")),
 ("explainer", 700, 5, "sector", L("Објаснувачки филм 45 сек. (производ / услуга, со титлови)", "Film-objašnjenje 45 sek. (proizvod / usluga, sa titlovima)", "Film shpjegues 45 sek. (produkt / shërbim, me titra)", "Pojasnjevalni film 45 s (izdelek / storitev, s podnapisi)", "Explainer film 45 s (product / service, with subtitles)", "45秒讲解影片（产品 / 服务，含字幕）")),
 ("character", 900, 3, "sector", L("AI лик на брендот: едно исто лице / маскота во сите ваши филмови (трениран модел, со писмена согласност)", "AI lik brenda: isto lice / maskota u svim vašim filmovima (treniran model, uz pisanu saglasnost)", "Personazh AI i markës: e njëjta fytyrë / maskotë në të gjithë filmat tuaj (model i trajnuar, me pëlqim me shkrim)", "AI lik blagovne znamke: isti obraz / maskota v vseh vaših filmih (naučen model, s pisnim soglasjem)", "AI brand character: one consistent face or mascot across all your films (trained model, written consent)", "AI品牌角色：所有影片使用同一张脸 / 吉祥物（专属训练模型，需书面同意）")),
]
PCT = [
 ("express", 20, L("Експресна испорака (5 работни дена)", "Ekspresna isporuka (5 radnih dana)", "Dorëzim ekspres (5 ditë pune)", "Hitra dostava (5 delovnih dni)", "Express delivery (5 working days)", "加急交付（5个工作日）")),
 ("rights", 25, L("Проширени права: ТВ, билборди, кино", "Proširena prava: TV, bilbordi, bioskop", "Të drejta të zgjeruara: TV, billboard, kinema", "Razširjene pravice: TV, plakati, kino", "Extended rights: TV, outdoor, cinema", "扩展使用权：电视、户外、影院")),
]
# Discount rules (never stacked on the same euro):
#  - a rank package already carries its bundle saving -> the volume discount applies ONLY to add-ons bought on top (and to EMPEROR)
#  - volume: 5 % from €4,000, 10 % from €8,000, 15 % from €15,000 of that add-on subtotal (× region factor)
#  - BARON commitment: 6 months −5 %, 12 months −10 % on the monthly fee (on top of its bundle saving, max. total ≈ 20 %)
VOLUME = [(30000, 18), (15000, 15), (10000, 12), (8000, 10), (6000, 7), (4000, 5), (2000, 3)]   # absolute ladder (x region factor), used by EMPEROR and a la carte
REL_TIERS = [(100, 10), (50, 8), (25, 5), (10, 3)]   # package extras: extras as % of the package price -> discount %; the better of the two ladders applies
CAP_PCT = 2                                           # a lowered package is priced at most this % under the package price (price never rises when an item is removed)
MONTHS_OFF = [(12, 10), (6, 5)]
POPULAR = ["film30", "spot15", "clips5", "localise", "subs", "formats"]

# ------------------------------------------------------------------ rank packages = components − bundle saving
# Ladder (owner 2026-11-28): SQUIRE < HERALD < KNIGHT < BARON (3-month total) < COUNT < DUKE < PRINCE < KING; EMPEROR = custom (à la carte).
# price(region) = round50( sum(component price in region) × (1 − saving) ), nudged by €50 so the visible saving stays 5–13 %;
# the saving shown is always à la carte − price.
# Bundles are sets of deliverables, never sectors (owner 2026-11-29). Same items and prices everywhere; kf = key frames the client chooses from, per film.
# v4 (owner 2026-12-01: "yes on the price restructure ... enrichment of the bundles on all the bundles"):
#  * the ladder grows by FILMS; every film is delivered in 16:9 and native vertical 9:16 (one item, no "mobile" line)
#  * 6 full-resolution stills per film are included (shown as "value €30 per film"); they no longer drive the ladder
#  * fixed base prices (below); a region pays round50(base × factor); SQUIRE keeps its v3 regional prices (already quoted in e-mails)
#  * à la carte = the same list prices; the saving shown is always à la carte − price (honest, now larger)
#  * floor: never under €350 per 30 s film (base region)
#  * variants keep their v3 offset to their rank's base price (LED +450, launch −400, explain +150, markets +1,050)
PRINCE_C = dict(hero45=1, film30=7, cut15=8, spin=6, plan4w=1)
KING_C = dict(hero45=1, film30=11, cut15=12, spin=10, plan4w=1, bumper6=1)
PACKAGES = {
 "squire": dict(rank="SQUIRE", base=600, films=1, kf=3, comps=dict(film30=1, cut15=1),
                name=L("Пилот филм", "Pilot film", "Film pilot", "Pilot film", "Pilot film", "试点影片")),
 "herald": dict(rank="HERALD", base=950, films=2, kf=4, comps=dict(film30=2, cut15=2),
                name=L("Два филма", "Dva filma", "Dy filma", "Dva filma", "Two films", "双影片")),
 "knight": dict(rank="KNIGHT", base=1350, films=3, kf=4, comps=dict(film30=3, cut15=3, spin=3),
                name=L("Три филма + кратки клипови", "Tri filma + kratki klipovi", "Tre filma + klipe të shkurtra", "Trije filmi + kratki posnetki", "Three films + spin-offs", "三部影片 + 衍生短片")),
 "baron":  dict(rank="BARON", base=750, films=2, kf=3, comps=dict(film30=2, cut15=1, spin=3), per="month", min_units=3, max_units=12,
                name=L("Месечна содржина", "Mesečni sadržaj", "Përmbajtje mujore", "Mesečna vsebina", "Monthly content", "月度内容")),
 "count":  dict(rank="COUNT", base=1850, films=4, kf=5, comps=dict(hero45=1, film30=3, cut15=4, spin=3, subs=1),
                name=L("Четири филма (главен + 3)", "Četiri filma (glavni + 3)", "Katër filma (kryesor + 3)", "Štirje filmi (glavni + 3)", "Four films (hero + 3)", "四部影片（主片 + 3部）")),
 "duke":   dict(rank="DUKE", base=2500, films=6, kf=6, comps=dict(hero45=1, film30=5, cut15=6, spin=4, logo=1),
                name=L("Шест филмови + лого", "Šest filmova + logo", "Gjashtë filma + logo", "Šest filmov + logotip", "Six films + logo", "六部影片 + 动态标志")),
 "prince": dict(rank="PRINCE", base=3300, films=8, kf=8, comps=PRINCE_C,
                name=L("Кампања", "Kampanja", "Fushatë", "Kampanja", "Campaign", "营销活动")),
 "king":   dict(rank="KING", base=4800, films=12, kf=10, comps=KING_C,
                name=L("Сезонска кампања", "Sezonska kampanja", "Fushatë sezonale", "Sezonska kampanja", "Seasonal campaign", "季节性营销活动")),
 # variants (same rank, not on the ladder)
 "led":    dict(rank="PRINCE", base=3750, films=8, kf=8, comps=dict(PRINCE_C, loop=1), variant=True,
                name=L("LED / екрани", "LED / ekrani", "LED / ekrane", "LED / zasloni", "LED / screen content", "LED / 屏幕内容")),
 "launch": dict(rank="COUNT", base=1450, films=2, kf=5, comps=dict(film30=2, cut15=2, spin=3, bumper6=1, formats=1), variant=True,
                name=L("Лансирање на модел / производ", "Lansiranje modela / proizvoda", "Lansim modeli / produkti", "Lansiranje modela / izdelka", "Model / product launch kit", "车型 / 产品上市套装")),
 "explain": dict(rank="KNIGHT", base=1500, films=3, kf=4, comps=dict(explainer=2, film30=1, cut15=1, spin=3, subs=2), variant=True,
                name=L("Објаснувачки пакет", "Paket objašnjenja", "Paketë shpjeguese", "Pojasnjevalni paket", "Explainer pack", "讲解套装")),
 "markets": dict(rank="KING", base=5850, films=12, kf=10, comps=dict(KING_C, localise=8), variant=True,
                name=L("Повеќе пазари", "Više tržišta", "Disa tregje", "Več trgov", "Multi-market", "多市场")),
}
SQUIRE_V3 = dict(base=600, rs=700, hr=800, si=900, em=750, intl=900, west=1250)   # pilot price already quoted in sent e-mails: unchanged
FILM_FLOOR = 350
STILLS = L("Слики: 6 по филм, полна резолуција, вклучено (вредност €30 по филм)", "Slike: 6 po filmu, puna rezolucija, uključeno (vrednost €30 po filmu)",
           "Imazhe: 6 për film, rezolucion i plotë, të përfshira (vlera €30 për film)", "Slike: 6 na film, polna ločljivost, vključeno (vrednost €30 na film)",
           "Stills: 6 per film, full resolution, included (value €30 per film)", "静帧：每部影片6张，原始分辨率，已包含（每部价值€30）")
KF = L("Клучни кадри за избор: {n} по филм", "Ključni kadrovi za izbor: {n} po filmu", "Kuadro kryesore për zgjedhje: {n} për film", "Ključni kadri za izbor: {n} na film", "Key frames to choose from: {n} per film", "供选择的关键画面：每部影片{n}个")
LADDER_IDS = ["squire", "herald", "knight", "baron", "count", "duke", "prince", "king"]
RANK = {k: p["rank"] for k, p in PACKAGES.items()}; RANK["custom"] = "EMPEROR"
LADDER = ["SQUIRE", "HERALD", "KNIGHT", "BARON", "COUNT", "DUKE", "PRINCE", "KING", "EMPEROR"]
def ranked(rank, name): return f"{rank} · {name}"
# v1 card ids and v2-draft ids -> rank packages
LEGACY = dict(p1="squire", p2="prince", p3="baron", b1="duke", b2="knight", b3="knight", b4="herald", b5="king", b6="count",
              starter="squire", campaign="prince", monthly="baron", developer="duke", staging="knight", interiors="knight", timelapse="herald",
              seasonal="king", employer="count")
SAVE_LBL = L("Заштеда на пакетот", "Ušteda paketa", "Kursim i paketës", "Prihranek paketa", "Package saving", "套餐优惠")

def scale(base, region): return r10(base * REGIONS[region]["f"])
def alacarte(comps, region): return sum(scale(dict((a[0], a[1]) for a in ADDONS)[k], region) * n for k, n in comps.items())
def pkg_price(pid, region, alt=False):
    p = PACKAGES[pid]
    if pid == "squire": return SQUIRE_V3[region]
    return r50(p["base"] * REGIONS[region]["f"])
def save_pct(pid, region):
    ala = alacarte(PACKAGES[pid]["comps"], region); return int(100 * (ala - pkg_price(pid, region)) / ala)

# ------------------------------------------------------------------ pricing (shared by the service; configurator.js mirrors it)
class Invalid(ValueError): pass

def resolve(pid):
    pid = LEGACY.get(pid, pid)
    return pid, {}

def selection_items(cat, region, sel):
    """Full item quantities {id: qty} of a selection. v4 sends sel.items (package items included);
    older clients send sel.opts (extras only) -> package items + extras."""
    P = cat["regions"][region]; pid, _ = resolve(sel.get("pkg"))
    base = {}
    if pid in P["packages"]:
        pk = P["packages"][pid]; base = dict(pk["alt_comps"] if (sel.get("alt") and pk.get("alt_comps")) else pk["comps"])
    raw = sel.get("items")
    if isinstance(raw, dict) and "mobile" in raw: raw = {k: v for k, v in raw.items() if k != "mobile"}   # v3 clients: 9:16 is part of every film now
    if raw is None:
        raw = dict(base); extra = sel.get("opts") or {}
        if not isinstance(extra, dict): raise Invalid("opts")
        extra = {k: v for k, v in extra.items() if k != "mobile"}
        for k, v in extra.items():
            try: raw[k] = raw.get(k, 0) + int(v)
            except Exception: raise Invalid(k)
    if not isinstance(raw, dict): raise Invalid("items")
    items = {}
    for k, v in raw.items():
        a = P["addons"].get(k)
        if a is None: raise Invalid("option " + str(k)[:20])
        try: n = int(v)
        except Exception: raise Invalid(k)
        if not 0 <= n <= max(a["max"], base.get(k, 0)): raise Invalid(k)
        if n: items[k] = n
    return pid, base, items

def price(cat, lang, sel, region=None, detail=False, slop=False):
    """Validate a selection and price it. Client prices are never trusted.
    sel = {pkg, alt, units, items{id: qty incl. package items}, express, rights, quote_only, brief}
    Rule (v4): every package item at or above its included quantity -> package price + extras at list price
    (volume discount on the extras only); any package item lowered -> the whole selection is priced a la carte
    (list prices, volume discount on all of it), no package saving; EMPEROR is always a la carte.
    Returns (lines, total, quote_only), or a dict with mode / saving / included when detail=True."""
    if lang not in cat["langs"]: lang = "en"
    region = region if region in cat["regions"] else LANG_REGION.get(lang, DEFAULT_REGION)
    P = cat["regions"][region]; T = cat["langs"][lang]
    pid, base, items = selection_items(cat, region, sel)
    if pid not in P["packages"] and pid != "custom": raise Invalid("package")
    pk = P["packages"].get(pid); units = 1
    if pk and pk.get("per"):
        try: units = int(sel.get("units", pk["min_units"]))
        except Exception: raise Invalid("units")
        if not pk["min_units"] <= units <= pk["max_units"]: raise Invalid("units")
    mode = "package" if pk and all(items.get(k, 0) >= n for k, n in base.items()) else "alacarte"
    alt = bool(pk and sel.get("alt") and pk.get("alt_comps"))
    lines = []; saving = 0
    if mode == "package":
        name = ranked(pk["rank"], T["packages"][pid]["altname" if alt else "name"]) + (" (" + T["units"]["unit"] + ")" if pk.get("per") else "")
        unit = pk["alt_price"] if alt else pk["price"]
        lines.append(dict(d=name, q=units, u=unit, a=unit * units, kind="base"))
        saving = (alacarte_of(P, base) - unit) * units
        if pk.get("per"):
            off = next((p for m, p in MONTHS_OFF if units >= m), 0)
            if off:
                d = -rh10(unit * units * off / 100.0); lines.append(dict(d=f'{T["ui"]["disc_months"]} (−{off} %)', q=1, u=d, a=d, kind="disc"))
        extra = {k: n - base.get(k, 0) for k, n in items.items() if n > base.get(k, 0)}
    else:
        extra = items
    adds = [dict(d=T["addons"][k] + (f" ({n} × {units} {T['units']['unit']})" if units > 1 else ""), q=n * units, u=P["addons"][k]["price"], a=P["addons"][k]["price"] * n * units, kind="addon") for k, n in extra.items()]
    lines += adds
    asum = sum(l["a"] for l in adds)        # discount only on items at list price, never on a package price
    off = next((p for t, p in P["volume"] if asum >= t), 0)
    if mode == "package" and asum:
        rel = next((p for r, p in REL_TIERS if asum * 100 >= r * unit * units), 0); off = max(off, rel)
    if off:
        d = -rh10(asum * off / 100.0); lines.append(dict(d=f'{T["ui"]["disc_volume"]} (−{off} %)', q=1, u=d, a=d, kind="disc"))
    if mode == "alacarte" and pk:           # monotone: removing an item never makes the selection dearer than the package it came from
        unit = pk["alt_price"] if alt else pk["price"]
        ext = {k: n - base.get(k, 0) for k, n in items.items() if n > base.get(k, 0)}
        esum = sum(P["addons"][k]["price"] * n * units for k, n in ext.items())
        eoff = next((p for t, p in P["volume"] if esum >= t), 0)
        mo = next((p for m, p in MONTHS_OFF if units >= m), 0) if pk.get("per") else 0
        cap = (unit - max(10, rh10(unit * CAP_PCT / 100.0))) * units - (rh10(unit * units * mo / 100.0) if mo else 0) + esum - (rh10(esum * eoff / 100.0) if eoff else 0)
        cur = sum(l["a"] for l in lines)
        if cur > cap: lines.append(dict(d=T["ui"]["cap"], q=1, u=cap - cur, a=cap - cur, kind="disc"))
    if mode == "package": saving += -sum(l["a"] for l in lines if l["kind"] == "disc" and l["a"] < 0 and not l["d"].startswith(T["ui"]["disc_months"]))
    net = sum(l["a"] for l in lines); floor_net = net
    quote_only = bool(sel.get("quote_only")) and pid == "custom"
    if slop and not quote_only and net > 0:   # "find the slop" credit: the find's tier % (1/2/3) off the net, one per order (accounts.py decides)
        sp = SLOP_PCT if slop is True else max(1, min(3, int(slop)))
        x = -max(1, int(net * sp / 100.0 + 0.5)); lines.append(dict(d=f'{T["ui"]["slop"]} (−{sp} %)', q=1, u=x, a=x, kind="slop")); net += x
    for k, pc, _ in PCT:
        if sel.get(k) in (1, True):
            x = rh10(net * pc / 100.0); lines.append(dict(d=f'{T["pct"][k]} (+{pc} %)', q=1, u=x, a=x, kind=k))
    total = sum(l["a"] for l in lines)
    if quote_only:
        if not (sel.get("brief") or "").strip(): raise Invalid("brief")
        total = 0
    elif total - (net - floor_net) < P["min_order"]: raise Invalid("below minimum")   # the slop credit never pushes an order under the minimum
    if detail: return dict(lines=lines, total=total, slop=any(l["kind"] == "slop" for l in lines), quote_only=quote_only, mode=mode if pk else "alacarte", saving=saving, items=items, region=region, units=units)
    return lines, total, quote_only

SLOP_PCT = 1

def alacarte_of(P, comps): return sum(P["addons"][k]["price"] * n for k, n in comps.items())

# ------------------------------------------------------------------ UI + PDF strings
UI = {
 "mk": dict(slop="Попуст за пронајдена грешка во филм", cap="Најмногу цената на пакетот", inpkg="во пакетот", restore="Врати го пакетот", lowered="Заштедата на пакетот е отстранета. Вратете ги ставките од пакетот за да ја добиете назад.", pkgbtn="Пакет", items="Ставки", each="по ставка", saving="Заштеда на пакетот", below="Под минималната нарачка за вашиот пазар", market="Цени за вашиот пазар, во евра", onreq="Цени на барање", loading="цена за вашиот пазар…", total="Вкупно", from_="од", inc="Вклучено", opts="Додатоци", popular="Најчесто", more="Сите додатоци", g_film="Повеќе филмови", g_sector="Филмови за вашиот сектор", g_ver="Верзии и додатоци",
            next="Продолжи", back="Назад", close="Затвори", submit="Испрати и преземи понуда", sending="Се испраќа…", done="Вашата понуда е подготвена",
            dl="Преземи ја понудата (PDF)", num="Број на понуда", company="Компанија", name="Име и презиме", email="Е-пошта", country="Земја", address="Адреса (опционално)",
            vat="Даночен број (опционално)", phone="Телефон (опционално)", notes="Забелешки", brief="Опишете што ви треба", custom="Понуда по мерка",
            custom_d="Изберете само што ви треба или опишете го проектот.", build="Состави понуда", quote="Побарај понуда по мерка", quote_d="Само опис, без цена: одговараме со понуда.",
            minorder="Минимална нарачка", err="Не успеавме да ја испратиме понудата. Отвораме е-пошта со вашиот избор.", req="Задолжително поле",
            vatnote="Цени во евра; ДДВ не се пресметува. Понуда, не фактура.", per="по", step1="1. Избор", step2="2. Податоци", units="Количина",
            consent="Се согласувам моите податоци да се користат за подготовка на оваа понуда и евентуален договор.",
            privacy="Податоците ги чуваме најмногу 24 месеци, потоа ги бришеме. Бришење порано: inf.unit@bigdogma.tech. Не ги споделуваме со трети лица.",
            nopriceq="Без цена: ќе добиете понуда по мерка.", disc_volume="Попуст за обем", disc_months="Попуст за подолг договор", start="Почетна точка",
            express="Експресна испорака (+20 %)", rights="Проширени права ТВ / билборд / кино (+25 %)", saved="Заштеда", sector="Препорачано за вашиот сектор"),
 "sr": dict(slop="Popust za pronađenu grešku u filmu", cap="Najviše cena paketa", inpkg="u paketu", restore="Vrati paket", lowered="Ušteda paketa je uklonjena. Vratite stavke paketa da biste je ponovo dobili.", pkgbtn="Paket", items="Stavke", each="po stavci", saving="Ušteda paketa", below="Ispod minimalne porudžbine za vaše tržište", market="Cene za vaše tržište, u evrima", onreq="Cene na upit", loading="cena za vaše tržište…", total="Ukupno", from_="od", inc="Uključeno", opts="Dodaci", popular="Najčešće", more="Svi dodaci", g_film="Još filmova", g_sector="Filmovi za vaš sektor", g_ver="Verzije i dodaci",
            next="Nastavi", back="Nazad", close="Zatvori", submit="Pošalji i preuzmi ponudu", sending="Šalje se…", done="Vaša ponuda je spremna",
            dl="Preuzmite ponudu (PDF)", num="Broj ponude", company="Kompanija", name="Ime i prezime", email="E-pošta", country="Država", address="Adresa (opciono)",
            vat="PIB / poreski broj (opciono)", phone="Telefon (opciono)", notes="Napomene", brief="Opišite šta vam treba", custom="Ponuda po meri",
            custom_d="Izaberite samo ono što vam treba ili opišite projekat.", build="Sastavi ponudu", quote="Zatraži ponudu po meri", quote_d="Samo opis, bez cene: odgovaramo ponudom.",
            minorder="Minimalna porudžbina", err="Ponudu nije bilo moguće poslati. Otvaramo e-poštu sa vašim izborom.", req="Obavezno polje",
            vatnote="Cene u evrima; PDV se ne obračunava. Ponuda, ne faktura.", per="po", step1="1. Izbor", step2="2. Podaci", units="Količina",
            consent="Slažem se da se moji podaci koriste za pripremu ove ponude i eventualnog ugovora.",
            privacy="Podatke čuvamo najviše 24 meseca, zatim ih brišemo. Brisanje ranije: inf.unit@bigdogma.tech. Ne delimo ih sa trećim licima.",
            nopriceq="Bez cene: dobićete ponudu po meri.", disc_volume="Popust na obim", disc_months="Popust za duži ugovor", start="Polazna tačka",
            express="Ekspresna isporuka (+20 %)", rights="Proširena prava TV / bilbord / bioskop (+25 %)", saved="Ušteda", sector="Preporučeno za vaš sektor"),
 "sq": dict(slop="Zbritje për gabimin e gjetur në film", cap="Maksimumi: çmimi i paketës", inpkg="në paketë", restore="Rikthe paketën", lowered="Kursimi i paketës u hoq. Rikthejini artikujt e paketës për ta marrë përsëri.", pkgbtn="Paketa", items="Artikujt", each="për artikull", saving="Kursimi i paketës", below="Nën porosinë minimale për tregun tuaj", market="Çmimet për tregun tuaj, në euro", onreq="Çmimet sipas kërkesës", loading="çmimi për tregun tuaj…", total="Gjithsej", from_="nga", inc="Përfshirë", opts="Shtesa", popular="Më të zgjedhurat", more="Të gjitha shtesat", g_film="Më shumë filma", g_sector="Filma për sektorin tuaj", g_ver="Versione dhe shtesa",
            next="Vazhdo", back="Prapa", close="Mbyll", submit="Dërgo dhe shkarko ofertën", sending="Po dërgohet…", done="Oferta juaj është gati",
            dl="Shkarko ofertën (PDF)", num="Numri i ofertës", company="Kompania", name="Emri dhe mbiemri", email="E-mail", country="Shteti", address="Adresa (opsionale)",
            vat="Numri tatimor (opsional)", phone="Telefoni (opsional)", notes="Shënime", brief="Përshkruani çfarë ju nevojitet", custom="Ofertë e personalizuar",
            custom_d="Zgjidhni vetëm atë që ju duhet ose përshkruani projektin.", build="Krijo ofertën", quote="Kërko ofertë të personalizuar", quote_d="Vetëm përshkrim, pa çmim: përgjigjemi me ofertë.",
            minorder="Porosia minimale", err="Oferta nuk u dërgua dot. Po hapim e-mailin me zgjedhjen tuaj.", req="Fushë e detyrueshme",
            vatnote="Çmimet në euro; nuk llogaritet TVSH. Ofertë, jo faturë.", per="për", step1="1. Zgjedhja", step2="2. Të dhënat", units="Sasia",
            consent="Pajtohem që të dhënat e mia të përdoren për përgatitjen e kësaj oferte dhe të një kontrate të mundshme.",
            privacy="I ruajmë të dhënat deri në 24 muaj, pastaj i fshijmë. Fshirje më herët: inf.unit@bigdogma.tech. Nuk i ndajmë me palë të treta.",
            nopriceq="Pa çmim: do të merrni ofertë të personalizuar.", disc_volume="Zbritje për vëllim", disc_months="Zbritje për kontratë më të gjatë", start="Pikënisja",
            express="Dorëzim ekspres (+20 %)", rights="Të drejta të zgjeruara TV / billboard / kinema (+25 %)", saved="Kursim", sector="E rekomanduar për sektorin tuaj"),
 "sl": dict(slop="Popust za najdeno napako v filmu", cap="Največ cena paketa", inpkg="v paketu", restore="Obnovi paket", lowered="Prihranek paketa je odstranjen. Vrnite postavke paketa, da ga znova dobite.", pkgbtn="Paket", items="Postavke", each="na postavko", saving="Prihranek paketa", below="Pod najmanjšim naročilom za vaš trg", market="Cene za vaš trg, v evrih", onreq="Cene po povpraševanju", loading="cena za vaš trg…", total="Skupaj", from_="od", inc="Vključeno", opts="Dodatki", popular="Najpogosteje", more="Vsi dodatki", g_film="Več filmov", g_sector="Filmi za vašo panogo", g_ver="Različice in dodatki",
            next="Naprej", back="Nazaj", close="Zapri", submit="Pošlji in prenesi ponudbo", sending="Pošiljanje…", done="Vaša ponudba je pripravljena",
            dl="Prenesite ponudbo (PDF)", num="Številka ponudbe", company="Podjetje", name="Ime in priimek", email="E-pošta", country="Država", address="Naslov (neobvezno)",
            vat="ID za DDV (neobvezno)", phone="Telefon (neobvezno)", notes="Opombe", brief="Opišite, kaj potrebujete", custom="Ponudba po meri",
            custom_d="Izberite samo, kar potrebujete, ali opišite projekt.", build="Sestavi ponudbo", quote="Zahtevaj ponudbo po meri", quote_d="Samo opis, brez cene: odgovorimo s ponudbo.",
            minorder="Najmanjše naročilo", err="Ponudbe ni bilo mogoče poslati. Odpiramo e-pošto z vašo izbiro.", req="Obvezno polje",
            vatnote="Cene v evrih; DDV se ne obračuna. Ponudba, ne račun.", per="na", step1="1. Izbira", step2="2. Podatki", units="Količina",
            consent="Strinjam se, da se moji podatki uporabijo za pripravo te ponudbe in morebitne pogodbe.",
            privacy="Podatke hranimo največ 24 mesecev, nato jih izbrišemo. Prej izbris: inf.unit@bigdogma.tech. Ne delimo jih s tretjimi osebami.",
            nopriceq="Brez cene: prejeli boste ponudbo po meri.", disc_volume="Popust za obseg", disc_months="Popust za daljšo pogodbo", start="Izhodišče",
            express="Hitra dostava (+20 %)", rights="Razširjene pravice TV / plakati / kino (+25 %)", saved="Prihranek", sector="Priporočeno za vašo panogo"),
 "en": dict(slop="Slop-finder discount", cap="Capped at the package price", inpkg="in package", restore="Restore package", lowered="Package saving removed: restore the package items to get it back.", pkgbtn="Package", items="Items", each="each", saving="Package saving", below="Below the minimum order for your market", market="Prices for your market, in EUR", onreq="Prices on request", loading="price for your market…", total="Total", from_="from", inc="Included", opts="Add-ons", popular="Most chosen", more="All add-ons", g_film="More films", g_sector="Films for your sector", g_ver="Versions and extras",
            next="Continue", back="Back", close="Close", submit="Submit and download offer", sending="Sending…", done="Your offer is ready",
            dl="Download your offer (PDF)", num="Offer number", company="Company", name="Full name", email="E-mail", country="Country", address="Address (optional)",
            vat="Tax / VAT number (optional)", phone="Phone (optional)", notes="Notes", brief="Describe what you need", custom="Custom offer",
            custom_d="Pick only what you need, or describe the project.", build="Build your offer", quote="Ask for a custom quote", quote_d="Brief only, no price: we reply with an offer.",
            minorder="Minimum order", err="We could not send the offer. Opening an e-mail with your selection.", req="Required field",
            vatnote="Prices in EUR; no VAT charged. An offer, not an invoice.", per="per", step1="1. Selection", step2="2. Details", units="Quantity",
            consent="I agree that my details are used to prepare this offer and a possible contract.",
            privacy="We keep these details for at most 24 months, then delete them. Earlier deletion: inf.unit@bigdogma.tech. Never shared with third parties.",
            nopriceq="No price: you will receive a custom quote.", disc_volume="Volume discount", disc_months="Longer-commitment discount", start="Starting point",
            express="Express delivery (+20 %)", rights="Extended rights TV / outdoor / cinema (+25 %)", saved="You save", sector="Recommended for your sector"),
 "zh": dict(slop="找瑕疵优惠", cap="不超过套餐价", inpkg="套餐内", restore="恢复套餐", lowered="已取消套餐优惠：恢复套餐项目即可重新享受。", pkgbtn="套餐", items="项目", each="单价", saving="套餐优惠", below="低于您所在市场的最低订单金额", market="您所在市场的价格（欧元）", onreq="价格面议", loading="您所在市场的价格…", total="合计", from_="起", inc="已包含", opts="加购项", popular="常选", more="全部加购项", g_film="更多影片", g_sector="行业影片", g_ver="版本与附加",
            next="继续", back="返回", close="关闭", submit="提交并下载报价单", sending="正在提交…", done="您的报价单已生成",
            dl="下载报价单（PDF）", num="报价编号", company="公司名称", name="联系人姓名", email="电子邮箱", country="国家/地区", address="地址（选填）",
            vat="税号（选填）", phone="电话（选填）", notes="备注", brief="请描述您的需求", custom="定制方案",
            custom_d="只选您需要的项目，或描述您的项目。", build="自定义报价", quote="申请定制报价", quote_d="仅提交需求说明，不含价格：我们将回复报价。",
            minorder="最低订单金额", err="报价提交失败，正在打开邮件并附上您的选择。", req="必填项",
            vatnote="价格以欧元计，不收取增值税。本文件为报价单，并非发票。", per="每", step1="1. 选择", step2="2. 信息", units="数量",
            consent="我同意我的信息用于准备本报价单及可能的合同。",
            privacy="我们最多保存这些信息24个月，之后删除。如需提前删除：inf.unit@bigdogma.tech。不会与第三方共享。",
            nopriceq="不含价格：您将收到定制报价。", disc_volume="批量折扣", disc_months="长期合作折扣", start="起点",
            express="加急交付（+20%）", rights="扩展使用权：电视 / 户外 / 影院（+25%）", saved="节省", sector="为贵行业推荐"),
}
PDF = {
 "mk": dict(title="ПОНУДА", scan="Страницата со вашите филмови", num="Број", date="Датум", valid="Важи до", page="Страница", of="од", from_="Од", to="До", desc="Опис", qty="Кол.", unit="Цена", line="Износ",
            total="ВКУПНО (EUR)", signoff="За BIG DOGMA: Blagoj N., основач", incl="Вклучено во пакетот", notes="Забелешки", terms="Услови", accept="Прифаќање на понудата", by="Прифатено од (име, функција)",
            sig="Потпис и печат", dt="Датум", brief="Опис од клиентот", studio="онлајн AI видео студио", quote="Барање за понуда по мерка: цената ќе ја потврдиме во писмена понуда.",
            n=["Сите цени се во евра (EUR). На оваа понуда не се пресметува ДДВ; евентуалните даноци и давачки во земјата на клиентот се обврска на клиентот.",
               "Ова е понуда, а не фактура. Фактурата и податоците за плаќање се испраќаат по писменото прифаќање.", "Понудата важи 30 дена од датумот на издавање."],
            t=["Плаќање: 50 % при прифаќање; 50 % по одобрување на финалната верзија, пред предавање на финалните фајлови.",
               "Испорака: 7–10 работни дена по одобрување на клучните кадри (експрес: 5).", "Вклучени 2 рунди корекции; рунда = една збирна листа на измени.",
               "Права: неексклузивни, без временско ограничување, за веб, мрежи, ваши екрани, салони и саеми; ТВ / билборд / кино со проширени права.",
               "Сите филмови се генерирани со AI, без снимање, и се означени согласно правилата на платформите и важечките закони.",
               "Ништо не се објавува без ваше писмено одобрение. Клиентот доставува лого, фотографии и податоци и потврдува дека има право да ги користи.",
               "Откажување пред одобрување на клучните кадри: се враќа авансот намален за 30 % од авансот; по одобрувањето авансот не се враќа.",
               "Личните податоци се користат само за понудата и договорот и се чуваат најмногу 24 месеци."]),
 "sr": dict(title="PONUDA", scan="Stranica sa vašim filmovima", num="Broj", date="Datum", valid="Važi do", page="Strana", of="od", from_="Od", to="Za", desc="Opis", qty="Kol.", unit="Cena", line="Iznos",
            total="UKUPNO (EUR)", signoff="Za BIG DOGMA: Blagoj N., osnivač", incl="Uključeno u paket", notes="Napomene", terms="Uslovi", accept="Prihvatanje ponude", by="Prihvatio (ime, funkcija)",
            sig="Potpis i pečat", dt="Datum", brief="Opis klijenta", studio="onlajn AI video studio", quote="Zahtev za ponudu po meri: cenu ćemo potvrditi u pisanoj ponudi.",
            n=["Sve cene su u evrima (EUR). Na ovu ponudu se ne obračunava PDV; eventualni porezi i dažbine u zemlji klijenta obaveza su klijenta.",
               "Ovo je ponuda, a ne faktura. Faktura i podaci za plaćanje šalju se posle pisanog prihvatanja.", "Ponuda važi 30 dana od datuma izdavanja."],
            t=["Plaćanje: 50 % pri prihvatanju; 50 % po odobrenju finalne verzije, pre predaje finalnih fajlova.",
               "Isporuka: 7–10 radnih dana od odobrenja ključnih kadrova (ekspres: 5).", "Uključene 2 runde izmena; runda = jedna zbirna lista izmena.",
               "Prava: neekskluzivna, bez vremenskog ograničenja, za web, mreže, vaše ekrane, salone i sajmove; TV / bilbord / bioskop uz proširena prava.",
               "Svi filmovi su generisani uz AI, bez snimanja, i označeni u skladu sa pravilima platformi i važećim zakonima.",
               "Ništa se ne objavljuje bez vašeg pisanog odobrenja. Klijent dostavlja logo, fotografije i podatke i potvrđuje pravo njihovog korišćenja.",
               "Otkazivanje pre odobrenja ključnih kadrova: avans se vraća umanjen za 30 % avansa; posle odobrenja avans se ne vraća.",
               "Lični podaci koriste se samo za ponudu i ugovor i čuvaju se najviše 24 meseca."]),
 "sq": dict(title="OFERTË", scan="Faqja me filmat tuaj", num="Numri", date="Data", valid="E vlefshme deri", page="Faqja", of="nga", from_="Nga", to="Për", desc="Përshkrimi", qty="Sasia", unit="Çmimi", line="Shuma",
            total="GJITHSEJ (EUR)", signoff="Për BIG DOGMA: Blagoj N., themelues", incl="Përfshirë në paketë", notes="Shënime", terms="Kushtet", accept="Pranimi i ofertës", by="Pranuar nga (emri, pozita)",
            sig="Nënshkrimi dhe vula", dt="Data", brief="Përshkrimi i klientit", studio="studio online video me AI", quote="Kërkesë për ofertë të personalizuar: çmimin do ta konfirmojmë me ofertë me shkrim.",
            n=["Të gjitha çmimet janë në euro (EUR). Në këtë ofertë nuk llogaritet TVSH; taksat dhe detyrimet e mundshme në vendin e klientit janë përgjegjësi e klientit.",
               "Kjo është ofertë, jo faturë. Fatura dhe të dhënat e pagesës dërgohen pas pranimit me shkrim.", "Oferta është e vlefshme 30 ditë nga data e lëshimit."],
            t=["Pagesa: 50 % në pranim; 50 % pas miratimit të versionit final, para dorëzimit të skedarëve finalë.",
               "Dorëzimi: 7–10 ditë pune pas miratimit të kuadrove kryesore (ekspres: 5).", "Përfshihen 2 raunde korrigjimesh; raund = një listë e përbashkët ndryshimesh.",
               "Të drejtat: jo ekskluzive, pa afat, për web, rrjete, ekranet tuaja, sallone dhe panaire; TV / billboard / kinema me të drejta të zgjeruara.",
               "Të gjithë filmat krijohen me AI, pa xhirime, dhe shënohen sipas rregullave të platformave dhe ligjeve në fuqi.",
               "Asgjë nuk publikohet pa miratimin tuaj me shkrim. Klienti siguron logon, fotot dhe të dhënat dhe konfirmon të drejtën për t'i përdorur.",
               "Anulim para miratimit të kuadrove kryesore: paradhënia kthehet minus 30 % të saj; pas miratimit paradhënia nuk kthehet.",
               "Të dhënat personale përdoren vetëm për ofertën dhe kontratën dhe ruhen deri në 24 muaj."]),
 "sl": dict(title="PONUDBA", scan="Stran z vašimi filmi", num="Številka", date="Datum", valid="Velja do", page="Stran", of="od", from_="Od", to="Za", desc="Opis", qty="Kol.", unit="Cena", line="Znesek",
            total="SKUPAJ (EUR)", signoff="Za BIG DOGMA: Blagoj N., ustanovitelj", incl="Vključeno v paket", notes="Opombe", terms="Pogoji", accept="Sprejem ponudbe", by="Sprejel (ime, funkcija)",
            sig="Podpis in žig", dt="Datum", brief="Opis naročnika", studio="spletni AI video studio", quote="Zahteva za ponudbo po meri: ceno bomo potrdili v pisni ponudbi.",
            n=["Vse cene so v evrih (EUR). Na to ponudbo se DDV ne obračuna; morebitni davki in dajatve v državi naročnika so obveznost naročnika.",
               "To je ponudba, ne račun. Račun in podatki za plačilo so poslani po pisnem sprejemu.", "Ponudba velja 30 dni od datuma izdaje."],
            t=["Plačilo: 50 % ob sprejemu; 50 % po potrditvi končne različice, pred predajo končnih datotek.",
               "Dostava: 7–10 delovnih dni po potrditvi ključnih kadrov (hitro: 5).", "Vključena 2 kroga popravkov; krog = en skupni seznam sprememb.",
               "Pravice: neizključne, časovno neomejene, za splet, omrežja, vaše zaslone, salone in sejme; TV / plakati / kino z razširjenimi pravicami.",
               "Vsi filmi so ustvarjeni z umetno inteligenco, brez snemanja, in označeni v skladu s pravili platform in veljavno zakonodajo.",
               "Nič ni objavljeno brez vašega pisnega soglasja. Naročnik zagotovi logotip, fotografije in podatke ter potrdi pravico do njihove uporabe.",
               "Odpoved pred potrditvijo ključnih kadrov: predplačilo se vrne, zmanjšano za 30 % predplačila; po potrditvi se ne vrne.",
               "Osebni podatki se uporabijo samo za ponudbo in pogodbo ter se hranijo največ 24 mesecev."]),
 "en": dict(title="OFFER", scan="Your private page", num="Number", date="Date", valid="Valid until", page="Page", of="of", from_="From", to="To", desc="Description", qty="Qty", unit="Unit price", line="Amount",
            total="TOTAL (EUR)", signoff="For BIG DOGMA: Blagoj N., Founder", incl="Included in the package", notes="Notes", terms="Terms", accept="Acceptance of the offer", by="Accepted by (name, position)",
            sig="Signature and stamp", dt="Date", brief="Client brief", studio="online AI video studio", quote="Request for a custom quote: we will confirm the price in a written offer.",
            n=["All prices are in euros (EUR). No VAT is charged on this offer; any taxes or duties in the client's country are the client's responsibility.",
               "This is an offer, not an invoice. The invoice and payment details are sent after written acceptance.", "This offer is valid for 30 days from the issue date."],
            t=["Payment: 50 % on acceptance; 50 % on approval of the final cut, before the final files are handed over.",
               "Delivery: 7–10 working days after key-frame approval (express: 5).", "2 revision rounds included; a round = one consolidated list of changes.",
               "Rights: non-exclusive, perpetual, for web, social, your own screens, showrooms and trade fairs; TV / outdoor / cinema with extended rights.",
               "Every film is AI-generated, without a shoot, and labelled as required by platform rules and applicable law.",
               "Nothing is published without your written approval. The client supplies logos, photos and data and confirms the right to use them.",
               "Cancellation before key-frame approval: the deposit is refunded minus 30 % of the deposit; after approval the deposit is non-refundable.",
               "Personal data is used only for this offer and a contract and kept for at most 24 months."]),
 "zh": dict(title="报价单", scan="您的专属页面", num="编号", date="日期", valid="有效期至", page="页", of="/", from_="报价方", to="客户", desc="项目说明", qty="数量", unit="单价", line="金额",
            total="合计（欧元）", signoff="BIG DOGMA 代表：Blagoj N.，创始人", incl="套餐已包含", notes="说明", terms="条款", accept="报价确认", by="确认人（姓名、职务）",
            sig="签字及盖章", dt="日期", brief="客户需求说明", studio="在线AI视频工作室", quote="定制报价申请：我们将以书面报价确认价格。",
            n=["所有价格以欧元（EUR）计。本报价不收取增值税；客户所在国如有任何税费，由客户自行承担。",
               "本文件为报价单，并非发票。书面确认后将发送发票及付款信息。", "本报价自出具之日起30天内有效。"],
            t=["付款：确认时支付50%；终版确认后、交付最终文件前支付50%。", "交付：关键画面确认后7–10个工作日（加急：5个工作日）。", "含2轮修改；每轮为一份汇总修改清单。",
               "使用权：非独家、永久，适用于网站、社交媒体、自有屏幕、展厅及展会；电视 / 户外 / 影院需扩展使用权。",
               "所有影片均由AI生成，无实拍，并按平台规则及适用法律予以标注。", "未经贵方书面批准，不会发布任何内容。客户提供标志、图片及数据，并确认拥有使用权。",
               "关键画面确认前取消：退还预付款扣除预付款的30%；确认后预付款不予退还。", "个人信息仅用于本报价及合同，最长保存24个月。"]),
}

# ------------------------------------------------------------------ build
PERMONTH = L("месечно · минимум 3 месеци · 6 мес. −5 % · 12 мес. −10 %", "mesečno · minimum 3 meseca · 6 mes. −5 % · 12 mes. −10 %", "në muaj · minimumi 3 muaj · 6 muaj −5 % · 12 muaj −10 %",
             "na mesec · najmanj 3 mesece · 6 mes. −5 % · 12 mes. −10 %", "per month · minimum 3 months · 6 months −5 % · 12 months −10 %", "每月 · 最短3个月 · 6个月 −5% · 12个月 −10%")
OR = L("или", "ili", "ose", "ali", "or", "或")
def include(comps, l):
    lab = {a[0]: a[4][l] for a in ADDONS}
    return [(lab[k].replace("5", str(5 * n), 1) if k == "clips5" else f"{n} × {lab[k]}" if n > 1 else lab[k]) for k, n in comps.items()]

def build_core():
    regions = {}
    for r, v in REGIONS.items():
        f = v["f"]; pk = {}
        for k, p in PACKAGES.items():
            pk[k] = dict(rank=p["rank"], price=pkg_price(k, r), alacarte=alacarte(p["comps"], r), save_pct=save_pct(k, r), comps=p["comps"], kf=p["kf"], films=p["films"],
                         per=p.get("per"), min_units=p.get("min_units", 1), max_units=p.get("max_units", 1), variant=bool(p.get("variant")),
                         alt_price=pkg_price(k, r) if p.get("alt") else None, alt_comps=p.get("alt"))   # KNIGHT: one price for either choice
        regions[r] = dict(factor=f, countries=v["countries"], packages=pk,
                          addons={a[0]: dict(price=scale(a[1], r), max=a[2], group=a[3]) for a in ADDONS},
                          volume=[[r50(t * f), p] for t, p in VOLUME], min_order=pk["squire"]["price"])
    langs = {}
    for l in LANGS:
        P = {}
        for k, p in PACKAGES.items():
            inc = include(p["comps"], l)
            if p.get("alt"): inc = [inc[0] + f"  {OR[l]}  " + include(p["alt"], l)[0]] + inc[1:]
            inc.append(STILLS[l]); inc.append(KF[l].format(n=p["kf"]))
            if p.get("per"): inc.append(PERMONTH[l])
            P[k] = dict(name=p["name"][l], altname=(p["altname"][l] if p.get("altname") else None), rank=p["rank"], include=inc + [STD[l]])
        langs[l] = dict(packages=P, units=dict(label=UNIT["month"]["label"][l], unit=UNIT["month"]["unit"][l]),
                        addons={a[0]: a[4][l] for a in ADDONS}, pct={k: lab[l] for k, _, lab in PCT}, save=SAVE_LBL[l], ui=UI[l], pdf=PDF[l])
    return dict(version=4, currency="EUR", validity_days=30, email="inf.unit@bigdogma.tech", site="bigdogma.tech", brand="BIG DOGMA · AI STUDIO | MK",
                issuer="Blagoj N., Founder", regions=regions, langs=langs, months_off=MONTHS_OFF, rel=[[r, p] for r, p in REL_TIERS], cap_pct=CAP_PCT, popular=POPULAR, pct=[[k, p] for k, p, _ in PCT],
                rank=RANK, ladder=LADDER, ladder_ids=LADDER_IDS, legacy=LEGACY, lang_region=LANG_REGION, default_region=DEFAULT_REGION)

EXTRA = os.path.join(HERE, "langs_extra.json")
FR_EXTRA = os.path.join(HERE, "lang_fr.json")
def _map(o, tr, lg):
    if isinstance(o, str):
        if o in tr: return tr[o].get(lg, o)
        m = re.match(r"^(\d+) × (.+)$", o)                          # "N × item": build it from the translated item
        if m and m.group(2) in tr: return f"{m.group(1)} × {tr[m.group(2)].get(lg, m.group(2))}"
        return o
    if isinstance(o, dict): return {k: _map(v, tr, lg) for k, v in o.items()}
    if isinstance(o, list): return [_map(v, tr, lg) for v in o]
    return o
def build():
    """Catalogue with the hand-written languages plus reviewed translation overlays."""
    cat = build_core()
    if os.path.exists(EXTRA):
        tr = json.load(open(EXTRA, encoding="utf-8"))
        for lg in ("hr", "bg"): cat["langs"][lg] = _map(cat["langs"]["en"], tr, lg)
        cat["lang_region"] = dict(cat["lang_region"], hr="hr", bg="base")
    if os.path.exists(FR_EXTRA):
        raw = json.load(open(FR_EXTRA, encoding="utf-8"))
        tr = {source: {"fr": translated} for source, translated in raw.items()}
        cat["langs"]["fr"] = _map(cat["langs"]["en"], tr, "fr")
        cat["lang_region"] = dict(cat["lang_region"], fr="west")
    return cat

def fmt(n, lang):
    s = f"{abs(int(n)):,}"
    if lang == "fr": return ("−" if n < 0 else "") + s.replace(",", "\u202f") + " €"
    return ("−" if n < 0 else "") + "€" + (s if lang in ("en", "zh") else s.replace(",", "."))

def ladder_prices(cat, region="base"):
    """(rank, id, comparable price) in ladder order; BARON counts its 3-month minimum."""
    P = cat["regions"][region]["packages"]
    return [(P[k]["rank"], k, P[k]["price"] * P[k]["min_units"]) for k in LADDER_IDS]

def table(cat):
    rows = []
    for r in cat["regions"]:
        P = cat["regions"][r]["packages"]
        rows.append([r] + [P[k]["price"] for k in LADDER_IDS] + [P["led"]["price"], P["markets"]["price"]])
    return rows

if __name__ == "__main__":
    cat = build(); s = json.dumps(cat, ensure_ascii=False, separators=(",", ":"))
    open(os.path.join(HERE, "catalog.json"), "w", encoding="utf-8").write(s)
    print("catalog.json", len(s), "bytes")
    print("region | " + " | ".join(RANK[k] for k in LADDER_IDS) + " | PRINCE·LED | KING·markets   (BARON = per month)")
    for row in table(cat): print(" | ".join(str(x) for x in row))
    B = cat["regions"]["base"]["packages"]
    for k in LADDER_IDS + ["led", "markets"]:
        p = B[k]; print(f'{p["rank"]:8} {k:8} à la carte {p["alacarte"]:>5}  price {p["price"]:>5}  saving {p["alacarte"] - p["price"]:>4} ({100 * (p["alacarte"] - p["price"]) / p["alacarte"]:.1f} %)')
