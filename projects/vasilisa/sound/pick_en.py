#!/usr/bin/env python3
"""Choose and prepare the English VoxCPM2 takes.  pick_en.py RAW_DIR OUT_DIR [N=C M=C S=C V=B B=A T=B] [6=act0 ...]
Keeps takes with every word right that fit the picture unhurried, then balances closeness to its role's voice with a slow storytelling pace. A line number = take name fixes that line by hand. Writes 21 WAV files + picked.json for mix.py --voices OUT_DIR --name en"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.realpath(__file__)); T = json.load(open(f"{H}/../box/voice/en.json")); RAW, OUT = sys.argv[1:3]; V = dict(N="C", M="C", S="C", V="B", B="A", T="B") | dict(x.split("=") for x in sys.argv[3:]); S = json.load(open(f"{RAW}/scores.json"))["clips"]; os.makedirs(f"{OUT}/all", exist_ok=True)
A = "silenceremove=start_periods=1:start_threshold=-45dB"
def prep(n):
    f = f"{OUT}/all/{n}.wav"
    if not os.path.exists(f): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", next(p for p in (f"{RAW}/{n}.flac", f"{RAW}/{n}.wav") if os.path.exists(p)), "-af", f"{A},areverse,{A},areverse,loudnorm=I=-19:TP=-2:LRA=11,aresample=48000", "-ac", "1", "-c:a", "pcm_s16le", f], check=True)
    return n, (os.path.getsize(f) - 44) / 96000
names = [n for n in S if n[3] in V and n[4] == V[n[3]]]; dur = dict(ThreadPoolExecutor(4).map(prep, names)); K = {}
for i, l in enumerate(T["lines"]):
    c = []; w = len(l["en"].split())
    for n in (n for n in names if n.startswith(f"{i:02d}_")):
        d, s = dur[n], S[n]; ok = s["wer"] == 0 and d <= l["max"]; c.append((ok + (V.get(str(i)) == n[6:]), s["voice"] + .35 * min(d / l["max"], .8) - .3 * max(0, .62 - s["voice"]) - .1 * max(0, 1.3 - w / d), n, d))
    c.sort(reverse=True); ok, sc, n, d = c[0]; f = f"{i:02d}_{l['who']}.wav"; subprocess.run(["cp", f"{OUT}/all/{n}.wav", f"{OUT}/{f}"], check=True); K[i] = {"file": f, "dur": round(d, 3), "take": n}
    print(f"{i:2d} {'ok  ' if ok else 'LOOK'} {n:14} {d:4.1f}/{l['max']:<4} voice {S[n]['voice']:.2f}  {sum(x[0] > 0 for x in c)}/{len(c)} usable  {S[n]['heard'][:70]}")
json.dump(K, open(f"{OUT}/picked.json", "w"), indent=1)
