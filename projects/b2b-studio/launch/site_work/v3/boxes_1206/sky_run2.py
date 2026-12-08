#!/usr/bin/env python3
"""SkyReels-V2 DF retry (owner 6 Dec), new method after pilot 1 failed (start+end image = a still, then a snap-cut):
A) one long diffusion-forcing generation from the nebula keyframe, START image only, so the camera is free to travel;
B) bridge from A's last frame to the 'mark in basalt' keyframe; C) basalt mark -> the real BD mark (near-identical layouts, so the
end-image conditioning has nothing to snap). Stitch A + B + C."""
import os, glob, subprocess, time, shutil
W = "/workspace/sky"; SR = "/workspace/SkyReels-V2"; os.makedirs(f"{W}/seg2", exist_ok=True)
COMMON = ["--model_id", "/workspace/hf/sky", "--resolution", "540P", "--guidance_scale", "5.0", "--shift", "5.0", "--inference_steps", "30",
          "--fps", "24", "--base_num_frames", "97", "--teacache", "--teacache_thresh", "0.1", "--use_ret_steps"]
def run(name, extra, prompt):
    out = f"{W}/seg2/{name}.mp4"
    if os.path.exists(out): return out
    od = f"o2_{name}"; t0 = time.time()
    r = subprocess.run(["/workspace/venv_sky/bin/python", "generate_video_df.py"] + COMMON + extra + ["--prompt", prompt, "--outdir", od], cwd=SR, capture_output=True, text=True)
    o = sorted(glob.glob(f"{SR}/**/{od}/*.mp4", recursive=True) + glob.glob(f"{SR}/{od}/*.mp4"))
    if not o: print("FAIL", name, (r.stderr or r.stdout)[-2500:], flush=True); raise SystemExit(1)
    shutil.copy(o[-1], out); print("SEG", name, round(time.time() - t0), "s", flush=True); return out
A = run("A", ["--image", f"{W}/kf/k1.png", "--num_frames", "257", "--overlap_history", "17", "--addnoise_condition", "20", "--seed", "101"],
        "One continuous fast camera flight, no cuts: from deep space the camera dives toward the tiny golden spark at the centre of the slowly swirling violet and teal nebula; "
        "the spark grows into a blazing golden gateway, the camera flies straight through it into a vast dark basalt forge hall with rivers of molten gold; "
        "the camera glides fast down the centre aisle over the glowing gold rivers, sparks streaming past, then descends toward a black basalt slab where molten gold pours into hand-drawn grooves. "
        "Constant forward camera motion, cinematic, epic.")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.05", "-i", A, "-frames:v", "1", f"{W}/kf/a_last.png"])
B = run("B", ["--image", f"{W}/kf/a_last.png", "--end_image", f"{W}/kf/k4.png", "--num_frames", "97", "--seed", "102"],
        "The camera keeps moving forward and down over the black basalt while molten gold flows into the hand-drawn grooves, the glowing strokes settle into the shape of the mark on the stone, embers rising. Smooth continuous motion, no cuts.")
C = run("C", ["--image", f"{W}/kf/k4.png", "--end_image", f"{W}/kf/real.png", "--num_frames", "97", "--seed", "103"],
        "Locked camera, slow push-in: the stone around the glowing golden mark darkens and dissolves into pure black, leaving only the hand-drawn golden strokes of the mark shimmering on black. Smooth, elegant, no cuts.")
fl = "[0:v]fps=24[v0];[1:v]trim=start_frame=1,setpts=PTS-STARTPTS,fps=24[v1];[2:v]trim=start_frame=1,setpts=PTS-STARTPTS,fps=24[v2];[v0][v1][v2]concat=n=3:v=1:a=0[o]"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", A, "-i", B, "-i", C, "-filter_complex", fl, "-map", "[o]", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", f"{W}/oneshot_v2.mp4"])
print("ONESHOT_DONE", flush=True)
