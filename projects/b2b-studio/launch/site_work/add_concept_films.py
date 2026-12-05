#!/usr/bin/env python3
"""Add the showcase concept films to the live bigdogma.tech films grid (owner 2 Dec 2026: "proceed with it all").
The full site build (gen_site.py) needs the scratchpad build tree, which was lost, so this patches the live index.html and i18n.js:
a "Concept films" chip (data-f="con"), one card per film in #grid, BD_FILMS entries for the player, and the strings in all 8 languages
(site.js falls back to Macedonian, so every language needs the keys). Branded films carry "Concept film · not commissioned by <brand>".
  add_concept_films.py <index.html> <i18n.js> <films dir with con_<key>.mp4/.jpg> <out dir>
Owner 2 Dec: Quick, Dyness, Smokva and Ship in a Bottle were pulled as too childish; only the four below are published."""
import sys, os, re, json, hashlib
IDX, I18N, FD, OUT = sys.argv[1:5]
FILMS = [("riviera", "Riviera", "Drawn by Water"), ("clonakilty", "Clonakilty Distillery", "A Storm in a Glass"),
         ("eldrive", "Eldrive", "Rivers of Light"), ("swissarabian", "Swiss Arabian", "Scent You Can See")]
CAT = dict(mk="Концепт", en="Concept", sq="Koncept", sr="Koncept", hr="Koncept", sl="Koncept", bg="Концепция", zh="概念片")
CHIP = dict(mk="Концепт филмови", en="Concept films", sq="Filma koncept", sr="Koncept filmovi", hr="Konceptni filmovi", sl="Konceptni filmi", bg="Концептуални филми", zh="概念影片")
LINE = dict(mk="Концепт филм · не е нарачан од {b}", en="Concept film · not commissioned by {b}", sq="Film koncept · nuk është porositur nga {b}",
            sr="Koncept film · nije ga naručio {b}", hr="Konceptni film · nije ga naručio {b}", sl="Konceptni film · ni ga naročil {b}",
            bg="Концептуален филм · не е поръчан от {b}", zh="概念影片 · 非 {b} 委托制作")
ALT = dict(mk="Кадар од концепт филмот: {t}", en="Frame from the concept film: {t}", sq="Kuadër nga filmi koncept: {t}", sr="Kadar iz koncept filma: {t}",
           hr="Kadar iz konceptnog filma: {t}", sl="Kader iz konceptnega filma: {t}", bg="Кадър от концептуалния филм: {t}", zh="概念影片画面：{t}")
def v(p): return hashlib.sha1(open(p, "rb").read()).hexdigest()[:10]
def mmss(p):
    import subprocess
    s = int(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout))
    return f"{s // 60}:{s % 60:02d}"
h = open(IDX, encoding="utf-8").read(); assert 'data-f="con"' not in h, "already patched"
# strings
s = open(I18N, encoding="utf-8").read(); a = s.index("{"); D = json.loads(s[a:s.rindex("}") + 1])
for L in D:
    D[L]["cat.con"] = CAT[L]; D[L]["f.con"] = CHIP[L]
    for k, b, t in FILMS:
        title = f"{b} · {t}"; D[L][f"con_{k}.t"] = title; D[L][f"con_{k}.l"] = LINE[L].format(b=b); D[L][f"con_{k}.alt"] = ALT[L].format(t=title)
open(f"{OUT}/i18n.js", "w", encoding="utf-8").write(s[:a] + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + s[s.rindex("}") + 1:])
# chips: + concept chip, "all" count + 4
m = re.search(r'(<button type="button" class="chip" data-f="all" aria-pressed="true"><span data-i="f.all">[^<]*</span> <b>)(\d+)(</b></button>)', h)
h = h[:m.start()] + m.group(1) + str(int(m.group(2)) + len(FILMS)) + m.group(3) + h[m.end():]
tl = re.search(r'<button type="button" class="chip" data-f="tl"[^>]*>.*?</button>', h, re.S)
h = h[:tl.end()] + f'\n   <button type="button" class="chip" data-f="con" aria-pressed="false"><span data-i="f.con">{CHIP["mk"]}</span> <b>{len(FILMS)}</b></button>' + h[tl.end():]
# cards at the end of #grid
cards = []
for k, b, t in FILMS:
    fid = f"con_{k}"; mp4, jpg = f"{FD}/{fid}.mp4", f"{FD}/{fid}.jpg"; title = f"{b} · {t}"
    cards.append(f'''<li class="fc rv" data-cat="con"><a href="films/{fid}.mp4?v={v(mp4)}" data-film="{fid}">
<span class="im"><img src="films/{fid}.jpg?v={v(jpg)}" alt="{ALT["mk"].format(t=title)}" data-ia="alt:{fid}.alt" width="960" height="540" loading="lazy" decoding="async"><span class="ct" data-i="cat.con">{CAT["mk"]}</span><span class="pl" aria-hidden="true"></span><span class="du">{mmss(mp4)}</span></span>
<span class="tx"><span class="h3" data-i="{fid}.t">{title}</span><span class="ln" data-i="{fid}.l">{LINE["mk"].format(b=b)}</span></span><span class="sr" data-i="work.play">Пуштете го филмот</span></a></li>''')
g = h.index('<ul class="grid" id="grid">'); e = h.index("</ul>", g)
h = h[:e] + "\n".join(cards) + "\n" + h[e:]
# player list
m = re.search(r"window\.BD_FILMS=(\[.*?\]);", h, re.S); L = json.loads(m.group(1))
L += [{"id": f"con_{k}", "src": f"films/con_{k}.mp4?v={v(f'{FD}/con_{k}.mp4')}", "poster": f"films/con_{k}.jpg?v={v(f'{FD}/con_{k}.jpg')}", "sub": {}} for k, _, _ in FILMS]
h = h[:m.start(1)] + json.dumps(L, ensure_ascii=False) + h[m.end(1):]
open(f"{OUT}/{os.path.basename(IDX)}", "w", encoding="utf-8").write(h)   # same name as the page given: classic.html since the v3 go-live
print("patched", len(FILMS), "films")
