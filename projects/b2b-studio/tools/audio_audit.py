#!/usr/bin/env python3
"""Find speech and volume dips in sound files (owner rule: music only, one steady bed; VIDEO_STANDARD_PRACTICE.md section 0b).
  audio_audit.py <out.jsonl> <files...>      needs ffmpeg, silero-vad, onnxruntime
speech = seconds of voice (silero-vad; words under 0.4 s are not counted, qa_gate.py counts from 0.25 s since 2 Jan 2027; sung words can count as speech).
dips   = stretches of 1 s or more, at least 8 dB under the median level, away from the first 2 s and the last 6 s (fade and outro).
A quiet passage in the music is also reported as a dip, so listen before changing a film."""
import sys, json, subprocess, os
import numpy as np, torch
from concurrent.futures import ProcessPoolExecutor
SR = 16000
def one(p):
    torch.set_num_threads(1)
    from silero_vad import load_silero_vad, get_speech_timestamps
    global M
    if "M" not in globals(): M = load_silero_vad(onnx=True)
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-map", "0:a:0", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(b, np.float32).copy()
    if len(x) < SR: return {"f": os.path.basename(p), "err": "no sound decoded"}
    sp = sum(t["end"] - t["start"] for t in get_speech_timestamps(torch.from_numpy(x), M, sampling_rate=SR, threshold=0.5, min_speech_duration_ms=400)) / SR
    h = SR // 4; n = len(x) // h; db = 10 * np.log10((x[:n * h].reshape(n, h) ** 2).mean(1) + 1e-10)
    db = np.convolve(db, np.ones(3) / 3, "same"); mid = db[8:max(9, n - 24)]; med = float(np.median(mid)); low = mid < med - 8
    dips, s = [], None
    for i, v in enumerate(list(low) + [False]):
        if v and s is None: s = i
        if not v and s is not None:
            if i - s >= 4: dips.append([round((s + 8) / 4, 1), round((i + 8) / 4, 1)])
            s = None
    return {"f": os.path.basename(p), "dur": round(len(x) / SR, 1), "speech": round(sp, 1), "median_db": round(med, 1), "dips": dips}
if __name__ == "__main__":
    with ProcessPoolExecutor(os.cpu_count()) as ex, open(sys.argv[1], "w") as o:
        for r in ex.map(one, sys.argv[2:], chunksize=4): o.write(json.dumps(r) + "\n")
