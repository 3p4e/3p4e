#!/usr/bin/env python3
"""Everything that can be checked before money is spent. preflight.py [--ltx <LTX-2 checkout>] [--net]     exit 0 = nothing failed
  files: every guide has the right size, frame count and rate; every first-frame input and sheet exists.   --ltx: every option we pass exists in that version.
  --net: Hugging Face files reachable, adapter access with $HF_TOKEN, Vast credit and offers (reads only, rents nothing)."""
import concurrent.futures as cf, json, os, re, subprocess, sys, urllib.error, urllib.request
R = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); O = f"{R}/previz/out"; J = json.load(open(f"{R}/render/jobs.json")); fails = []
def say(ok, what): print("ok  " if ok else "FAIL", what); ok or fails.append(what)
def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate,nb_read_packets", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip()
    return r
st = subprocess.run([sys.executable, f"{R}/../b2b-studio/styles/catalog.py", "check", R], capture_output=True, text=True); say(st.returncode == 0, st.stdout.strip())
want = {c["id"]: f"{J['width']},{J['height']},{J['fps']}/1,{c['frames']}" for c in J["clips"]}
with cf.ThreadPoolExecutor(4) as ex:
    for m in ("clay", "wire"):
        got = dict(zip(want, ex.map(lambda i: probe(f"{O}/{m}/{i}.mp4"), want))); bad = {i: g or "missing" for i, g in got.items() if g != want[i]}
        say(not bad, f"{m} guides {len(want) - len(bad)}/{len(want)} with the right size, rate and frame count {bad or ''}")
def png(p): b = open(p, "rb").read(24) if os.path.exists(p) else b""; return (int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")) if b[:4] == b"\x89PNG" else None
bad = [k["id"] for k in J["keyframes"] if png(f"{O}/{k['src'][0]}") != (J["width"], J["height"])]; say(not bad, f"first-frame inputs {50 - len(bad)}/50 at {J['width']}x{J['height']} {bad or ''}")
bad = [s["id"] for s in J["sheets"] if not png(f"{O}/{s['src'][0]}")]; say(not bad, f"sheet inputs {len(J['sheets']) - len(bad)}/{len(J['sheets'])} {bad or ''}")
ids = {s["id"] for s in J["sheets"]}; say(all(r in ids for k in J["keyframes"] for r in k["refs"]), "every character reference has a sheet job")
a = sys.argv[1:]
if "--ltx" in a:
    src = a[a.index("--ltx") + 1]; txt = "".join(open(os.path.join(d, f)).read() for d, _, fs in os.walk(f"{src}/packages/ltx-pipelines/src") for f in fs if f.endswith(".py"))
    opts = set(re.findall(r'"(--[a-z0-9-]+)"', open(f"{R}/box/run_ltx.py").read())) - {"--only", "--route", "--seed-add", "--dry"}; miss = [o for o in sorted(opts) if f'"{o}"' not in txt]; say(not miss, f"{len(opts)} LTX options exist in this checkout {miss or ''}")
if "--net" in a:
    def head(u, h={}):
        try: return urllib.request.urlopen(urllib.request.Request(u, method="HEAD", headers={"User-Agent": "Mozilla/5.0", **h}), timeout=30).status
        except urllib.error.HTTPError as e: return e.code
        except OSError as e: return type(e).__name__
    on = open(f"{R}/box/onstart.sh").read(); U = [m for m in re.findall(r"get (\S+?/resolve/main/\S+safetensors)", on) if "$" not in m] + [f"comfyicu/LTX-2.5/resolve/main/{f}.safetensors" for f in re.search(r"for f in (vae/.+?); do", on)[1].split()]
    for u in U: s = head("https://huggingface.co/" + u); say(s == 200, f"download {u.split('/')[-1]} -> {s}")
    s = head("https://huggingface.co/Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render/resolve/main/ltx-2.5-22b-ic-lora-layout-to-render-1.0.safetensors", {"Authorization": "Bearer " + os.environ.get("HF_TOKEN", "")}); say(s == 200, f"Layout-To-Render adapter with HF_TOKEN -> {s} (gated: needs a valid token and the accepted licence)")
    r = subprocess.run([sys.executable, f"{R}/../b2b-studio/tools/vast_box.py", "credit"], capture_output=True, text=True); say(r.returncode == 0, "Vast " + r.stdout.strip())
print("PREFLIGHT", "FAILED: " + str(len(fails)) if fails else "OK"); sys.exit(bool(fails))
