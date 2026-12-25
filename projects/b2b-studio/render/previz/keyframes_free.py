#!/usr/bin/env python3
"""Photoreal start keyframes from the clay first frames, with Qwen-Image-Edit-2511 on a public Hugging Face demo (free, no login, daily quota).
Sends only generic grey frames. NEVER use it for client, product or private material: the demo is a public third-party server.
usage: keyframes_free.py portal2_ltx_jobs.json out/portal2_kf [p03 ...]      reads out/portal2/still_0_clay_s<n>.png, made by:
  Q='&clay=1&only=<n>' TAG=_clay_s<n> node stills.mjs portal2 0
Tested 25 Dec 2026: refused without a Hugging Face login (free GPU quota). Set HF_TOKEN to a valid token."""
import json, os, sys, time, uuid, urllib.request
B = os.environ.get("SPACE", "https://linoyts-qwen-image-edit-2511-fast.hf.space") + "/gradio_api"
UA = {"User-Agent": "Mozilla/5.0", **({"Authorization": "Bearer " + os.environ["HF_TOKEN"]} if os.environ.get("HF_TOKEN") else {})}
def req(url, data=None, h={}, t=300): return urllib.request.urlopen(urllib.request.Request(url, data=data, headers={**UA, **h}), timeout=t)
cfg = json.load(open(sys.argv[1])); out = sys.argv[2]; want = sys.argv[3:]; os.makedirs(out, exist_ok=True); bad = 0
for j in cfg["jobs"]:
    dst = f"{out}/{j['id']}.png"; src = f"{os.path.dirname(os.path.abspath(__file__))}/out/portal2/still_0_clay_s{int(j['id'][1:])}.png"
    if (want and j["id"] not in want) or os.path.exists(dst): continue
    b = uuid.uuid4().hex; body = (f'--{b}\r\nContent-Disposition: form-data; name="files"; filename="f.png"\r\nContent-Type: image/png\r\n\r\n').encode() + open(src, "rb").read() + f"\r\n--{b}--\r\n".encode()
    t = time.time(); path = json.load(req(B + "/upload", body, {"Content-Type": "multipart/form-data; boundary=" + b}))[0]
    d = {"data": [[{"image": {"path": path, "meta": {"_type": "gradio.FileData"}}, "caption": None}], j["kf_prompt"], j["seed"], False, 1.0, 4, j["h"], j["w"], False]}
    ev = json.load(req(B + "/call/infer", json.dumps(d).encode(), {"Content-Type": "application/json"}))["event_id"]
    kind = res = None
    for line in req(f"{B}/call/infer/{ev}"):
        line = line.decode().strip()
        if line.startswith("event:"): kind = line[7:]
        if line.startswith("data:") and kind in ("complete", "error"): res = line[6:]; break
    if kind != "complete": print("FAIL", j["id"], str(res)[:300]); bad += 1; continue
    im = json.loads(res)[0][0]["image"]; open(dst, "wb").write(req(im["url"]).read()); print("OK", dst, round(time.time() - t), "s", flush=True)
sys.exit(bad > 0)
