#!/usr/bin/env python3
"""VoxCPM2 voice test: six voices designed from text, frozen, then reused. Synthetic voices only.  vox.py make | score      Output: $WORK/vox/*.wav, scores.json"""
import json, os, re, sys, time, zlib
W = os.environ.get("WORK", "/workspace") + "/vox"; T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "texts.json"))); os.makedirs(W, exist_ok=True)
M = os.environ.get("WORK", "/workspace") + "/ComfyVox/models/voxcpm/VoxCPM2"; MODEL = os.path.realpath(M) if os.path.exists(M) else "openbmb/VoxCPM2"; V = T["voices"]; norm = lambda s: re.sub(r"[^\w ]", " ", s.lower().replace("-", " ")).split()


def wer(a, b):
    a, b = norm(a), norm(b); d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1] / max(1, len(a))


def asr():
    import librosa                                                  # hand over the samples: faster-whisper's own file reader fails with the newest PyAV
    from faster_whisper import WhisperModel
    m = WhisperModel("large-v3", device="cuda", compute_type="float16"); return lambda p, l: " ".join(s.text.strip() for s in m.transcribe(librosa.load(p, sr=16000)[0], language=l, beam_size=5)[0])


def plan(frozen=True):                                               # file id -> (language, text, description or None, reference voice or None, ultimate)
    P = {}
    for v in V:
        for i, t in enumerate(T["en"]): P[f"{v}_en{i}"] = ("en", t, None, v, False)
        for i, t in enumerate(T["en"]): P[f"{v}_ult{i}"] = ("en", t, None, v, True)
        for i, t in enumerate(T["mk"]): P[f"{v}_mkult{i}"] = ("mk", t, None, v, True)
        for i, t in enumerate(T["mk"]): P[f"{v}_mk{i}"] = ("mk", t, None, v, False)
        for l in ("de", "el", "tr"):
            if v in "AB":
                for i, t in enumerate(T[l]): P[f"{v}_{l}{i}"] = (l, t, None, v, False)
    for v in "AB":                                                   # control: description only, nothing frozen
        for i, t in enumerate(T["en"]): P[f"{v}_free{i}"] = ("en", t, V[v], None, False)
    for i, t in enumerate(T["mk"]): P[f"A_mkfree{i}"] = ("mk", t, V["A"], None, False)
    return P


def make():
    import soundfile as sf, torch                                    # voxcpm 2.0.3 has no seed option (the README shows one), so seed PyTorch
    from voxcpm import VoxCPM
    m = VoxCPM.from_pretrained(MODEL, load_denoiser=False, optimize=False); sr = m.tts_model.sample_rate; print("loaded", sr, flush=True)
    def say(dst, text, seed, **k):
        if os.path.exists(dst): return
        t0 = time.time(); torch.manual_seed(seed); w = m.generate(text=text, cfg_value=2.0, inference_timesteps=10, **k); sf.write(dst, w, sr, subtype="FLOAT"); print(os.path.basename(dst), f"{len(w)/sr:.1f}s in {time.time()-t0:.1f}s", flush=True)
    for v, d in V.items():
        for s in (11, 12, 13): say(f"{W}/design_{v}{s}.wav", f"({d}){T['ref']}", s)
    if not os.path.exists(f"{W}/ref.json"):                          # freeze: cleanest words, then the loudest take (a quiet reference makes every later line quiet). The owner may choose another
        a = asr(); pk = lambda f: float(abs(sf.read(f)[0]).max()); D = lambda v, s: f"{W}/design_{v}{s}.wav"
        R = {v: sorted((round(wer(T["ref"], a(D(v, s), "en")), 3), -round(pk(D(v, s)), 3), s) for s in (11, 12, 13)) for v in V}; json.dump(R, open(f"{W}/ref.json", "w")); print(R, flush=True); del a
    R = json.load(open(f"{W}/ref.json")); ref = {v: f"{W}/ref_{v}.wav" for v in V}
    for v in V: x, r = sf.read(f"{W}/design_{v}{R[v][0][2]}.wav"); sf.write(ref[v], x * .7 / abs(x).max(), r, subtype="FLOAT")
    for k, (l, t, d, v, u) in plan().items():
        o = {} if not v else {"reference_wav_path": ref[v]} | ({"prompt_wav_path": ref[v], "prompt_text": T["ref"]} if u else {}); say(f"{W}/{k}.wav", f"({d}){t}" if d else t, 1000 + zlib.crc32(k.encode()) % 9000, **o)
    print("MAKE_DONE", flush=True)


def score():
    import torch, torchaudio
    from speechbrain.inference.speaker import EncoderClassifier
    e = EncoderClassifier.from_hparams("speechbrain/spkrec-ecapa-voxceleb", savedir=f"{W}/ecapa", run_opts={"device": "cuda"}); a = asr(); import soundfile as sf
    def emb(p): x, sr = sf.read(p, dtype="float32"); x = torchaudio.functional.resample(torch.tensor(x).reshape(1, -1), sr, 16000); return torch.nn.functional.normalize(e.encode_batch(x)[0, 0], dim=0), x.shape[1] / 16000
    ref = {v: emb(f"{W}/ref_{v}.wav")[0] for v in V}; S = {"cross": {a1 + b: round(float(ref[a1] @ ref[b]), 3) for a1 in V for b in V if a1 < b}, "clips": {}}
    for k, (l, t, d, v, u) in plan().items():
        x, sec = emb(f"{W}/{k}.wav"); pk = float(abs(sf.read(f"{W}/{k}.wav")[0]).max()); h = a(f"{W}/{k}.wav", l); S["clips"][k] = {"lang": l, "sec": round(sec, 2), "peak": round(pk, 3), "same_voice": round(float(x @ ref[v or k[0]]), 3), "wer": round(wer(t, h), 3), "text": t, "heard": h}
    S["take_spread"] = {v: [round(float(emb(f"{W}/design_{v}{s}.wav")[0] @ ref[v]), 3) for s in (11, 12, 13)] for v in V}
    json.dump(S, open(f"{W}/scores.json", "w"), indent=1, ensure_ascii=False); print("SCORE_DONE", flush=True)


if __name__ == "__main__": {"make": make, "score": score}[sys.argv[1]]()
