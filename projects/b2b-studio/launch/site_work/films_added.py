#!/usr/bin/env python3
"""Keep films/added.json on bigdogma.tech: {film id: first-published time (UTC ISO)} for every films/<id>.mp4 (owner, 5 Dec 2026: newest
films first in each gallery category + the newest film's poster on the category chip; newest.js reads this file).
Existing entries are never changed (a re-encoded or fixed film keeps its date). New ids get the earliest of the mp4/jpg times (first run:
the poster time is the closest to the publish date; the mp4 times were touched by later music/slop fixes). Cron on the server, every 15 min:
  */15 * * * * python3 /opt/bd_work/films_added.py /opt/stacks/bigdogma-site/site/films"""
import os, sys, json, datetime
D = sys.argv[1]; P = os.path.join(D, "added.json")
A = json.load(open(P)) if os.path.exists(P) else {}
iso = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
n = 0
for f in sorted(os.listdir(D)):
    if not f.endswith(".mp4"): continue
    k = f[:-4]
    if k in A: continue
    ts = [os.stat(os.path.join(D, k + e)).st_mtime for e in (".mp4", ".jpg") if os.path.exists(os.path.join(D, k + e))]
    A[k] = iso(min(ts)); n += 1
if n:
    tmp = P + ".tmp"; json.dump(A, open(tmp, "w"), separators=(",", ":"), sort_keys=True); os.chmod(tmp, 0o644); os.replace(tmp, P)
    print("added", n)
