#!/usr/bin/env python3
"""Rebuild the outreach drafts for the live pitch pages that were never emailed (owner 2026-11-29: the original drafts and recipients
were lost with the session scratchpad). Texts are the original templates, unchanged except the pilot price, which now comes from the
offer catalogue (SQUIRE in the page's market):
  leads_more/build_sector_pages.py  EM / EM_LED  -> pages with studio example films for a sector, and the Chinese flexible-LED pages
  leads10/build_pages.py            TX           -> pages with two concept films made for the company
Nothing is sent here. Private data (addresses, tokens) stays out of the repo: inputs and outputs are paths given on the command line.
  (design v3 motion: hosted banner + 3D headings from https://bigdogma.tech/email/motion/ , built by motion/make_standard_assets.py)
  rebuild_drafts.py <pages.json> <contacts.json> <out dir>
  -> <out>/<key>.html, <key>.txt (subject on line 1), <key>.json (to, cc, subject, page, lang), and <out>/index.json
"""
import os, re, sys, json, html as H
P = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, f"{P}/outreach/email"); sys.path.insert(0, f"{P}/cut")
import bd_email_v3 as M3
def grab(path, start, end):
    s = open(path, encoding="utf-8").read(); a = s.index(start); b = s.index(end, a); return s[a:b]
NS = {}
exec(grab(f"{P}/leads_more/build_sector_pages.py", "PILOT = {", "# ------------------------------------------------------------------ build one company"), NS)
exec(grab(f"{P}/leads10/build_pages.py", "TX = {", "\nFIN = "), NS)
EM, EM_LED, ANGLE, TX = NS["EM"], NS["EM_LED"], NS["ANGLE"], NS["TX"]
CAT = json.load(open(f"{P}/offer/catalog.json", encoding="utf-8"))
TYPES = {"en": {"social": "9:16", "explainer": "Explainer", "story": "Story", "transform": "Before / after", "commercial": "Commercial"},
         "sr": {"social": "9:16", "explainer": "Objašnjenje", "story": "Priča", "transform": "Pre / posle", "commercial": "Reklama"},
         "sq": {"social": "9:16", "explainer": "Shpjegues", "story": "Histori", "transform": "Para / pas", "commercial": "Reklamë"},
         "mk": {"social": "9:16", "explainer": "Објаснување", "story": "Приказна", "transform": "Пред / потоа", "commercial": "Реклама"}}
CONCEPT = {"en": "Concept film", "sr": "Koncept film", "sq": "Film koncept", "mk": "Концепт филм"}
pages, contacts, OUT = json.load(open(sys.argv[1])), {c["name"]: c for c in json.load(open(sys.argv[2]))}, sys.argv[3]
os.makedirs(OUT, exist_ok=True)
def pilot(region, lang):
    r = region if region in CAT["regions"] else ("intl" if "intl" in CAT["regions"] else CAT["default_region"])
    v = CAT["regions"][r]["packages"]["squire"]["price"]
    return f"€{v:,}".replace(",", "." if lang in ("mk", "sr", "sq") else ",")
CYR = dict(zip("абвгдѓеѐжзѕијклљмнњопрстќуфхцчџш", ["a","b","v","g","d","gj","e","e","zh","z","dz","i","j","k","l","lj","m","n","nj","o","p","r","s","t","kj","u","f","h","c","ch","dz","sh"]))
def key(name):
    n = "".join(CYR.get(ch, ch) for ch in name.lower()).translate(str.maketrans("čćšžđëçðıíöóúáéýþæø", "ccszdecdiiooaaeyþao")).replace("þ", "th")
    return re.sub(r"[^a-z0-9]+", "_", n).strip("_") or "x"
films_word = {"en": "Your films", "mk": "Вашите филмови", "sr": "Vaši filmovi", "sq": "Filmat tuaj", "hr": "Vaši filmovi", "sl": "Vaši filmi"}
index = []
for tok, pg in sorted(pages.items(), key=lambda x: x[1]["name"].lower()):
    name, lang, url = pg["name"], pg["lang"], pg["url"]
    c = contacts.get(name) or contacts.get(name.split(" (")[0]) or {}
    films = pg["films"]; fid0 = films[0][0] if films else ""
    sect = pg.get("sect") or (re.search(r"\d+ примери-филмови за ([^\n]+)", pg.get("txt", "")) or [None, ""])[1]
    p = pilot(pg.get("region"), lang); titles = dict(films)
    if fid0.startswith("cf_oled"):           # Chinese flexible-LED makers
        kind = "led"; e = dict(EM_LED); fm = lambda s: s.format(n=name, sect=sect, p=p, series="screens")
        paras = [fm(e["p1"]), fm(e["p2"]), fm(e["p3"])]; subject, pre = fm(e["subject"]), fm(e["pre"])
        cta, note, role, closing, optout, vw, ex = e["cta"], fm(e["note"]), e["role"], e["closing"], fm(e["optout"]), e["vw"], e["ex"]
    elif fid0.startswith("fv"):              # Foton Motor: AI films made for the Foton Tunland, EN + Chinese page
        kind = "foton"; e = dict(EM["en"])
        paras = [f"We are BIG DOGMA · AI STUDIO | MK. We made a set of short AI films for the Foton Tunland (city, river, mountain and work scenes, the V9, G7 and V7) and put them on a private page for {name}, in English and Chinese.",
                 "They are a concept made with AI, with no shoot. After a short brief we can make versions for your markets and dealers, landscape for screens and YouTube and vertical for Reels, TikTok and Douyin, with voice-over in English, Chinese or the local language.",
                 e["p3"].format(n=name, p=p, sect="", series="")]
        subject, pre = f"{name}: AI films for the Foton Tunland, made for you (concept)", f"Short AI films for the Foton Tunland, in English and Chinese. Private page, 2 minutes."
        cta, note, role, closing, optout, vw, ex = "Watch the films", f"A private page only for {name}: the films in English and Chinese, the offer and a PDF.", e["role"], e["closing"], e["optout"].format(n=name), e["vw"], None
        titles = {"foton_f1": films[0][1], "foton_f2": films[1][1]} if len(films) > 1 else titles
    elif fid0.startswith("cf_"):              # studio example films for the sector
        kind = "sector"; L = lang if lang in EM else "en"; e = dict(EM[L])
        fm = lambda s: s.format(n=name, sect=sect, p=p, series="")
        ang = next((ANGLE[k] for k, w in (("wine_tour", "wine tourism"), ("beverages_na", "non-alcoholic")) if w in sect), "")
        paras = [fm(e["p1"]), fm(e["p2"]) + (" " + ang if ang else ""), fm(e["p3"])]; subject, pre = fm(e["subject"]), fm(e["pre"])
        cta, note, role, closing, optout, vw, ex = e["cta"], fm(e["note"]), e["role"], e["closing"], fm(e["optout"]), e["vw"], e["ex"]
    else:                                     # two concept films made for the company
        kind = "concept"; t = TX[lang]
        paras = [t["p1"].format(n=name), t["p2"], re.sub(r"€[\d.,]+", p, t["p3"])]; subject, pre = t["subject"].format(n=name), t["pre"].format(n=name)
        cta, note, role, closing, optout, vw, ex = t["cta"], t["note"].format(n=name), t["role"], t["closing"], t["optout"].format(n=name), t["vw"], None
    items = []
    for img in pg["email_imgs"][:2]:
        fid = img[:-4]; typ = fid.rsplit("_", 1)[-1]
        meta = (f'{TYPES.get(lang, TYPES["en"]).get(typ, "AI")} · {ex}' if ex and fid.startswith("cf_") else CONCEPT.get(lang, CONCEPT["en"]))
        items.append(dict(title=titles.get(fid, name), meta=meta, img=f"{url}email/{img}", href=url + "#films"))
    content = dict(lang=lang, subject=subject, preheader=pre, greeting=(EM.get(lang) or TX[lang])["greeting"], paras=paras, films=items,
                   cta=dict(label=cta, href=url), note=note, sign=dict(name="Blagoj N.", role=role), closing=closing, optout=optout, video_word=vw)
    hl = lang if lang in ("en", "mk", "sr", "sq", "hr", "sl") else ("sr" if lang.startswith("sr") else "en"); hk = "concept" if kind in ("concept", "foton") else "sector"
    content["hero"] = dict(file=f"hero_{hk}_{hl}.gif", alt=f"BIG DOGMA · AI STUDIO | MK: {name}", href=url)
    content["headings"] = [dict(file=f"h_films_{hk}_{hl}.png", file_light=f"h_films_{hk}_{hl}_light.png", alt=films_word.get(hl, "Your films"), w=536)]
    h, txt, _ = M3.render(content, assets="hosted"); k = key(name)
    to = c.get("to") or "NOT FOUND"; cc = [x for x in [c.get("cc")] if x and x != to]
    open(f"{OUT}/{k}.html", "w", encoding="utf-8").write(h); open(f"{OUT}/{k}.txt", "w", encoding="utf-8").write(subject + "\n\n" + txt + "\n")
    rec = dict(key=k, name=name, lang=lang, kind=kind, to=to, cc=cc, subject=subject, page=url, zh=url + "zh.html" if pg.get("zh") else "",
               source=c.get("source", ""), country=c.get("country", ""), note=c.get("note", ""), pilot=p)
    json.dump(rec, open(f"{OUT}/{k}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); index.append(rec)
assert len({r['key'] for r in index}) == len(index), 'duplicate draft keys'
json.dump(index, open(f"{OUT}/index.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(len(index), "drafts;", Counter(r["kind"] for r in index), "; no address:", sum(r["to"] == "NOT FOUND" for r in index))
