#!/usr/bin/env python3
"""AZ energy-staff edit: lit motion-transfer shots placed at their reference times (part 1 then part 2), full screen,
one file per aspect. Each shot runs from its t0 to the next shot's t0 (short reference gaps are held on its last frame);
under it the original audio of part 1 [0, end of its last shot] and part 2 [0, end of its last shot].
usage: edit_mt.py <shots.json> <lit_dir> <p1_audio> <p2_audio> <out_dir>"""
import json, subprocess, sys

shots, lit, a1, a2, out = sys.argv[1:6]
S = json.load(open(shots)); FPS = 24
parts = {p: [s for s in S if s["src"] == p] for p in ("P1", "P2")}
dur = {}
for p, L in parts.items():
    for i, s in enumerate(L):
        end = L[i + 1]["t0"] if i + 1 < len(L) else s["t1"]
        dur[s["id"]] = end - s["t0"]
ends = {p: L[-1]["t1"] for p, L in parts.items()}
order = parts["P1"] + parts["P2"]
for asp, (W, H) in (("v", (704, 1280)), ("h", (1280, 704))):
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for s in order: cmd += ["-i", f"{lit}/{s['id']}_{asp}.mp4"]
    cmd += ["-i", a1, "-i", a2]
    fc = []
    for k, s in enumerate(order):
        n = round(dur[s["id"]] * FPS)
        fc.append(f"[{k}:v]fps={FPS},scale={W}:{H},setsar=1,tpad=stop_mode=clone:stop=60,trim=end_frame={n},setpts=PTS-STARTPTS[v{k}]")
    fc.append("".join(f"[v{k}]" for k in range(len(order))) + f"concat=n={len(order)}:v=1:a=0[v]")
    na = len(order)
    fc.append(f"[{na}:a]atrim=0:{ends['P1']},asetpts=PTS-STARTPTS[a1];[{na + 1}:a]atrim=0:{ends['P2']},asetpts=PTS-STARTPTS[a2];"
              f"[a1][a2]concat=n=2:v=0:a=1[a]")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "17", "-preset", "slow",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", f"{out}/az_energy_staff_{asp}.mp4"]
    subprocess.run(cmd, check=True)
    print("EDIT", asp, f"{out}/az_energy_staff_{asp}.mp4")
