#!/usr/bin/env python3
"""Bake-off keyframes from HiDream-O1-Image (full model, 50 steps, 2048x1152) and Ming-Image-0.2-Design (12 steps, 2560x1440),
each through its own official CLI in /workspace/venv_img.  usage: kf_hm.py hidream|ming"""
import json, os, sys, time, subprocess, glob, shutil
M = sys.argv[1]; T = json.load(open("/workspace/bake/tests.json")); OUT = f"/workspace/bake/kf/{M}"; os.makedirs(OUT, exist_ok=True)
PY = "/workspace/venv_img/bin/python"; SEEDS = [7, 1234]
def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
for s in T["shots"]:
    for seed in SEEDS:
        dst = f"{OUT}/{s['id']}_{seed}.png"
        if os.path.exists(dst): continue
        t0 = time.time()
        if M == "hidream":
            cmd = [PY, "inference.py", "--model_path", "/workspace/hf/hidream", "--prompt", s["kf_prompt"], "--output_image", dst,
                   "--height", "1152", "--width", "2048", "--model_type", "full", "--seed", str(seed)]
            cwd = "/workspace/HiDream-O1-Image"
        else:
            tmp = f"/workspace/bake/tmp_ming_{s['id']}_{seed}"; os.makedirs(tmp, exist_ok=True)
            cmd = [PY, "infer.py", "--model", "/workspace/hf/ming", "--task", "text-to-image", "--prompt", s["kf_prompt"], "--width", "2560", "--height", "1440",
                   "--seed", str(seed), "--output-dir", tmp, "--local-files-only"]
            cwd = "/workspace/Ming-Image"
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
        if M == "ming":
            outs = sorted(glob.glob(f"{tmp}/**/*.png", recursive=True), key=os.path.getmtime)
            if outs: shutil.copy(outs[-1], dst)
        if os.path.exists(dst): log("OK", M, os.path.basename(dst), f"{time.time() - t0:.0f}s")
        else: log("FAIL", M, os.path.basename(dst), r.returncode, (r.stderr or r.stdout)[-2000:])
log("KF_END", M)
