#!/usr/bin/env python3
"""Mix the film's sound: Lyria score + BigSoundBank effects (CC0) + Gemini voices, laid on the finished picture (video stream is copied).
  mix.py film.mp4 [--take 3]   -> out/vasilisa_32_mk.mp4 (voices) and out/vasilisa_32_me.mp4 (music and effects only)
  mix.py film.mp4 --voices DIR --name en   -> only out/vasilisa_32_en.mp4, from DIR/picked.json + 21 WAV files (see SPEECH_HANDOFF.md); these are never sped up"""
import argparse, json, os, subprocess
import numpy as np
R = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); W = f"{R}/work/sound"; SR = 48000
ap = argparse.ArgumentParser(); ap.add_argument("film"); ap.add_argument("--take", default="3"); ap.add_argument("--voices"); ap.add_argument("--name", default="mk"); a = ap.parse_args()
if a.voices and a.name in ("mk", "me"): raise SystemExit("give the other language its own --name, for example en")
def load(f, ss=0, t=None, af=None):
    c = ["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(t)] if t else []) + ["-i", f] + (["-af", af] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64).copy()
D = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=duration", "-of", "csv=p=0", a.film], capture_output=True, text=True).stdout.strip().strip(",")); N = int(D * SR)
db = lambda x: 10 ** (x / 20)
def level(x):
    k = SR // 20; m = np.sqrt((x[:len(x) // k * k].reshape(-1, k, 2) ** 2).mean(axis=(1, 2)) + 1e-12); return max(np.percentile(m, 90), m.max() * .6)   # short calls in silence must not be blown up
def put(bus, x, t, gain=1.0, fi=.02, fo=.05, pan=0):
    n = len(x); i, o = min(int(fi * SR), n), min(int(fo * SR), n); x = x * gain; x[:i] *= np.linspace(0, 1, i)[:, None]; x[n - o:] *= np.linspace(1, 0, o)[:, None]
    x[:, 0] *= min(1, 1 - pan); x[:, 1] *= min(1, 1 + pan); s = int(t * SR); e = min(N, s + n); bus[s:e] += x[:e - s]
# effect file, film time, seconds, start inside the file, loudness (dB), fade in, fade out, pan, ffmpeg filter
LOW = "lowpass=f=900"
FX = [("0147", 0, 7, 5, -36, .8, 1.5, 0, None), ("0585", 1.0, 2.8, 0, -34, .5, .8, -.3, None), ("0610", .7, 3.0, 9, -37, .6, .6, -.3, "lowpass=f=2500"),   # snow, sledge
 ("2857", 3.7, 12.9, 2, -40, .6, .8, .2, LOW), ("0135", 16.7, 6, 14, -38, .05, 3, .3, "lowpass=f=1500"), ("1714", 16.4, 4.2, 10, -33, .5, .6, 0, None),       # sickroom, far bell, empty house
 ("0147", 20.3, 3.3, 20, -36, .4, .4, 0, None), ("0306", 20.5, 2.2, 0, -36, .05, .4, .3, None), ("0165", 21.6, 2, 1, -33, .1, .4, .2, None),                       # the three arrive
 ("2857", 23.5, 4.2, 15, -35, .3, .3, 0, None), ("3363", 27.7, 3.1, 0, -30, .1, .3, -.1, None), ("0543", 28.1, 2.4, 4, -39, .1, .4, .1, "lowpass=f=1800"),        # contempt, chores in the snow
 ("2857", 30.8, 6.3, 22, -34, .3, .4, 0, None), ("0585", 35.2, 2.2, 9, -40, .3, 1, .5, "lowpass=f=3000"),                                                            # sharp words, farewell
 ("1051", 37.1, 10.3, 0, -34, .8, .8, 0, None), ("0956", 38.4, 1.8, 0, -36, .05, .3, .5, None), ("1763", 43.4, 1, 0, -36, .02, .2, -.5, None),                      # forest edge
 ("2857", 47.4, 3.9, 30, -36, .3, .15, 0, LOW), ("1695", 51.15, 2.1, 0, -25, .01, .5, 0, None), ("1714", 51.3, 6.6, 30, -34, .8, .4, 0, None),                       # the plan, the fire dies
 ("0306", 58.0, 2.4, 2, -34, .1, .6, .3, None), ("3363", 59.6, 1.6, 6, -31, .1, .3, .1, None),                                                                        # she leaves
 ("1051", 60.9, 26, 8, -32, .8, 1, 0, None), ("0137", 61.3, 6, 0, -31, .2, .4, 0, None), ("1300", 64.4, 1.2, 0, -28, .01, .1, -.7, None), ("1299", 65.3, 2.4, 2, -30, .01, .2, .7, None), ("1764", 66.1, 1.2, 4.6, -33, .1, .3, .6, None),
 ("3426", 70.0, 4.4, 0, -25, .3, .6, 0, "asetrate=28800,aresample=48000"), ("0539", 72.2, 2.2, 11, -31, .05, .4, .1, "asetrate=36000,aresample=48000"),              # the hut stands up
 ("0243", 74.4, .83, 0, -26, .01, .2, 0, "lowpass=f=300"), ("0243", 75.5, .83, 0, -25, .01, .2, 0, "lowpass=f=300"), ("0243", 76.4, .83, 0, -24, .01, .2, 0, "lowpass=f=300"),
 ("0596", 77.6, 2.2, .4, -31, .05, .3, .4, None), ("0137", 79.9, .9, 8, -33, .05, .2, 0, None),                                                                       # bones
 ("0095", 81.0, 1.2, 4.5, -21, .01, .2, 0, None), ("0306", 83.72, 4.2, .2, -24, .05, 1, 0, "asetrate=40800,aresample=48000"),                                        # knocks, the door opens
 ("1051", 86.9, 7.4, 2, -35, .5, .6, 0, None), ("0491", 94.3, 2.7, 1, -33, .2, .3, -.4, None), ("2857", 94.3, 23, 3, -36, .4, .4, -.2, None),                         # yard, cauldron
 ("0163", 97.0, 3.5, 2, -30, .1, .3, .2, None), ("0201", 100.7, 2.8, .9, -31, .05, .4, 0, None), ("0163", 107.3, 3, 7, -33, .1, .4, -.2, None),                       # sweeping, grain
 ("0378", 110.6, 1.6, 6, -31, .02, .3, 0, None), ("0306", 111.6, 1.6, 3, -34, .05, .3, 0, None), ("2857", 117.1, 3.2, 28, -36, .3, .3, 0, None),                      # the chest
 ("1051", 120.3, 4.3, 0, -33, .4, .5, 0, None), ("0137", 120.4, 4, 9, -32, .1, .3, 0, None), ("1714", 124.4, 6.3, 5, -34, .5, .1, 0, None),
 ("0573", 130.45, .7, 1.2, -22, .02, .3, 0, "asetrate=36000,aresample=48000"), ("3113", 130.7, 4, 1.2, -22, .01, 1.5, 0, "lowpass=f=1200"),                           # the light
 ("1843", 134.8, 3.7, 4, -27, .05, .4, 0, None), ("1345", 134.9, 3.4, 2, -34, .1, .5, 0, None),                                                                        # flight
 ("3574", 138.6, 3.5, 5, -33, .4, .8, .2, None), ("0135", 138.8, 4, 0, -35, .02, 1.5, -.4, None), ("0008", 146.8, 2.6, 0, -36, .1, .3, .1, None), ("0013", 147.5, 4.6, 2, -36, .2, .4, 0, None), ("3574", 142, 8, 30, -42, .6, .8, .5, "lowpass=f=3000"),
 ("0606", 152.7, 3.6, 0, -34, .1, .4, 0, "aecho=0.8:0.6:90|160:0.35|0.2"), ("1789", 156.5, 1.2, .3, -33, .02, .3, .4, None),                                           # palace, the cloth
 ("0019", 164.1, 7, 4, -31, .8, 2.5, 0, "aecho=0.8:0.6:70|130:0.3|0.2"), ("0147", 171.6, 6.2, 12, -36, 1.5, .3, 0, None), ("0135", 164.2, 9, 0, -31, .05, 4, .2, None)]
fx = np.zeros((N, 2))
for f, t, d, ss, g, fi, fo, pan, af in FX:
    x = load(f"{W}/sfx/{f}.mp3", ss, None if af and "asetrate" in af else d, af)[:int(d * SR)]; put(fx, x, t, db(g) / max(level(x), 1e-5), fi, fo, pan)
def shimmer(t, d, g, seed):   # the doll glows: soft high glass partials that drift
    r = np.random.default_rng(seed); n = int(d * SR); s = np.arange(n) / SR; x = np.zeros((n, 2))
    for k in range(14):
        f = 440 * 2 ** (r.choice([12, 15, 19, 24, 27, 31]) / 12) * (1 + r.normal(0, .002)); st = r.uniform(0, d * .6); e = np.where(s > st, np.exp(-(s - st) * 2.2) * np.minimum(1, (s - st) / .03), 0)
        x += (np.sin(2 * np.pi * f * s) * e)[:, None] * r.uniform(.2, 1, 2)
    put(fx, x, t, db(g) / max(level(x), 1e-5), .2, .6)
shimmer(67.4, 2.8, -34, 1); shimmer(100.8, 2.6, -36, 2); shimmer(113.6, 3.2, -31, 3); shimmer(168.6, 3.4, -35, 4); shimmer(174.2, 3.6, -33, 5)   # under the logo, after the last celesta notes
# music: own dynamics kept, plus a few hand moves
mu = load(f"{W}/score/score_{a.take}.wav"); mu = np.vstack([mu, np.zeros((max(0, N - len(mu)), 2))])[:N]
pts = [(0, 5), (17, 5), (21, 2), (56, 2), (60, 1), (79.4, 0), (80.2, -60), (83.9, -60), (84.6, 0), (130.55, 0), (130.75, 4), (134.5, 3), (137.5, 0), (157.9, 0), (158.3, -5), (159.7, -5), (160.3, 0), (D - 2.0, 0), (D, -60)]
mu *= db(np.interp(np.arange(N) / SR, *zip(*pts)))[:, None]; mu *= db(-18.5) / np.sqrt((mu ** 2).mean() * 2) * 1.0
# voices
P = json.load(open(f"{R}/sound/plan.json"))["lines"]; VD = a.voices or f"{W}/voice"; K = json.load(open(f"{VD}/picked.json")); vo = np.zeros((N, 2)); end = 0
miss = [i for i in range(len(P)) if str(i) not in K or not os.path.exists(f"{VD}/{K[str(i)]['file']}")]
if miss: raise SystemExit(f"voice files missing for lines {miss}")
for i, l in enumerate(P):
    k = K[str(i)]; room = l["end"] - l["start"]; sp = 1 if a.voices else min(1.1, max(1, k["dur"] / room)); x = load(f"{VD}/{k['file']}", af=f"atempo={sp:.3f}" + (",aecho=0.8:0.5:60:0.18" if l["who"] == "M" else ""))
    k["dur"] = len(x) / SR * (1 if a.voices else sp); t = max(l["start"], end + .25); put(vo, x, t, db({"M": 1, "T": 6}.get(l["who"], 2)), .01, .04); end = t + k["dur"] / sp
    print(f"{i:2d} {l['who']} {t:6.2f}-{end:6.2f} x{sp:.2f}" + ("  over its room by %.2f" % (end - l["end"]) if end > l["end"] + .05 else ""))
k = SR // 100; act = np.array([np.abs(vo[j:j + k]).max() > .01 for j in range(0, N, k)], float); g = np.zeros_like(act); v = 0
hold = np.convolve(act, np.ones(60), "same") > 0
for j, on in enumerate(hold): v += (on - v) * (.09 if on else .025); g[j] = v
duck = np.interp(np.arange(N) / k, np.arange(len(g)), g)[:, None]
TMP = os.environ.get("TMPDIR", "/tmp")
def out(x, name):
    f = f"{TMP}/{name}.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", f], input=x.astype(np.float32).tobytes(), check=True)
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; I = float(m.split("I:")[-1].split("LUFS")[0])
    o = f"{R}/out/vasilisa_32_{name}.mp4"
    if os.path.exists(o): os.replace(o, o[:-4] + ".prev.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.film, "-i", f, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"volume={-16 - I:.2f}dB,alimiter=limit=0.8:level=0:attack=3:release=80,aresample=48000", "-c:a", "aac", "-b:a", "256k", "-t", f"{D:.3f}", "-movflags", "+faststart", o], check=True); print(name, "was", I, "LUFS ->", o)
out(mu * db(-6.5 * duck) + fx * db(-4 * duck) + vo, a.name)
if not a.voices: out(mu + fx, "me")
np.savez_compressed(f"{W}/stems{'_' + a.name if a.voices else ''}.npz", mu=(mu * db(-6.5 * duck)).mean(1)[::6].astype(np.float32), fx=fx.mean(1)[::6].astype(np.float32), vo=vo.mean(1)[::6].astype(np.float32))
