#!/usr/bin/env python3
"""Slop regeneration safety check (GPU box): does each regenerated clip belong where the splice would put it?
Candidate A starts from the shot's original keyframe, so its first frame should look like the live film at the shot's position.
Compares the clip's frame at 0.1 s with the film at start+0.5 s .. start+1.2 s (best of 4) as 64x36 grey thumbnails
(normalised correlation). Low score = the shot plan / defect list is from an older cut of the film: never splice those.
  regen_match.py <regen_jobs.json> <clips dir> <films dir> > match.json     prints {shot: score} and a summary to stderr
"""
import json, os, sys, subprocess
import numpy as np
R = json.load(open(sys.argv[1]))["shots"]; CL, FD = sys.argv[2], sys.argv[3]
def grab(src, t):
    o = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1", "-vf", "scale=64:36,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(o, np.uint8).astype(float) if len(o) == 64 * 36 else None
def corr(a, b):
    a = a - a.mean(); b = b - b.mean(); d = np.sqrt((a * a).sum() * (b * b).sum()); return float((a * b).sum() / d) if d else 0.0
out = {}
for k, s in sorted(R.items()):
    clip = f"{CL}/{k}_A.mp4"; film = f"{FD}/{s['film']}.mp4"
    if not (os.path.exists(clip) and os.path.exists(film)): continue
    a = grab(clip, 0.1)
    fr = [grab(film, s["start"] + dt) for dt in (0.5, 0.7, 0.9, 1.2)]
    out[k] = round(max((corr(a, f) for f in fr if f is not None and a is not None), default=-1), 3)
json.dump(out, sys.stdout, indent=0)
v = sorted(out.values()); print(f"\n{len(v)} shots; <0.5: {sum(x < 0.5 for x in v)}  0.5-0.8: {sum(0.5 <= x < 0.8 for x in v)}  >=0.8: {sum(x >= 0.8 for x in v)}", file=sys.stderr)
