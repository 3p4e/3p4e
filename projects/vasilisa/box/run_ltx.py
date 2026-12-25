#!/usr/bin/env python3
"""LTX-2.5 clips: guide video + approved first frame -> clip (Layout-To-Render IC-LoRA). Same command as render/ab_test.py and projects/az/clay/run_mt.py.
  run_ltx.py proof     the 4 proof shots, plus S27 as S27_free (first frame only, no guide) to see whether a guide helps or hurts a face
  run_ltx.py full      everything else; refuses to start until the owner has approved the proof (approvals.json proof = go)
  --only S01,S02   --route clay|wire|free   --seed-add N (re-roll under a new name)   --dry (print the commands)
Resume-safe: a clip is done only when it has the right number of frames. Stops at TIMEUP, so finished clips can still be pulled."""
import argparse, json, os, shlex, subprocess, sys, time
W = os.environ.get("WS", "/workspace"); V = os.environ.get("VAS", f"{W}/vas"); HF = f"{W}/hf"


def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)


def frames(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().strip(",")
    return int(r) if r.isdigit() else 0


def cmd(c, J, route, seed, out):
    x = ["uv", "run", "python", "-m", "ltx_pipelines.distilled" if route == "free" else "ltx_pipelines.ic_lora",
         "--transformer-path", f"{HF}/diffusion_models/ltx-2.5-22b-distilled-transformer-bf16.safetensors",
         "--text-encoder-path", f"{HF}/text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors",
         "--video-vae-path", f"{HF}/vae/ltx-2.5-video-vae-bf16.safetensors", "--audio-vae-path", f"{HF}/vae/ltx-2.5-audio-vae-bf16.safetensors",
         "--spatial-upsampler-path", f"{HF}/latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors"]
    if route != "free":
        x += ["--lora", f"{HF}/ic/ltx-2.5-22b-ic-lora-layout-to-render-1.0.safetensors", "1.0", "--stage-2-ic-lora", "--video-conditioning", f"{V}/{route}/{c['id']}.mp4", "1.0"]
    return x + ["--image", f"{V}/kf/{c['id']}.png", "0" if route == "free" else "-1", "1.0", "--prompt", c["prompt"], "--width", str(J["width"]), "--height", str(J["height"]),
                "--num-frames", str(c["frames"]), "--frame-rate", str(J["fps"]), "--seed", str(seed), "--output-path", out]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("stage", choices=["proof", "full"]); ap.add_argument("--only", default=""); ap.add_argument("--route", choices=["clay", "wire", "free"], default="clay")
    ap.add_argument("--seed-add", type=int, default=0); ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
    J = json.load(open(f"{V}/jobs.json")); F = f"{V}/approvals.json"; A = json.load(open(F)) if os.path.exists(F) else {}; only = set(filter(None, a.only.split(",")))
    if a.stage == "full" and A.get("proof") != "go" and not a.dry: log("BLOCKED: the owner has not approved the proof clips"); sys.exit(3)
    todo = [(c, a.route) for c in J["clips"] if (not only or c["id"] in only) and (a.stage == "full" or c["proof"])]
    if a.stage == "proof" and not only: todo += [(c, "free") for c in J["clips"] if c["ab"]]
    os.makedirs(f"{V}/clips", exist_ok=True); bad, times = 0, []
    for i, (c, route) in enumerate(todo):
        tag = c["id"] + ("" if route == "clay" else "_" + route) + (f"_r{a.seed_add}" if a.seed_add else ""); out = f"{V}/clips/{tag}.mp4"; part = f"{V}/clips/{tag}.part.mp4"
        x = cmd(c, J, route, c["seed"] + a.seed_add, part)
        if a.dry: print(shlex.join(x)); continue
        if os.path.exists(out) and frames(out) == c["frames"]: continue
        if os.path.exists(f"{W}/TIMEUP"): log("TIMEUP: stopping so finished clips can be pulled"); sys.exit(4)
        if c["id"] not in A.get("kf", {}): log("SKIP", tag, "first frame not approved"); bad += 1; continue
        miss = [n for n in [f"{V}/kf/{c['id']}.png"] + ([f"{V}/{route}/{c['id']}.mp4"] if route != "free" else []) if not os.path.exists(n)]
        if miss: log("SKIP", tag, "missing", *miss); bad += 1; continue
        t = time.time(); r = subprocess.run(x, cwd=f"{W}/LTX-2", capture_output=True, text=True); n = frames(part) if os.path.exists(part) else 0
        if r.returncode or n != c["frames"]: bad += 1; log("FAIL", tag, "frames", n, r.stderr[-900:]); continue
        os.replace(part, out); times.append(time.time() - t); log("OK", tag, round(times[-1]), "s; at most", round(sum(times) / len(times) * (len(todo) - i - 1) / 60), "min left")
    log("LTX_STAGE_DONE", a.stage, "failed or skipped:", bad); sys.exit(1 if bad else 0)
