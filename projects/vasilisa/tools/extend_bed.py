#!/usr/bin/env python3
"""Lengthen a music bed by repeating one passage, joined where the music is most alike, so that it keeps its own ending.
  extend_bed.py in.flac out.flac ADD_SECONDS [bpm]   (ADD is rounded to whole 4/4 bars, then tuned to the nearest beat-true lag)"""
import subprocess, sys
import numpy as np
SR = 44100
src, out, add, bpm = sys.argv[1], sys.argv[2], float(sys.argv[3]), float((sys.argv[4:] or [84])[0])
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
m = x.mean(1); H = 1024; W = 4096; n = (len(m) - W) // H; win = np.hanning(W); f = np.fft.rfftfreq(W, 1 / SR)
bins = np.clip(np.round(12 * np.log2(np.maximum(f, 1) / 55)), 0, 83).astype(int); use = (f > 55) & (f < 5000)
S = np.stack([np.bincount(bins[use], np.abs(np.fft.rfft(m[i * H:i * H + W] * win))[use], 84) for i in range(n)]); S = np.log1p(S)
S -= S.mean(1, keepdims=True); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9
bar = 240 / bpm; lag0 = round(add / bar) * bar; best = (-9,); w = int(4 * SR / H)
for lag in range(int((lag0 - .6) * SR / H), int((lag0 + .6) * SR / H)):
    sim = (S[lag:] * S[:-lag]).sum(1); c = np.convolve(sim, np.ones(w) / w, "valid")
    lo, hi = int(30 * SR / H), int(120 * SR / H); k = lo + int(np.argmax(c[lo:hi])); best = max(best, (float(c[k]), k, lag))
score, k, lag = best; mid = (k + w // 2) * H; L = lag * H
def seg(a, l): return m[a:a + l]
r = 2 * H; ref = seg(mid + L, 2 * SR); d = max(range(-r, r, 4), key=lambda o: float(np.dot(ref, seg(mid + o, 2 * SR)) / (np.linalg.norm(seg(mid + o, 2 * SR)) + 1e-9)))   # sample-level fit
a, b, X = mid + L, mid + d, int(1.0 * SR); t = np.linspace(0, np.pi / 2, X)[:, None].astype(np.float32)
y = np.concatenate([x[:a], x[a:a + X] * np.cos(t) + x[b:b + X] * np.sin(t), x[b + X:]])
y *= min(1, .89 / np.abs(y).max())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", out], input=y.astype(np.float32).tobytes(), check=True)
print(f"likeness {score:.3f}; at {a / SR:.2f} s jump back to {b / SR:.2f} s; {len(x) / SR:.1f} -> {len(y) / SR:.1f} s")
