"""Original, computed ambient bed (no samples, so no licence question). Placeholder for technical films. ambient_bed.py SECONDS OUT.wav"""
import sys, wave, numpy as np
D = float(sys.argv[1]); R = 48000; n = int(D * R); t = np.arange(n) / R; rng = np.random.default_rng(3); L = np.zeros((n, 2))
CH = [(110, 164.81, 220, 277.18, 329.63), (92.5, 138.59, 220, 277.18, 329.63), (73.42, 146.83, 220, 293.66, 369.99), (82.41, 164.81, 246.94, 293.66, 415.3)]; STEP = 5.5
for k in range(int(D / STEP) + 1):                                      # slow chords, each fading into the next
    x = (t - k * STEP + 1.2) / (STEP + 2.4); env = np.where((x > 0) & (x < 1), np.sin(np.pi * np.clip(x, 0, 1)) ** 1.2, 0)
    for f in CH[k % 4]:
        for c in (0, 1):
            for h, a in ((1, 1), (2, .28), (3, .10)): L[:, c] += env * a * np.sin(2 * np.pi * f * h * (1 + rng.uniform(-.0015, .0015)) * t + rng.uniform(0, 6.28)) * (150 / f) ** .5
for k in range(int(D / .6875)):                                         # soft bell notes on top
    s = int(k * .6875 * R); f = CH[int(k * .6875 / STEP) % 4][2 + k * 2 % 3] * 2; m = min(n - s, int(2.2 * R)); u = np.arange(m) / R; b = np.sin(2 * np.pi * f * u) * np.exp(-u * 2.6) * np.minimum(1, u / .02) * .35; p = .5 + .35 * np.sin(k * 1.7); L[s:s + m] += b[:, None] * (1 - p, p)
W = L.copy()
for d, g in ((.137, .35), (.211, .28), (.347, .22), (.489, .15)): q = int(d * R); W[q:] += L[:-q, ::-1] * g
W *= np.minimum(1, np.minimum(t / 1.2, (D - t) / 2.0))[:, None]; W *= .5 / abs(W).max()
w = wave.open(sys.argv[2], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((W * 32767).astype("<i2").tobytes())
