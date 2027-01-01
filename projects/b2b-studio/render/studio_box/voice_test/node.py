#!/usr/bin/env python3
"""Proof that the ComfyUI node works: one designed voice, then one line cloned from it, on the second ComfyUI (port 8190).  node.py REF.wav"""
import json, shutil, sys, time, urllib.request
C = "/workspace/ComfyVox"; U = "http://127.0.0.1:8190"; shutil.copy(sys.argv[1], C + "/input/ref.wav"); n = lambda c, **k: {"class_type": c, "inputs": k}
g = {"m": n("RunningHub_VoxCPM_LoadModel", model_name="VoxCPM2", optimize=False, lora_name="None"), "r": n("LoadAudio", audio="ref.wav")}
for k, x in (("design", dict(control_instruction="A warm young woman speaking naturally")), ("clone", dict(control_instruction="", reference_audio=["r", 0]))):
    g[k] = n("RunningHub_VoxCPM_Generate", model=["m", 0], text="Every morning, before the city wakes, the first loaves come out of the oven.", cfg_value=2.0, inference_steps=10, seed=42, ultimate_clone=False, reference_audio_text="", normalize_text=False, denoise_reference=False, max_len=4096, retry_badcase=True, **x)
    g["s" + k] = n("SaveAudio", audio=[k, 0], filename_prefix="node_" + k)
try: pid = json.load(urllib.request.urlopen(urllib.request.Request(U + "/prompt", json.dumps({"prompt": g}).encode(), {"Content-Type": "application/json"}), timeout=60))["prompt_id"]
except urllib.error.HTTPError as e: sys.exit("REFUSED " + e.read().decode()[:900])
t0 = time.time()
while pid not in (h := json.load(urllib.request.urlopen(f"{U}/history/{pid}", timeout=30))): time.sleep(2)
print(h[pid]["status"]["status_str"], int(time.time() - t0), "s", [o for o in h[pid]["outputs"].values()], json.dumps(h[pid]["status"])[-600:] if h[pid]["status"]["status_str"] != "success" else "")
