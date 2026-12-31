#!/usr/bin/env python3
"""One supervised round on a rented box: start, send, render, fetch each clip as it finishes, destroy. It never waits blind.
shoot.py ID OUTDIR CLIP... -- LOCAL:REMOTE...    (setup.sh, q.sh and te.url are among the files; paths on the box are under /workspace)
Stops and destroys the box when: it is not up in 8 min, a file does not arrive in 3 tries, 4 min without an answer, models not
ready in 18 min, or no new clip for 14 min. Every state is printed with the time. (28 Dec 2026: an hour was lost in silence.)"""
import hashlib, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../tools"))
BOX = os.environ.get("BOX_PY", os.path.join(HERE, "box.py")); TICK = float(os.environ.get("TICK", 15)); MIN = 4 * TICK
RESUME = os.environ.get("RESUME") == "1"
READY, QUIET = float(os.environ.get("READY_MIN", 18)), float(os.environ.get("CLIP_MIN", 14))   # raise CLIP_MIN for slow models
class Stop(Exception): pass
def say(*a): print(time.strftime("%H:%M:%S", time.gmtime()), *a, flush=True)
def box(*a, t=60):
    try: p = subprocess.run([sys.executable, BOX, *a], capture_output=True, text=True, timeout=t); return p.returncode, p.stdout.strip(), p.stderr.strip()[-160:]
    except subprocess.TimeoutExpired: return 1, "", f"no answer in {t} s"
def tries(what, n, *a, want="", t=60):
    for i in range(n):
        c, o, e = box(*a, t=t)
        if c == 0 and want in o: return o
        say(f"{what}: try {i + 1} failed: {e or o[-160:]}"); time.sleep(TICK / 3)
    raise Stop(f"{what} failed {n} times")
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()

def shoot(v, ID, out, clips, files):
    end = time.time() + 8 * MIN
    while True:
        i = v.call(f"/instances/{ID}/").get("instances") or {}; p = (i.get("ports") or {}).get("22/tcp")
        if i.get("actual_status") == "running" and p: A = [str(i["public_ipaddr"]).strip(), str(p[0]["HostPort"])]; break
        m = str(i.get("status_msg") or "").strip()
        if "Error response" in m or "failed to" in m: raise Stop("the machine cannot start: " + m[:120])
        if time.time() > end: raise Stop("box not up in 8 min")
        time.sleep(TICK / 2)
    say("box up")
    if not RESUME: tries("key", 3, "key", str(ID), want="attached")   # RESUME=1: take over a running box, the key is already there
    tries("login", 12, "run", *A, "mkdir -p /workspace/k; echo IN", want="IN", t=30)
    for f in files:
        src, dst = f.rsplit(":", 1); tries(f"send {dst}", 3, "put", *A, src, f"/workspace/{dst}", want="sent"); say("sent", dst)
    tries("start", 3, "run", *A, "cd /workspace; bash setup.sh; [ -f q.log ] || (setsid nohup bash q.sh > q.log 2>&1 < /dev/null &); echo STARTED", want="STARTED"); say("setup and queue started")
    got, seen, begin, last_new, last_ok, note = set(), "", time.time(), None, time.time(), 0
    while len(got) < len(clips):
        time.sleep(TICK); now = time.time()
        c, o, e = box("run", *A, "cd /workspace; echo STATE; ls LTX_DL LTX_ENV 2>/dev/null; du -sm ltx | cut -f1; grep -h BAD setup.log; cat q.log; tail -c 300 comfy.log 2>/dev/null | tr '\\r' '\\n' | tail -n 1", t=45)
        if c or "STATE" not in o:
            say("no answer:", e or o[-100:])
            if now - last_ok > 4 * MIN: raise Stop("box silent for 4 min")
            continue
        last_ok = now; ready = "LTX_DL" in o and "LTX_ENV" in o
        if o != seen and (now - note > MIN or "OK " in o or "FAIL" in o): say(" | ".join(o.split("\n")[1:])[-300:]); note = now
        seen = o
        if "BAD" in o: raise Stop("a model file is damaged")
        if ready and last_new is None: last_new = now; say("models ready")
        if not ready and now - begin > READY * MIN: raise Stop(f"models not ready in {READY:.0f} min")
        for n in clips:
            if n in got: continue
            if f"FAIL clips/{n}.mp4" in o: say("FAILED on the box:", n); got.add(n); last_new = now; continue
            if f"OK clips/{n}.mp4" in o:
                d = f"{out}/{n}.mp4"; c, _, e = box("get", *A, f"/workspace/clips/{n}.mp4", d, t=240)
                if c == 0 and os.path.exists(d): say("SAVED", n, sha(d)[:12]); got.add(n); last_new = time.time()   # box.py get checks the sha256
                else: say("fetch", n, "again:", e)
        if last_new and time.time() - last_new > QUIET * MIN: raise Stop(f"no new clip for {QUIET:.0f} min")

if __name__ == "__main__":
    import vast_box as v
    ID, out, *r = sys.argv[1:]; k = r.index("--"); why = "all clips handled"
    try: shoot(v, ID, out, r[:k], r[k + 1:])
    except Stop as e: why = f"STOPPED: {e}"
    except Exception as e: why = f"STOPPED: {type(e).__name__} {str(e)[:150]}"
    finally:
        say(why)
        for _ in range(6):
            try:
                v.call(f"/instances/{ID}/", None, "DELETE"); time.sleep(TICK / 3)
                if not v.call(f"/instances/{ID}/").get("instances"): say("box destroyed"); break
            except Exception as e: say("destroy, again:", type(e).__name__)
        else: say("BOX NOT DESTROYED, act now", ID)
