#!/usr/bin/env python3
"""5-day follow-up drafts (owner 2026-11-30). Reads the sent first-contact drafts (index.json + <key>.html/.txt), writes a short
follow-up per company in its own language and in the same design: subject "Re: <original subject>", the same private page and film
tiles, a pilot line and a polite way out. Nothing is sent here; send only after owner approval (send_drafts.py on the new dir).
  make_followups.py <sent drafts dir> <out dir> [--skip k1,k2] [--fix key=to[|cc1,cc2]]"""
import sys, os, re, json, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bd_email as M, bd_email_v2 as M2
V2 = "--design" in sys.argv and sys.argv[sys.argv.index("--design") + 1] == "v2"
SRC, OUT = sys.argv[1], sys.argv[2]; a = sys.argv[3:]
opt = lambda k: a[a.index(k) + 1] if k in a else ""
SKIP = set(filter(None, opt("--skip").split(","))); FIX = {}
for f in filter(None, opt("--fix").split(";")):
    k, v = f.split("="); to, _, cc = v.partition("|"); FIX[k] = (to, [c for c in cc.split(",") if c])
T = {
 "en": dict(pre="Short follow-up: the private page for {n} is still online.",
            p1="A short follow-up to my message from last week, in case it got lost: the private page we made for {n} is still online: {topic}.",
            p2="If the direction is interesting, one reply is enough. From your own photos or renders we make a first pilot film in 7–10 days, from {p}, and nothing is published without your written approval.",
            p3="If this is not relevant for {n} right now, a short reply is enough and we will not write again. If someone else looks after marketing, I would be grateful if you could forward this message."),
 "mk": dict(pre="Кратко потсетување: приватната страница за {n} е сè уште достапна.",
            p1="Кратко потсетување на мојата порака од минатата недела, во случај да се загубила: приватната страница што ја направивме за {n} е сè уште достапна: {topic}.",
            p2="Ако насоката ви е интересна, доволен е еден одговор. Од ваши фотографии или рендери правиме прв пилот-филм за 7–10 дена, од {p}, а ништо не се објавува без ваше писмено одобрение.",
            p3="Ако ова не е релевантно за {n} во моментов, доволен е краток одговор и нема повторно да ви пишеме. Ако со маркетингот се занимава некој друг, ќе ви бидам благодарен ако ја проследите оваа порака."),
 "sr": dict(pre="Kratak podsetnik: privatna stranica za {n} je i dalje dostupna.",
            p1="Kratak podsetnik na moju poruku od prošle nedelje, za slučaj da se izgubila: privatna stranica koju smo napravili za {n} je i dalje dostupna: {topic}.",
            p2="Ako vam je pravac zanimljiv, dovoljan je jedan odgovor. Od vaših fotografija ili rendera pravimo prvi pilot-film za 7–10 dana, od {p}, a ništa se ne objavljuje bez vašeg pisanog odobrenja.",
            p3="Ako ovo trenutno nije relevantno za {n}, dovoljan je kratak odgovor i nećemo vam ponovo pisati. Ako se marketingom bavi neko drugi, bio bih vam zahvalan da prosledite ovu poruku."),
 "sq": dict(pre="Kujtesë e shkurtër: faqja private për {n} është ende e disponueshme.",
            p1="Një kujtesë e shkurtër për mesazhin tim të javës së kaluar, në rast se ka humbur: faqja private që përgatitëm për {n} është ende e disponueshme: {topic}.",
            p2="Nëse drejtimi ju intereson, mjafton një përgjigje. Nga fotot ose render-at tuaja krijojmë një film të parë pilot për 7–10 ditë, nga {p}, dhe asgjë nuk publikohet pa miratimin tuaj me shkrim.",
            p3="Nëse kjo nuk është me interes për {n} tani, mjafton një përgjigje e shkurtër dhe nuk do t'ju shkruajmë më. Nëse marketingun e ndjek dikush tjetër, do t'ju isha mirënjohës nëse ia përcillni këtë mesazh."),
}
V2T = {
 "en": dict(eyebrow="FOLLOW-UP", headline="Your films are still waiting.", ps="P.S.", alt="Private page for {n}: play the films",
            facts=[("from {p}", "pilot film"), ("7–10 days", "to your first film"), ("2 min", "to watch the page")]),
 "mk": dict(eyebrow="ПОТСЕТУВАЊЕ", headline="Вашите филмови сè уште чекаат.", ps="П.С.", alt="Приватна страница за {n}: пуштете ги филмовите",
            facts=[("од {p}", "пилот-филм"), ("7–10 дена", "до првиот филм"), ("2 мин", "за преглед на страницата")]),
 "sr": dict(eyebrow="PODSETNIK", headline="Vaši filmovi i dalje čekaju.", ps="P.S.", alt="Privatna stranica za {n}: pustite filmove",
            facts=[("od {p}", "pilot-film"), ("7–10 dana", "do prvog filma"), ("2 min", "za pregled stranice")]),
 "sq": dict(eyebrow="KUJTESË", headline="Filmat tuaj ende ju presin.", ps="P.S.", alt="Faqe private për {n}: shikoni filmat",
            facts=[("nga {p}", "film pilot"), ("7–10 ditë", "deri te filmi i parë"), ("2 min", "për të parë faqen")]),
}
X = json.load(open(f"{SRC}/index.json")); os.makedirs(OUT, exist_ok=True); rows = []
TILE = re.compile(r'<img src="([^"]+/email/([a-z0-9_]+)\.jpg)"[^>]*></a><p class="xfg"[^>]*>([^<]*)</p><p class="xmu"[^>]*>([^<]*)</p>')
for r in X:
    k = r["key"]
    if k in SKIP: continue
    h = open(f"{SRC}/{k}.html", encoding="utf-8").read(); t = open(f"{SRC}/{k}.txt", encoding="utf-8").read()
    L = t.split("\n"); body = L[2:]
    greeting = next(x for x in body if x.strip())
    cta_line = next(x for x in body if x.rstrip().endswith(r["page"]) and ": " in x); cta = cta_line.rsplit(": ", 1)[0]
    i = body.index("BIG DOGMA · AI STUDIO | MK"); closing, name, role = body[i - 3], body[i - 2], body[i - 1]
    optout = [x for x in body if x.strip()][-1]
    n = r["name"]; topic = re.sub(r"\s*\([^)]*\)\s*$", "", r["subject"].split(": ", 1)[1]).strip()
    if topic and topic[0].isupper() and not topic.startswith(("AI", "BYD", "TANK")) and r["lang"] in ("en", "sr", "sq"): topic = topic[0].lower() + topic[1:]
    tx = T[r["lang"]]; fm = lambda s: s.format(n=n, p=r["pilot"], topic=topic)
    films = [dict(img=H.unescape(m.group(1)), title=H.unescape(m.group(3)), meta=H.unescape(m.group(4)), href=r["page"] + "#films") for m in TILE.finditer(h)][:2]
    to, cc = FIX.get(k, (r["to"], r["cc"]))
    c = dict(lang=r["lang"], subject="Re: " + r["subject"], preheader=fm(tx["pre"]), greeting=greeting, paras=[fm(tx["p1"]), fm(tx["p2"]), fm(tx["p3"])],
             films=films, cta=dict(label=cta, href=r["page"]), note=None, sign=dict(name=name, role=role), closing=closing, optout=optout,
             video_word={"mk": "видео"}.get(r["lang"], "video"))
    if V2:
        v = V2T[r["lang"]]
        c.update(eyebrow=v["eyebrow"], headline=v["headline"], hero=dict(img=r["page"] + "email/fu_hero.jpg", alt=v["alt"].format(n=n)),
                 paras=[fm(tx["p1"]), fm(tx["p2"])], ps=v["ps"] + " " + fm(tx["p3"]), facts=[(a.format(p=r["pilot"]), b) for a, b in v["facts"]])
        html, text = M2.render(c)
    else: html, text = M.render(c)
    open(f"{OUT}/{k}.html", "w", encoding="utf-8").write(html); open(f"{OUT}/{k}.txt", "w", encoding="utf-8").write(c["subject"] + "\n\n" + text + "\n")
    rows.append(dict(r, subject=c["subject"], to=to, cc=cc, wave="followup1"))
json.dump(rows, open(f"{OUT}/index.json", "w"), ensure_ascii=False, indent=1)
print(len(rows), "follow-up drafts in", OUT, "| skipped", sorted(SKIP))
