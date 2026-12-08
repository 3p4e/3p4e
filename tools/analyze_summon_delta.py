import json, sys
import subprocess, os, tempfile
import numpy as np
from PIL import Image, ImageFilter

def frame_edges(path, idx):
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, f"f{idx}.png")
        subprocess.run(["ffmpeg","-v","error","-y","-i",path,"-vf",f"select=eq(n\\,{idx})","-frames:v","1",out], check=True)
        im = Image.open(out).convert("L")
        a = np.asarray(im, dtype=np.float32)
        e = np.asarray(im.filter(ImageFilter.FIND_EDGES), dtype=np.float32)
    w,h = im.size
    # plate region: right half lower band
    region = e[int(h*0.30):int(h*0.80), int(w*0.50):int(w*0.95)]
    return float(region.mean()), float(region.std())

path = sys.argv[1]
f0, s0 = frame_edges(path, 0)
fl, sl = frame_edges(path, 96)
print(json.dumps({
    "frame0_edge_mean": round(f0,3),
    "last_edge_mean": round(fl,3),
    "delta": round(fl-f0,3),
    "ratio": round(fl/max(f0,1e-6),2),
    "summon_pct": round(100*(fl-f0)/max(fl,1e-6),1)
}))
