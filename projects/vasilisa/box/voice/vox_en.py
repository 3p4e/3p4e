#!/usr/bin/env python3
"""English voices for the film with VoxCPM2: voices invented from a description, one clip kept per voice, every line made with that clip.
  vox_en.py make | score      reads en.json (cast + lines) beside this file, writes $WORK/vox/  (kit and lessons: render/studio_box/voice_test)"""
import json, os, re, sys, time, zlib
H = os.path.dirname(os.path.abspath(__file__)); W = os.environ.get("WORK", "/workspace") + "/vox"; os.makedirs(W, exist_ok=True)
T = json.load(open(f"{H}/en.json")); C, L = T["cast"], T["lines"]; REV = "7936080b41163874f38610f46f438e2c0757f9fd"
norm = lambda s: re.sub(r"[^\w ]", " ", s.lower().replace("-", " ").replace("’", "").replace("'", "")).split()
def wer(a, b):
    a, b = norm(a), norm(b); d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1] / max(1, len(a))
def asr():
    import librosa
    from faster_whisper import WhisperModel
    m = WhisperModel("large-v3", device="cuda", compute_type="float16")
    return lambda p: " ".join(s.text.strip() for s in m.transcribe(librosa.load(p, sr=16000)[0], language="en", beam_size=5)[0])
DES = {f"{r}{v}": d for r, c in C.items() for v, d in c["voices"].items()}; SEEDS = (11, 12, 13, 14)
def plan():
    for i, l in enumerate(L):
        for v in C[l["who"]]["voices"]:
            for k in range(3): yield f"{i:02d}_{l['who']}{v}_same{k}", l, l["who"] + v, True      # clip + its words: holds the voice best
            for k in range(3): yield f"{i:02d}_{l['who']}{v}_act{k}", l, l["who"] + v, False      # clip + acting direction: more mood
def make():
    import soundfile as sf, torch
    from voxcpm import VoxCPM
    from huggingface_hub import snapshot_download
    m = VoxCPM.from_pretrained(snapshot_download("openbmb/VoxCPM2", revision=REV), load_denoiser=False, optimize=False); sr = m.tts_model.sample_rate; print("loaded", sr, flush=True)
    def say(dst, text, seed, **k):
        if os.path.exists(dst): return
        t0 = time.time(); torch.manual_seed(seed); w = m.generate(text=text, cfg_value=2.0, inference_timesteps=10, **k); sf.write(dst, w, sr, subtype="FLOAT"); print(os.path.basename(dst), f"{len(w)/sr:.1f}s in {time.time()-t0:.1f}s", flush=True)
    for k, d in DES.items():
        for s in SEEDS: say(f"{W}/design_{k}{s}.wav", f"({d}){C[k[0]]['ref']}", s)
    if not os.path.exists(f"{W}/ref.json"):
        a = asr(); pk = lambda f: float(abs(sf.read(f)[0]).max())
        R = {k: sorted((round(wer(C[k[0]]["ref"], a(f"{W}/design_{k}{s}.wav")), 3), -round(min(pk(f"{W}/design_{k}{s}.wav"), .5), 2), s) for s in SEEDS) for k in DES}; json.dump(R, open(f"{W}/ref.json", "w")); print(R, flush=True); del a
    R = json.load(open(f"{W}/ref.json"))
    for k in DES: x, r = sf.read(f"{W}/design_{k}{R[k][0][2]}.wav"); sf.write(f"{W}/ref_{k}.wav", x * .7 / abs(x).max(), r, subtype="FLOAT")
    for n, l, k, same in plan():
        f = f"{W}/ref_{k}.wav"; o = {"reference_wav_path": f}
        if same: o |= {"prompt_wav_path": f, "prompt_text": C[k[0]]["ref"]}
        say(f"{W}/{n}.wav", l["en"] if same else f"({l['act']}){l['en']}", 1000 + zlib.crc32(n.encode()) % 9000, **o)
    print("MAKE_DONE", flush=True)
def score():
    import torch, torchaudio, soundfile as sf
    from speechbrain.inference.speaker import EncoderClassifier
    e = EncoderClassifier.from_hparams("speechbrain/spkrec-ecapa-voxceleb", savedir=f"{W}/../ecapa", run_opts={"device": "cuda"}); a = asr()
    def emb(p): x, sr = sf.read(p, dtype="float32"); x = torchaudio.functional.resample(torch.tensor(x).reshape(1, -1), sr, 16000); return torch.nn.functional.normalize(e.encode_batch(x)[0, 0], dim=0), x.shape[1] / 16000
    ref = {k: emb(f"{W}/ref_{k}.wav")[0] for k in DES}; S = {}
    for n, l, k, same in plan():
        x, sec = emb(f"{W}/{n}.wav"); h = a(f"{W}/{n}.wav"); S[n] = {"sec": round(sec, 2), "peak": round(float(abs(sf.read(f'{W}/{n}.wav')[0]).max()), 3), "voice": round(float(x @ ref[k]), 3), "wer": round(wer(l["en"], h), 3), "heard": h}
    json.dump({"clips": S, "cross": {p + q: round(float(ref[p] @ ref[q]), 3) for p in DES for q in DES if p < q}}, open(f"{W}/scores.json", "w"), indent=1); print("SCORE_DONE", flush=True)
if __name__ == "__main__": {"make": make, "score": score}[sys.argv[1]]()
