#!/usr/bin/env python3
"""Apply the video-QA trims (owner 6 Dec 2026: "fix the worst now"): every film whose report entry has a trim plan
({"drop_shots": [...], "new_dur": s}) is rebuilt without those shots by trim.py, from the shot cores the QA pass measured
(res/<vid>.json "shots"[k]["core"]). Runs on Mumbai.
  - backup of every replaced file in /opt/bd_work/backup_qa_trims_20261206/<path>
  - the trimmed film replaces EVERY copy of the same file (hard links shared by several pitch pages / the site), except the Slop Hunt
    copies (films/hunt/), which keep the original: the new file gets a new inode, the old inode stays with the hunt
  - kept shots that follow each other stay as they were (own crossfades); cuts only next to a dropped shot, one 0.4 s crossfade
  - the new duration must match the expected one within 0.3 s, else the film is left as it is
  - prints the replaced .mp4 paths (for the HLS rebuild) to trims_done.txt
  apply_trims.py [--only id,id] [--dry]"""
import json, os, shutil, subprocess, sys
sys.path.insert(0, "/opt/bd_work/vqa"); import trim as T
W = "/opt/bd_work/vqa"; BK = "/opt/bd_work/backup_qa_trims_20261206"; ROOTS = ["/opt/stacks/bigdogma-site/site", "/opt/stacks/ai-studio-pitch/site"]
ONLY = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None; DRY = "--dry" in sys.argv
R = json.load(open(f"{W}/report.json")); M = {m["vid"]: m for m in json.load(open(f"{W}/meta.json")).values()}
def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
def same_file(p):
    st = os.stat(p); out = []
    for root in ROOTS:
        r = subprocess.run(["find", root, "-xdev", "-name", "*.mp4", "-samefile", p], capture_output=True, text=True).stdout.split()
        out += [x for x in r if "/films/hunt/" not in x]
    return sorted(set(out)), st.st_nlink
done = []
for r in R:
    if not r.get("trim") or (ONLY and r["id"] not in ONLY): continue
    src = M[r["vid"]]["path"]; res = json.load(open(f"{W}/res/{r['vid']}.json"))
    sh = sorted(res["shots"], key=lambda s: s["k"]); drop = set(r["trim"]["drop_shots"]); cores = sh
    # runs of consecutive kept shots stay exactly as in the original (their own crossfades included); a cut is made only next to a
    # dropped shot, at that shot's core edge, and the runs are joined with one short crossfade (trim.py)
    runs, cur = [], None
    for i, x in enumerate(sh):
        if x["k"] in drop:
            if cur: runs.append(cur); cur = None
            continue
        core = x.get("core") or (x["s"], x["e"]); prev_dropped = i > 0 and sh[i - 1]["k"] in drop; next_dropped = i + 1 < len(sh) and sh[i + 1]["k"] in drop
        a = core[0] if (prev_dropped or i == 0) else x["s"]; b = core[1] if next_dropped else x["e"]
        if i == 0: a = x["s"]
        cur = [cur[0], b] if cur else [a, b]
    if cur: runs.append(cur)
    xf = 0.4; expect = sum(b - a for a, b in runs) - xf * (len(runs) - 1)
    if os.path.exists(BK + src): print(f"{r['id']}: already trimmed (backup exists), skipped"); continue
    paths, nl = same_file(src)
    print(f"{r['id']}: drop {sorted(drop)} of {len(sh)} shots -> runs {[(round(a, 2), round(b, 2)) for a, b in runs]}, expect {expect:.2f} s (QA plan {r['trim']['new_dur']}), {len(paths)} page copies (links {nl})", flush=True)
    if DRY: continue
    tmp = src + ".trim.mp4"
    try: got = T.build(src, tmp, [tuple(x) for x in runs], set(), xf)
    except Exception as e: print("   FAIL", repr(e)[:200]); continue
    d = dur(tmp)
    if abs(d - expect) > 0.3 or d < 0.7 * r["trim"]["new_dur"]: print(f"   SKIP duration {d:.2f} vs expected {expect:.2f}"); os.remove(tmp); continue
    for p in paths:
        b = BK + p; os.makedirs(os.path.dirname(b), exist_ok=True)
        if not os.path.exists(b): shutil.copy2(p, b)
        os.link(tmp, p + ".new"); os.replace(p + ".new", p); done.append(p)
    os.remove(tmp); print(f"   OK {d:.2f} s -> {len(paths)} copies", flush=True)
open(f"{W}/trims_done.txt", "a").write("\n".join(done) + ("\n" if done else ""))
print("TRIMS_DONE", len(done), "files")
