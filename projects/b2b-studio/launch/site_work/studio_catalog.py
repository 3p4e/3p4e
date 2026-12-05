#!/usr/bin/env python3
"""Studio film catalogue for the pitch pages (owner, 5 Dec 2026: "in the deployed pitch pages ... offer the sector videos gallery and the
rest of the videos on the bigdogma.tech webpage"). Reads the live studio page (index.html + i18n.js + films/added.json) and writes
one small JSON per language into the pitch site (<pitch site>/_bdstudio/catalog_<lang>.json), read by _bdstudio/more.js on every pitch page.
Runs on the server from cron (every 15 min, after films_added.py), so a film added to bigdogma.tech shows up on all pitch pages by itself.
Films listed in the QA exclusion file (/opt/bd_work/vqa/exclude.json: {"ids": [...]}) are left out (slop found by the video QA).
  studio_catalog.py <studio site dir> <pitch site dir>"""
import sys, os, re, json
LANGS = ["en", "mk", "sr", "sq", "hr", "sl", "bg", "zh"]
EXCL = "/opt/bd_work/vqa/exclude.json"
# sector film key (sec_<key>, page-only sector keys, brand/concept prefixes) -> studio industry categories (#cgrid data-c)
SEC2CAT = {
    "agri": ["agro"], "bank": ["banking"], "chocolate": ["food"], "clinic": ["health"], "coffee": ["horeca", "beverages"],
    "cosmetics": ["beauty"], "ebike": ["energy", "automotive"], "education": ["education"], "fashion": ["textile"],
    "furniture": ["furniture", "interior_design"], "gear": ["fitness", "tourism"], "heatpump": ["energy", "construction"],
    "industrial": ["industry_showreel", "steel_cement"], "it": ["it", "telecom"], "jewellery": ["retail", "beauty"],
    "logistics": ["logistics"], "origin": ["food", "agro"], "outdoor": ["landscaping", "furniture"], "packaging": ["product_launch", "food"],
    "paint": ["construction", "interior_design"], "pet": ["food", "retail"], "spa": ["tourism", "beauty"], "tech": ["it", "product_launch"],
    "tiles": ["construction", "interior_design"], "water": ["beverages"], "resort": ["tourism", "real_estate"], "coastal": ["tourism", "real_estate"],
    "residential": ["real_estate", "developer"], "whisky": ["beverages", "wine"], "wine": ["wine", "beverages"], "yacht": ["tourism", "product_launch"],
    "ev": ["automotive", "energy"], "auto": ["automotive"], "perfume": ["beauty"], "battery": ["energy", "solar"], "solar": ["solar", "energy"],
    "insurance": ["insurance"], "hotels": ["tourism"], "hotel": ["tourism"],
    # brand / concept / older prospect films on pitch pages
    "domes": ["tourism"], "pearl": ["tourism", "product_launch"], "numarine": ["tourism", "product_launch"], "fairline": ["tourism"],
    "fountainepajot": ["tourism"], "galeon": ["tourism"], "absolute": ["tourism"], "gulfcraft": ["tourism"], "amrut": ["beverages"],
    "carpathian": ["beverages"], "nishane": ["beauty"], "swissarabian": ["beauty"], "zunder": ["energy", "automotive"], "evn": ["energy"],
    "chargego": ["energy", "automotive"], "eldrive": ["energy", "automotive"], "maktur": ["tourism"], "atara": ["real_estate", "developer"],
    "omniyat": ["real_estate", "developer"], "andermatt": ["real_estate", "tourism"], "lanserhof": ["health", "tourism"],
    "mammotion": ["product_launch", "landscaping"], "dongfeng": ["automotive"], "dyness": ["energy", "solar"], "flexled": ["oled"],
    "led": ["oled"], "onedrop": ["beverages", "food"], "quick": ["product_launch"], "riviera": ["tourism", "real_estate"],
    "clonakilty": ["food"], "smokva": ["food"], "alkaloid": ["pharma", "recruitment"], "bw": ["real_estate"], "concord": ["real_estate"],
    "gener2": ["construction"], "millennium": ["it"], "nelt": ["logistics"], "replek": ["pharma"], "speeex": ["recruitment"],
    "viva": ["retail"], "zito": ["retail", "food"],
    "cn": ["automotive"], "autonesi": ["automotive"], "foton": ["automotive"], "fv01": ["automotive"], "archi": ["construction", "interior_design"],
    "balfin": ["real_estate", "developer"], "bingo": ["retail"], "celebic": ["real_estate", "developer"], "drugitir": ["construction", "road"],
    "galens": ["pharma"], "makpetrol": ["energy"], "marigona": ["real_estate", "developer"], "telekom": ["telecom"], "tinex": ["retail"],
    "vincinni": ["food"], "vitaminka": ["food"], "alliance": ["insurance"],
}


def cats_for(fid):
    """Industry categories of a film id as it appears on a page or the studio site."""
    m = re.match(r"^cf_(.+)_\d+_[a-z]+$", fid)
    if m: return [m.group(1)]
    if fid == "showreel_macedonian_industry": return ["industry_showreel"]
    m = re.match(r"^(?:sector|timelapse)_(.+)$", fid)
    if m: return [m.group(1)]
    k = re.sub(r"^(?:sec|con)_", "", fid)
    k = re.sub(r"(2|_[a-k])$", "", k)
    if k in SEC2CAT: return SEC2CAT[k]
    return SEC2CAT.get(k.split("_")[0], [])


def main():
    S, P = sys.argv[1:3]
    h = open(f"{S}/classic.html" if os.path.exists(f"{S}/classic.html") else f"{S}/index.html", encoding="utf-8").read()   # classic.html is the studio page since the v3 go-live
    s = open(f"{S}/i18n.js", encoding="utf-8").read(); D = json.loads(s[s.index("{"):s.rindex("}") + 1])
    A = json.load(open(f"{S}/films/added.json")) if os.path.exists(f"{S}/films/added.json") else {}
    X = set(json.load(open(EXCL)).get("ids", [])) if os.path.exists(EXCL) else set()
    films = {}
    # (#grid: data-cat sec|tl|con, #cgrid: data-c industry). cgrid category wins for a film in both.
    for m in re.finditer(r'<li class="fc[^"]*" data-(cat|c)="([a-z_]+)"><a href="(films/[^"]+)" data-film="([^"]+)">(.*?)</a></li>', h, re.S):
        kind, cat, href, fid, body = m.groups()
        if cat == "bd" or fid in X: continue
        img = re.search(r'<img src="([^"]+)"', body); ty = re.search(r'<span class="ct" data-i="([^"]+)"', body); du = re.search(r'<span class="du">([^<]+)', body)
        f = films.get(fid) or {"id": fid, "src": "https://bigdogma.tech/" + href, "p": "https://bigdogma.tech/" + img.group(1) if img else "",
                               "ty": ty.group(1) if ty else "", "du": du.group(1) if du else "", "at": A.get(fid, "9999"), "c": []}
        c = cat if kind == "c" else None
        if c and c not in f["c"]: f["c"].insert(0, c)
        for x in cats_for(fid):
            if x not in f["c"]: f["c"].append(x)
        if kind == "cat": f["g"] = cat      # sec / tl / con group on the studio page
        films[fid] = f
    L = sorted(films.values(), key=lambda f: f["at"], reverse=True)   # newest first
    labels = {}
    for c in sorted({c for f in L for c in f["c"]} | {"sec", "tl", "con"}): labels[c] = c
    os.makedirs(f"{P}/_bdstudio", exist_ok=True)
    for lg in LANGS:
        d = D.get(lg) or D["en"]; e = D["en"]
        tr = lambda k: d.get(k) or e.get(k) or ""
        cats = {}
        for f in L:
            for c in f["c"][:1] or [f.get("g", "sec")]:
                cats.setdefault(c, 0); cats[c] += 1
        out = {"cats": [{"k": c, "t": tr("cc." + c) or tr("cat." + c) or c.replace("_", " ").title(), "n": n}
                        for c, n in sorted(cats.items(), key=lambda x: (tr("cc." + x[0]) or x[0]).lower())],
               "films": [{"id": f["id"], "src": f["src"], "p": f["p"], "t": tr(f["id"] + ".t"), "l": tr(f["id"] + ".l"), "ty": tr(f["ty"]),
                          "du": f["du"], "c": f["c"] or [f.get("g", "sec")]} for f in L]}
        tmp = f"{P}/_bdstudio/catalog_{lg}.json.tmp"
        json.dump(out, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); os.chmod(tmp, 0o644)
        os.replace(tmp, f"{P}/_bdstudio/catalog_{lg}.json")
    print("catalog", len(L), "films,", len(X), "excluded")


if __name__ == "__main__":
    main()
