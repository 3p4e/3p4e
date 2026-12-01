#!/usr/bin/env python3
"""AZ reel beat cut: full-screen shots cut on the music beat, 0.3 s fade to black at the end so it loops into shot 1.
No captions, no studio card, no split screen.
usage: reel_cut.py <clips dir> <music.wav> <out.mp4>   (edit SHOTS: (clip, start s, length in beats))"""
import subprocess, sys
D, MUS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
B, PHASE, W, H = 0.41, 0.23, 1080, 1920          # beat length and first-beat offset of the music
SHOTS = [("ign_lit.mp4", 0.0, 6), ("low_lit.mp4", 0.0, 4), ("spin_w_cut.mp4", 0.0, 8), ("stare_crop.mp4", 0.0, 6), ("low_pose.mp4", 0.0, 5)]
ins, fc, t = [], [], 0.0
for i, (f, ss, nb) in enumerate(SHOTS):
    t1 = round((t + nb * B) * 24) / 24; d = t1 - t; t = t1
    ins += ["-ss", str(ss), "-t", f"{d:.4f}", "-i", f"{D}/{f}"]
    fc.append(f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=24,setsar=1,trim=duration={d:.4f},setpts=PTS-STARTPTS[v{i}]")
n = len(SHOTS)
fc.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,fade=t=out:st={t - 0.3:.3f}:d=0.3[v]")
fc.append(f"[{n}:a]atrim={PHASE}:{PHASE + t:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.1,afade=t=out:st={t - 0.8:.3f}:d=0.8,loudnorm=I=-15:TP=-1.5[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-i", MUS, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "19",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", OUT], check=True)
print(OUT, round(t, 2), "s")
