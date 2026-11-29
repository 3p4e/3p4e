# Croatian + Bulgarian offer texts (owner: hr and bg had no catalogue text). Translates every English catalogue string once
# and stores {english: {hr, bg}} in langs_extra.json; catalog.build() maps the English structure through it. Re-run after adding strings.
#   OPENAI_API_KEY=... python3 make_langs_extra.py
import os, re, json, requests
import catalog as C
HERE = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(HERE, "langs_extra.json")
S = set()
def walk(o):
    if isinstance(o, str): S.add(o)
    elif isinstance(o, dict): [walk(v) for v in o.values()]
    elif isinstance(o, list): [walk(v) for v in o]
walk(C.build_core()["langs"]["en"])
done = json.load(open(F, encoding="utf-8")) if os.path.exists(F) else {}
todo = sorted(s for s in S if s not in done)
NAME = {"hr": "Croatian", "bg": "Bulgarian"}
def chunk(a, n):
    for i in range(0, len(a), n): yield a[i:i + n]
def sig(t): return sorted(re.findall(r"[€\d]+[\d.,]*|\{\w+\}|\([^)]*%[^)]*\)|9:16|16:9|1:1|4:5|EUR|PDF|AI|SQUIRE|HERALD|KNIGHT|BARON|COUNT|DUKE|PRINCE|KING|EMPEROR|BIG DOGMA", t))
for ch in chunk(todo, 45):
    out = {}
    for lg in ("hr", "bg"):
        for attempt in range(4):
            r = requests.post("https://api.openai.com/v1/chat/completions", headers={"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]}, timeout=180, json={
                "model": "gpt-5.4-mini", "response_format": {"type": "json_object"}, "messages": [{"role": "user", "content":
                  f"Translate these English UI / offer-document strings of an AI video studio into {NAME[lg]} (professional, natural, concise). Keep numbers, € amounts, percentages, placeholders like {{n}}, and ratios (9:16) exactly; keep rank names (SQUIRE, HERALD, ...) and the brand 'BIG DOGMA · AI STUDIO | MK' in Latin letters unchanged. "
                  f"Return JSON {{\"t\": [{len(ch)} strings, same order]}}.\n" + json.dumps(ch, ensure_ascii=False)}]})
            try:
                t = json.loads(r.json()["choices"][0]["message"]["content"])["t"]
                if len(t) == len(ch) and all(sig(a) == sig(b) for a, b in zip(ch, t)): out[lg] = t; break
                bad = [(a, b) for a, b in zip(ch, t) if sig(a) != sig(b)] if len(t) == len(ch) else "len"
                print("retry", lg, attempt, str(bad)[:200])
            except Exception as e: print("retry", lg, attempt, str(e)[:100])
        else: raise SystemExit("failed " + lg)
    for i, s in enumerate(ch): done[s] = {"hr": out["hr"][i], "bg": out["bg"][i]}
    json.dump(done, open(F, "w", encoding="utf-8"), ensure_ascii=False, indent=0); print("translated", len(done), "/", len(S), flush=True)
FIX = {"hr": [("dostavljene key-frame slike", "isporučene slike ključnih kadrova"), ("dodatna key-framea", "dodatna ključna kadra"), ("odobrenja key-framea", "odobrenja ključnih kadrova"), ("key-frame", "ključni kadar"),
              ("Heroj / prodajni", "Glavni / prodajni"), ("Hero film", "Glavni film"), ("Founder", "osnivač")],
       "bg": [("Херо / продажбен", "Главен / продажен"), ("Херо филм", "Главен филм"), ("ключови кадъра, доставени", "доставени ключови кадри"), ("key-frame", "ключови кадри"), (" loop ", " цикъл "), ("outdoor", "външна реклама"),
              ("online AI video studio", "онлайн AI видео студио"), ("онлайн AI video studio", "онлайн AI видео студио"), ("Founder", "основател")]}
for v in done.values():
    for lg, fx in FIX.items():
        for a, b in fx: v[lg] = v[lg].replace(a, b)
json.dump(done, open(F, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("ok", len(done))
