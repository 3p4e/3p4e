#!/usr/bin/env python3
"""Everything that can be checked before money is spent. preflight.py [--net]     exit 0 = nothing failed
  files: every guide has the right size, frame count and rate; every first-frame input and sheet exists.
  --net: every model file in box/setup.sh reachable, Vast credit and offers (reads only, rents nothing)."""
import concurrent.futures as cf, json, os, re, subprocess, sys, time, urllib.error, urllib.request
R = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); O = f"{R}/previz/out"; J = json.load(open(f"{R}/render/jobs.json")); fails = []
def say(ok, what): print("ok  " if ok else "FAIL", what); ok or fails.append(what)
def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate,nb_read_packets", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip()
    return r
st = subprocess.run([sys.executable, f"{R}/../b2b-studio/styles/catalog.py", "check", R], capture_output=True, text=True); say(st.returncode == 0, st.stdout.strip())
want = {c["id"]: f"{J['width']},{J['height']},{J['fps']}/1,{c['frames']}" for c in J["clips"]}
with cf.ThreadPoolExecutor(4) as ex:
    for m in ("depth",):
        got = dict(zip(want, ex.map(lambda i: probe(f"{O}/{m}/{i}.mp4"), want))); bad = {i: g or "missing" for i, g in got.items() if g != want[i]}
        say(not bad, f"{m} guides {len(want) - len(bad)}/{len(want)} with the right size, rate and frame count {bad or ''}")
def png(p): b = open(p, "rb").read(24) if os.path.exists(p) else b""; return (int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")) if b[:4] == b"\x89PNG" else None
bad = [k["id"] for k in J["keyframes"] if png(f"{O}/{k['src'][0]}") != (J["width"], J["height"])]; say(not bad, f"first-frame inputs {50 - len(bad)}/50 at {J['width']}x{J['height']} {bad or ''}")
bad = [s["id"] for s in J["sheets"] if not png(f"{O}/{s['src'][0]}")]; say(not bad, f"sheet inputs {len(J['sheets']) - len(bad)}/{len(J['sheets'])} {bad or ''}")
ids = {s["id"] for s in J["sheets"]}; say(all(r in ids for k in J["keyframes"] for r in k["refs"]), "every character reference has a sheet job")
a = sys.argv[1:]
if "--net" in a:
    def head(u, h={}, n=4):
        try: return urllib.request.urlopen(urllib.request.Request(u, method="HEAD", headers={"User-Agent": "Mozilla/5.0", **h}), timeout=30).status
        except urllib.error.HTTPError as e:
            if e.code == 429 and n: time.sleep(12); return head(u, h, n - 1)   # asked too often, not missing
            return e.code
        except OSError as e: return type(e).__name__
    on = open(f"{R}/box/setup.sh").read(); var = dict(re.findall(r"\b([A-Z])=([^\s;]+)", on)); U = [re.sub(r"\$([A-Z])", lambda m: var[m[1]], m) for m in re.findall(r"get (\S+safetensors)", on)]
    for u in U: s = head("https://huggingface.co/" + u); say(s == 200, f"download {u.split('/')[-1]} -> {s}")
    r = subprocess.run([sys.executable, f"{R}/../b2b-studio/tools/vast_box.py", "credit"], capture_output=True, text=True); say(r.returncode == 0, "Vast " + r.stdout.strip())
print("PREFLIGHT", "FAILED: " + str(len(fails)) if fails else "OK"); sys.exit(bool(fails))
