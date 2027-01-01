#!/usr/bin/env python3
"""Fair Macedonian check: the same sentences from our present voice (Gemini) and from VoxCPM2, read back by the same transcriber.  baseline.py DIR   (DIR: lines.json {file.mp3: text} + the mp3 files)"""
import json, os, sys
sys.argv, D = ["vox.py", "none"], sys.argv[1]; src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "vox.py")).read().split('if __name__ == "__main__"')[0]; exec(src)
import soundfile as sf, torch
from voxcpm import VoxCPM
L = json.load(open(D + "/lines.json")); m = VoxCPM.from_pretrained(MODEL, load_denoiser=False, optimize=False)
for v in "AB":
    for f, t in L.items(): torch.manual_seed(7); w = m.generate(text=t, cfg_value=2.0, inference_timesteps=10, reference_wav_path=f"{W}/ref_{v}.wav", prompt_wav_path=f"{W}/ref_{v}.wav", prompt_text=T["ref"]); sf.write(f"{D}/{v}_{f[:-4]}.wav", w, m.tts_model.sample_rate)
del m; torch.cuda.empty_cache(); a = asr(); R = {}
for f, t in L.items(): R[f] = {"text": t} | {n: dict(zip(("wer", "heard"), (round(wer(t, h := a(p, "mk")), 3), h))) for n, p in (("gemini", f"{D}/{f}"), ("vox_A", f"{D}/A_{f[:-4]}.wav"), ("vox_B", f"{D}/B_{f[:-4]}.wav"))}
json.dump(R, open(D + "/baseline.json", "w"), ensure_ascii=False, indent=1); print("BASELINE_DONE", {n: round(sum(x[n]["wer"] for x in R.values()) / len(R), 3) for n in ("gemini", "vox_A", "vox_B")})
