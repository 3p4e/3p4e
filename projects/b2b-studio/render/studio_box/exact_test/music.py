#!/usr/bin/env python3
"""Own music bed with ACE-Step 1.5 in ComfyUI: music.py NAME SECONDS BPM "KEY" "caption" [seeds...]  -> $WORK/music/NAME_<seed>.flac (instrumental)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run import n, W; from portal import run
name, sec, bpm, key, cap, *seeds = sys.argv[1:]; os.makedirs(f"{W}/music", exist_ok=True)
for s in map(int, seeds or ["1", "2", "3"]):
    g = {"k": n("CheckpointLoaderSimple", ckpt_name="ace_step_1.5_turbo_aio.safetensors"), "sh": n("ModelSamplingAuraFlow", model=["k", 0], shift=3.0),
         "p": n("TextEncodeAceStepAudio1.5", clip=["k", 1], tags=cap, lyrics="[Instrumental]", seed=s, bpm=int(bpm), duration=float(sec), timesignature="4", language="en", keyscale=key, generate_audio_codes=True, cfg_scale=2.0, temperature=.85, top_p=.9, top_k=0, min_p=0.0),
         "q": n("ConditioningZeroOut", conditioning=["p", 0]), "e": n("EmptyAceStep1.5LatentAudio", seconds=float(sec), batch_size=1), "s": n("KSampler", model=["sh", 0], positive=["p", 0], negative=["q", 0], latent_image=["e", 0], seed=s, steps=8, cfg=1.0, sampler_name="euler", scheduler="simple", denoise=1.0),
         "d": n("VAEDecodeAudio", samples=["s", 0], vae=["k", 2]), "o": n("SaveAudio", audio=["d", 0], filename_prefix="music/" + name)}
    run(g, f"{W}/music/{name}_{s}.flac", f"music {name} {s}")
