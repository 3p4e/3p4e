#!/usr/bin/env python3
"""SkyReels-V2 DF-14B 540P pilot (owner 6 Dec): keyframes from Ming, then segments chained start->end image, stitched."""
import json, os, glob, subprocess, time, shutil
from PIL import Image
W = "/workspace/sky"; os.makedirs(f"{W}/kf", exist_ok=True); os.makedirs(f"{W}/seg", exist_ok=True)
P = json.load(open(f"{W}/sky_pilot.json"))
shutil.copy("/workspace/logo_src.png", f"{W}/kf/real.png")
for k in P["kf"]:
    dst = f"{W}/kf/{k['id']}.png"
    if os.path.exists(dst): continue
    tmp = f"{W}/tmp_{k['id']}"; os.makedirs(tmp, exist_ok=True)
    cmd = ["/workspace/venv_img/bin/python", "infer.py", "--model", "/workspace/hf/ming", "--task", k["task"], "--prompt", k["prompt"], "--seed", "5", "--output-dir", tmp, "--local-files-only"]
    cmd += ["--input-image", k["input"]] if k["task"] == "image-edit" else ["--width", "1920", "--height", "1088"]
    r = subprocess.run(cmd, cwd="/workspace/Ming-Image", capture_output=True, text=True)
    o = sorted(glob.glob(f"{tmp}/**/*.png", recursive=True), key=os.path.getmtime)
    if not o: print("KF_FAIL", k["id"], r.stderr[-800:], flush=True); raise SystemExit(1)
    Image.open(o[-1]).convert("RGB").save(dst); print("KF", k["id"], flush=True)
for i, s in enumerate(P["seg"]):
    out = f"{W}/seg/s{i+1}.mp4"
    if os.path.exists(out): continue
    t0 = time.time(); od = f"{W}/seg/o{i+1}"
    cmd = ["/workspace/venv_sky/bin/python", "generate_video_df.py", "--model_id", "/workspace/hf/sky", "--resolution", "540P",
           "--num_frames", "97", "--base_num_frames", "97", "--image", f"{W}/kf/{s['a']}.png", "--end_image", f"{W}/kf/{s['b']}.png",
           "--guidance_scale", "5.0", "--shift", "5.0", "--inference_steps", "30", "--fps", "24", "--seed", str(42 + i),
           "--prompt", s["prompt"], "--outdir", od]
    r = subprocess.run(cmd, cwd="/workspace/SkyReels-V2", capture_output=True, text=True)
    o = sorted(glob.glob(f"/workspace/SkyReels-V2/result/{os.path.basename(od)}/*.mp4") + glob.glob(f"{od}/*.mp4") + glob.glob(f"/workspace/SkyReels-V2/**/{os.path.basename(od)}/*.mp4", recursive=True))
    if not o: print("SEG_FAIL", i + 1, (r.stderr or r.stdout)[-2500:], flush=True); raise SystemExit(1)
    shutil.copy(o[-1], out); print("SEG", i + 1, round(time.time() - t0), "s", flush=True)
# stitch: drop the first frame of each later segment (it repeats the previous end keyframe)
segs = sorted(glob.glob(f"{W}/seg/s*.mp4")); fl = ";".join(f"[{i}:v]{'trim=start_frame=1,setpts=PTS-STARTPTS,' if i else ''}fps=24[v{i}]" for i in range(len(segs)))
fl += ";" + "".join(f"[v{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0[o]"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + sum((["-i", s] for s in segs), []) + ["-filter_complex", fl, "-map", "[o]", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", f"{W}/pilot.mp4"])
print("PILOT_DONE", flush=True)
