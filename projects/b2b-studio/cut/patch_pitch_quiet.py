# Live pitch pages: while a film is open, pause every other video, stop the background loops (hero_bg.js / hdr.js
# already pause while body.lb-open is set) and the in-view loops, so they stop downloading next to the film
# (owner 2026-11-28: films stopped playing). Idempotent; backs up each file as *.bak-quiet.
#   python3 patch_pitch_quiet.py <site root> [--dry-run|--undo]
import os, sys, glob, shutil

V = "202611281933"   # version tag of the fixed hero_bg.js / hdr.js on bigdogma.tech
REPS = [
    ("lt.textContent=t||'';lb.showModal();",
     "lt.textContent=t||'';lb.showModal();document.body.classList.add('lb-open');document.querySelectorAll('video').forEach(function(x){if(x!==lv&&!x.paused)x.pause()});document.dispatchEvent(new Event('visibilitychange'));"),
    ("lv.removeAttribute('src');lv.load()})",
     "lv.removeAttribute('src');lv.load();document.body.classList.remove('lb-open');document.dispatchEvent(new Event('visibilitychange'));window.dispatchEvent(new Event('bd-film-closed'))})"),
    ("if(e.isIntersecting){if(RM)return;if(!v.getAttribute('src'))v.src=v.dataset.src;",
     "if(e.isIntersecting){if(RM||document.body.classList.contains('lb-open'))return;if(!v.getAttribute('src'))v.src=v.dataset.src;"),
    ("$$('video[data-src]').forEach(function(v){io.observe(v)});",
     "$$('video[data-src]').forEach(function(v){io.observe(v)});window.addEventListener('bd-film-closed',function(){$$('video[data-src]').forEach(function(v){io.unobserve(v);io.observe(v)})});"),
    ('src="https://bigdogma.tech/logo_fx/hero_bg.js"', f'src="https://bigdogma.tech/logo_fx/hero_bg.js?v={V}"'),
    ('src="https://bigdogma.tech/logo_fx/hdr.js"', f'src="https://bigdogma.tech/logo_fx/hdr.js?v={V}"'),
]
MARK = "bd-film-closed"

def main():
    root = sys.argv[1]; dry = "--dry-run" in sys.argv; undo = "--undo" in sys.argv
    st = dict(patched=0, already=0, partial=0, restored=0, no_film=0)
    for f in sorted(glob.glob(f"{root}/*/index.html") + glob.glob(f"{root}/*/zh.html")):
        if undo:
            if os.path.exists(f + ".bak-quiet"): shutil.copy2(f + ".bak-quiet", f); st["restored"] += 1
            continue
        s = open(f, encoding="utf-8").read()
        if MARK in s: st["already"] += 1; continue
        if "lb.showModal()" not in s: st["no_film"] += 1; continue
        n = 0
        for a, b in REPS:
            if a in s: s = s.replace(a, b); n += 1
        if n < 4: st["partial"] += 1; print("partial", n, f)
        if dry: st["patched"] += 1; continue
        shutil.copy2(f, f + ".bak-quiet"); open(f, "w", encoding="utf-8").write(s); st["patched"] += 1
    print(st)

if __name__ == "__main__":
    main()
