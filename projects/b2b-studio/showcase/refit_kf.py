#!/usr/bin/env python3
"""Re-crop already generated keyframes to the size in kf_prompts.json from the raw O1 output kept in /workspace/kf_tmp (5 Dec: the six
sector films' prompt files still had the old 1280x704 size when their keyframes were made; v2 renders at 1536x864).
usage: refit_kf.py <film id> [...]   (run while the pipeline is held for review, never while kf_showcase.py writes)"""
import sys, json, os
from PIL import Image
for f in sys.argv[1:]:
    spec = json.load(open(f"/workspace/showcase/films/{f}/keyframes/kf_prompts.json"))
    for k in spec["keyframes"]:
        dst = f"/workspace/showcase/kf/{f}/{k['file']}"; raw = f"/workspace/kf_tmp/{os.path.splitext(k['file'])[0]}/hidream.png"
        if not os.path.exists(raw): print("NO_RAW", k["file"]); continue
        if os.path.exists(dst) and Image.open(dst).size == (k["w"], k["h"]): continue
        im = Image.open(raw).convert("RGB"); w, h = k["w"], k["h"]; r = max(w / im.width, h / im.height)
        im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
        l, t = (im.width - w) // 2, (im.height - h) // 2; im.crop((l, t, l + w, t + h)).save(dst); print("REFIT", k["file"], (w, h))
