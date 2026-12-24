#!/usr/bin/env python3
"""Tall looping GIF used as the background of the whole email text area (Apple Mail, iOS, Gmail web/app mostly; Outlook desktop and light mode fall back to a solid colour).
Email cannot do fixed or scroll-linked backgrounds: the picture scrolls WITH the text. Scenes come from the BD showreel (motion/.cache/showreel.mp4).
usage: make_bg.py --out bg.gif --cuts 21.2,22.4 [--seg 0.6] [--fade 0.4] [--w 480] [--h 900] [--fps 5] [--colors 40]"""
import argparse, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
a = argparse.ArgumentParser(); a.add_argument("--out", required=True); a.add_argument("--cuts", required=True); a.add_argument("--seg", type=float, default=0.6)
a.add_argument("--fade", type=float, default=0.4); a.add_argument("--w", type=int, default=420); a.add_argument("--h", type=int, default=800)
a.add_argument("--fps", type=int, default=4); a.add_argument("--colors", type=int, default=32); a.add_argument("--src", default=os.path.join(HERE, ".cache", "showreel.mp4"))
o = a.parse_args(); cuts = [float(x) for x in o.cuts.split(",")]; n = len(cuts); dur = o.seg + o.fade
inp, fc = [], []
for i, t in enumerate(cuts):
    inp += ["-ss", str(t), "-t", str(dur), "-i", o.src]
    fc.append(f"[{i}:v]fps={o.fps},scale=-2:{o.h},crop={o.w}:{o.h},format=yuv420p,setsar=1[v{i}]")
cur = "v0"
for i in range(1, n):
    fc.append(f"[{cur}][v{i}]xfade=transition=fade:duration={o.fade}:offset={round(i * o.seg, 3)}[x{i}]"); cur = f"x{i}"
fc.append(f"[{cur}]split[a][b];[a]palettegen=max_colors={o.colors}:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle[out]")
subprocess.run(["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", ";".join(fc), "-map", "[out]", "-loop", "0", o.out], check=True)
print(f"bg -> {o.out} {os.path.getsize(o.out)//1024} KB")
