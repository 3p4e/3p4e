#!/usr/bin/env python3
"""Pitch pages + email drafts for the 20 branded-film companies (40 films made from each company's official product photos).
Copy in branded_pitch.json; same engine and helpers as build_dongfeng.py (cut/new_pitches.py -> pitch_v3).
  PITCH_FIN=<dir with <film>_16x9.mp4 and <film>_9x16.mp4> python3 build_branded.py [company ...]
Pages go to /dev/shm/pub/<token>/, emails to <scratchpad>/email_new/. Recipients stay in the private contacts file; nothing is sent here."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_dongfeng as B
N = B.N
# posters + email thumbnails: 7 s (shot 2, the product) for most films; overrides chosen by eye from 4/7 s frame sheets of all 40 cuts
os.environ["POSTER_SS"] = "7"
os.environ["POSTER_AT"] = json.dumps({"pearl_b": 4, "numarine_b": 4, "numarine_c": 4, "atara_b": 2})
C = json.load(open(f"{HERE}/branded_pitch.json", encoding="utf-8"))["companies"]
for k, c in C.items():
    B.FILM.update({fid: {f"t_{c['lang']}": t, f"l_{c['lang']}": l} for fid, t, l in c["films"]})

# page copy: the Dongfeng UI with product wording instead of car-model wording
PTS = {"en": ["Concept films made only for you", "16:9 for screens and the web, 9:16 for social", "The offer as a PDF"],
       "mk": ["Концепт-филмови направени само за вас", "16:9 за екрани и веб, 9:16 за мрежи", "Понудата како PDF"]}
LEAD = {"en": "BIG DOGMA · AI STUDIO | MK. Concept films made with AI from your official photos, without a shoot.",
        "mk": "BIG DOGMA · AI STUDIO | MK. Концепт-филмови направени со AI од вашите официјални фотографии, без снимање."}
for lang in ("en", "mk"): B.UI[lang] = dict(B.UI[lang], pts=PTS[lang], lead=LEAD[lang])
BASE = {l: dict(B.UI[l]) for l in ("en", "mk")}
ONE = {"en": "A film for {c}", "mk": "Филм за {c}"}   # "1 films" would read wrong on the one-film pages
SUBJ = {"en": "{n}: {k} short AI film{s} made only for you (concept)", "mk": "{n}: {k} кратки AI филма направени само за вас (концепт)"}
WORD = {"en": {1: "one", 3: "three"}, "mk": {1: "еден", 3: "три"}}
PRE = {"en": "Short AI films made only for {n}, with no shoot. Private page, 2 minutes.", "mk": "Кратки AI филмови направени само за {n}, без снимање. Приватна страница, 2 минути."}
NOTE = {"en": "A private page only for {n}: the film{s} in 16:9 and 9:16 and the offer as a PDF.", "mk": "Приватна страница само за {n}: филмовите во 16:9 и 9:16 и понудата како PDF."}
OPT = {"en": "This message was sent only to {n}. If you do not want more messages from us, reply with “no, thank you” and we will not write again.",
       "mk": "Оваа порака е испратена само до {n}. Ако не сакате повеќе пораки од нас, одговорете со „не, благодарам“ и нема повеќе да ви пишуваме."}
P3 = {"en": "Nothing here is published as your advertising and nothing will be without your written approval. If you like the direction, we would be glad to show you in 15 minutes what the same looks like with your real material. A pilot film starts from {p}.",
      "mk": "Ништо од ова не е објавено како ваша реклама и нема да биде без ваша писмена согласност. Ако ви се допаѓа насоката, со задоволство за 15 минути ќе ви покажеме како изгледа истото со вашиот вистински материјал. Пилот филм чини од {p}."}
PILOT = {"en": "€900", "mk": "600 €"}

def build(key):
    c = C[key]; lang = c["lang"]; films = [f[0] for f in c["films"]]; n = len(films); s = "" if n == 1 else "s"
    B.UI[lang] = dict(BASE[lang], **({"f_h": ONE[lang]} if n == 1 else {}))
    B.stage(films)
    B.register(key, lang, c["name"], films, SUBJ[lang].format(n=c["name"], k=WORD[lang].get(n, n), s=s),
               [c["p1"], c["p2"], P3[lang].format(p=PILOT[lang])], OPT[lang].format(n=c["name"]), c["accent"], c["tags"], None,
               pre=PRE[lang].format(n=c["name"]), note=NOTE[lang].format(n=c["name"], s=s))
    N.CO[key]["cats"] = c["cats"]
    if n == 1: N.CO[key]["cta"] = {"en": "Watch the film", "mk": "Погледнете го филмот"}[lang]
    B.durations(key, films); N.main(key); B.pdf(key); B.hero(key, films[0])

if __name__ == "__main__":
    for k in sys.argv[1:] or list(C): build(k)
