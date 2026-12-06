#!/usr/bin/env python3
"""Retire every film graded F with a confirmed severity-2+ defect (owner 6 Dec 2026 12:05: "retire all severity 2 now"), on the pitch pages.
Targets from sev2_targets.json (sev2_targets.py) plus the gallery films taken off bigdogma.tech earlier (backup_qa_hide_20261206/ids.txt):
  - pitch films (files in the page folder): only where the page's file is the exact content the QA flagged (md5); card / 9:16 row item,
    9:16 alternative (data-v/data-vp) and playlist entries go; a "<n> films" heading over the grid goes down
  - studio films linked from bigdogma.tech ("More AI films from your industry"): the card, 9:16 alternative and playlist entries go
  - hero banner loops (hero.mp4, flagged content only): the loop stops and the banner shows its still poster (hero.jpg)
  - a section whose film grid / 9:16 row is left empty is removed whole (owner 12:20: "hide the empty section", 23 company pages)
Video files stay. Backup of every changed page in /opt/bd_work/backup_qa_retire_sev2_20261206/<id>/index.html.
  retire_sev2.py [--dry] [--targets <json> --backup <dir>]   (12:40: the same for the low-score F films, lowf_targets.json)"""
import glob, hashlib, json, os, re, shutil, sys
def arg(k, d): return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
DRY = "--dry" in sys.argv; SITE = "/opt/stacks/ai-studio-pitch/site"; BK = arg("--backup", "/opt/bd_work/backup_qa_retire_sev2_20261206")
T = json.load(open(arg("--targets", "/opt/bd_work/vqa/sev2_targets.json")))
PITCH = {k: set(v) for k, v in T["pitch"].items()}
STUDIO = set(T["studio"]) | {s[0] for s in T["skip"] if s[0].startswith("showreel_macedonian")}
if "--targets" not in sys.argv: STUDIO |= set(open("/opt/bd_work/backup_qa_hide_20261206/ids.txt").read().split())
HERO = {e["md5"] for e in T["excerpt"] if os.path.basename(e["path"]) == "hero.mp4"}
_md5 = {}
def md5(p):
    k = os.stat(p).st_ino
    if k not in _md5: _md5[k] = hashlib.md5(open(p, "rb").read()).hexdigest()
    return _md5[k]
def drop_li(h, i):
    a = h.rfind("<li", 0, i); e = h.find("</li>", i); return h[:a] + h[e + 5:], h[a:h.find(">", a) + 1]
def drop_empty_sections(h):
    n = 0
    while True:
        hit = None
        for m in re.finditer(r'<ul class="(?:grid|vrow)"[^>]*>(.*?)</ul>', h, re.S):
            if "<li" not in m.group(1): hit = m; break
        if not hit: return h, n
        a = h.rfind("<section", 0, hit.start()); e = h.find("</section>", hit.end())
        if a < 0 or e < 0 or h.rfind("</section>", a, hit.start()) >= 0: return h, n   # not inside one section: leave it
        h = h[:a] + h[e + len("</section>"):]; n += 1
def retire(h, url):
    """remove every item that plays `url`, its use as a 9:16 alternative and in playlists; returns (h, grid cards removed, items)"""
    grid = items = 0
    while True:
        m = re.search(r'(href|data-play|data-src)="' + re.escape(url) + r'"', h)
        if not m: break
        h, tag = drop_li(h, m.start()); items += 1; grid += 'class="fc"' in tag
    jpg = url[:-4] + ".jpg"
    h = re.sub(r'\s+data-v="' + re.escape(url) + r'"', "", h); h = re.sub(r'\s+data-vp="' + re.escape(jpg) + r'"', "", h)
    for pat in (f'"{url}", ', f', "{url}"', f'"{url}",', f'"{url}"'): h = h.replace(pat, "")
    return h, grid, items
st = {"sections": 0, "pages": 0, "pitch_items": 0, "studio_items": 0, "heroes": 0, "empty_fg": [], "left": []}
for idx in sorted(glob.glob(f"{SITE}/*/index.html")):
    d = os.path.dirname(idx); h0 = h = open(idx, encoding="utf-8").read(); fg_removed = 0
    for f in PITCH:
        mp4 = f + ".mp4"
        if f'"{mp4}"' not in h or not os.path.exists(f"{d}/{mp4}") or md5(f"{d}/{mp4}") not in PITCH[f]: continue
        h, g, n = retire(h, mp4); fg_removed += g; st["pitch_items"] += n
        if f'"{mp4}"' in h: st["left"].append((idx, mp4))
    for f in STUDIO:
        url = f"https://bigdogma.tech/films/{f}.mp4"
        if url in h:
            h, g, n = retire(h, url); st["studio_items"] += n
            if url in h: st["left"].append((idx, url))
    if os.path.exists(f"{d}/hero.mp4") and 'src="hero.mp4"' in h and md5(f"{d}/hero.mp4") in HERO:
        h2 = re.sub(r'<video[^>]*poster="hero\.jpg"[^>]*>\s*<source src="hero\.mp4"[^>]*>\s*</video>', '<video muted playsinline poster="hero.jpg"></video>', h)
        if h2 != h: st["heroes"] += 1; h = h2
        else: st["left"].append((idx, "hero markup"))
    if fg_removed:
        h = re.sub(r'(<h2 class="sh rv">)(\d+)( films\b)', lambda m: m.group(1) + str(max(0, int(m.group(2)) - fg_removed)) + m.group(3), h, count=1)
        g = re.search(r'<ul class="grid" id="fg">(.*?)</ul>', h, re.S)
        if g and "<li" not in g.group(1): st["empty_fg"].append(os.path.basename(d))
    h, ns = drop_empty_sections(h); st["sections"] += ns
    if h != h0:
        st["pages"] += 1
        if not DRY:
            b = f"{BK}/{os.path.basename(d)}"; os.makedirs(b, exist_ok=True)
            if not os.path.exists(f"{b}/index.html"): shutil.copy2(idx, f"{b}/index.html")
            open(idx + ".new", "w", encoding="utf-8").write(h); os.replace(idx + ".new", idx)
print(f"pages changed {st['pages']}, pitch items {st['pitch_items']}, studio-film items {st['studio_items']}, hero loops stopped {st['heroes']}")
print("pages whose own film grid emptied:", len(st["empty_fg"]), "; empty sections removed:", st["sections"])
print("still referenced:", st["left"][:10] or "none"); print("DRY RUN" if DRY else "DONE")
