#!/usr/bin/env python3
"""Our own instrumental music bed with ACE-Step 1.5 in ComfyUI (graph proven by the portal film, 25 Dec 2026). Needs models/checkpoints/ace_step_1.5_turbo_aio.safetensors.
  music.py [seed ...]   -> music/bed_<seed>.flac, 180 s, one steady mood arc from cradle song to wedding"""
import json, os, shutil, sys, time
from run_kf import C, V, comfy, log, req
CAP = "instrumental Russian folk film score, gentle gusli and domra plucks, warm cello melody, soft low strings, wooden flute, light sleigh bells, dark and mysterious middle, warm bright ending, continuous flowing music, steady level, cinematic, acoustic, high quality recording"


def graph(s, sec=180.0):
    g = {"k": ("CheckpointLoaderSimple", {"ckpt_name": "ace_step_1.5_turbo_aio.safetensors"}), "sh": ("ModelSamplingAuraFlow", {"model": ["k", 0], "shift": 3.0}),
         "p": ("TextEncodeAceStepAudio1.5", {"clip": ["k", 1], "tags": CAP, "lyrics": "[Instrumental]", "seed": s, "bpm": 84, "duration": sec, "timesignature": "4", "language": "en", "keyscale": "D minor", "generate_audio_codes": True, "cfg_scale": 2.0, "temperature": .85, "top_p": .9, "top_k": 0, "min_p": 0.0}),
         "q": ("ConditioningZeroOut", {"conditioning": ["p", 0]}), "e": ("EmptyAceStep1.5LatentAudio", {"seconds": sec, "batch_size": 1}),
         "s": ("KSampler", {"model": ["sh", 0], "positive": ["p", 0], "negative": ["q", 0], "latent_image": ["e", 0], "seed": s, "steps": 8, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}),
         "d": ("VAEDecodeAudio", {"samples": ["s", 0], "vae": ["k", 2]}), "o": ("SaveAudio", {"audio": ["d", 0], "filename_prefix": "vas_bed"})}
    return {k: {"class_type": c, "inputs": v} for k, (c, v) in g.items()}


if __name__ == "__main__":
    os.makedirs(f"{V}/music", exist_ok=True); assert comfy(), "ComfyUI is down"
    for s in map(int, sys.argv[1:] or ["11", "12", "13"]):
        pid = req("/prompt", {"prompt": graph(s)}, 120)["prompt_id"]; t = time.time()
        while time.time() - t < 600:
            time.sleep(2); e = req("/history/" + pid).get(pid)
            if e: break
        f = [a for o in (e or {}).get("outputs", {}).values() for a in o.get("audio", [])]
        if not f: log("FAIL", s, json.dumps((e or {}).get("status"))[-800:]); continue
        shutil.copy(os.path.join(C, "output", f[0].get("subfolder", ""), f[0]["filename"]), f"{V}/music/bed_{s}.flac"); log("OK music", s, round(time.time() - t), "s")
