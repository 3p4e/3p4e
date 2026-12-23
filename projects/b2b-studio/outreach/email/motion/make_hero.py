#!/usr/bin/env python3
"""Animated hero banner for BIG DOGMA emails: studio logo videos crossfading behind a 3D title. Output: an animated GIF (the only moving
image format that mail clients really play: Gmail, Apple Mail, iOS, Outlook.com/web; Outlook desktop shows frame 1, so frame 1 is a finished still).
usage: make_hero.py --title "text" --out hero.gif [--clips gold,frost_fire,plasma,chrome] [--w 600] [--h 264] [--seg 2.4] [--fade 0.6] [--fps 12]
       [--media DIR (folder with <clip>.mp4; default: download from bigdogma.tech/media/bd)] [--lang-eyebrow "AI STUDIO | MK"] [--max-kb 1800]
Needs ffmpeg, node + playwright (heading.mjs). Everything stays local."""
import argparse, os, subprocess, sys, tempfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CLIPS = "gold,frost_fire,plasma,chrome"          # picked 23 Dec 2026: signature gold first, then ice/fire, plasma, chrome

def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)

def get_clip(name, media, tmp):
    p = os.path.join(media or tmp, name + ".mp4")
    if not os.path.exists(p):
        urllib.request.urlretrieve(f"https://bigdogma.tech/media/bd/{name}.mp4", p)
    return p

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--title", required=True); a.add_argument("--out", required=True)
    a.add_argument("--clips", default=DEFAULT_CLIPS); a.add_argument("--w", type=int, default=600); a.add_argument("--h", type=int, default=264)
    a.add_argument("--seg", type=float, default=2.0); a.add_argument("--fade", type=float, default=0.6); a.add_argument("--fps", type=int, default=10)
    a.add_argument("--start", type=float, default=1.6, help="where in each clip to start (the logo is fully drawn by then)")
    a.add_argument("--colors", type=int, default=128); a.add_argument("--bayer", type=int, default=5); a.add_argument("--media"); a.add_argument("--max-kb", type=int, default=1800); a.add_argument("--title-w", type=int, default=255); a.add_argument("--title-size", type=int, default=25)
    o = a.parse_args()
    clips = o.clips.split(","); n = len(clips); W, H = o.w, o.h
    tmp = tempfile.mkdtemp(prefix="hero_")
    paths = [get_clip(c, o.media, tmp) for c in clips]
    title = os.path.join(tmp, "title.png")
    env = dict(os.environ, PLAYWRIGHT_PATH=os.environ.get("PLAYWRIGHT_PATH", "playwright"))
    run(["node", os.path.join(HERE, "heading.mjs"), o.title, title, "--w", str(o.title_w), "--size", str(o.title_size), "--depth", "4"], env=env, stdout=subprocess.DEVNULL)
    cw = 410                                               # the clip's right black margin is cropped; the logo then sits at x 280-560 of 600, the title owns x 14-270
    dur = o.seg + o.fade
    inputs, fc = [], []
    for i, p in enumerate(paths):
        inputs += ["-ss", str(o.start), "-t", str(dur), "-i", p]
        fc.append(f"[{i}:v]fps={o.fps},scale=-2:{H},crop={cw}:{H}:0:0,pad={W}:{H}:{W - cw}:0:black,format=yuv420p,setsar=1[v{i}]")
    cur = "v0"
    for i in range(1, n):   # every clip is seg+fade long; transition i starts at i*seg and lasts `fade`
        fc.append(f"[{cur}][v{i}]xfade=transition=fade:duration={o.fade}:offset={round(i * o.seg, 3)}[x{i}]"); cur = f"x{i}"
    inputs += ["-i", title]
    ti = n
    fc.append(f"[{ti}:v]scale={o.title_w}:-1[t]")
    fc.append(f"[{cur}][t]overlay=14:(H-h)/2:format=auto,split[a][b];[a]palettegen=max_colors={o.colors}:stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale={o.bayer}:diff_mode=rectangle[out]")
    total = n * o.seg + o.fade
    cmd = ["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[out]", "-loop", "0", o.out]
    run(cmd)
    kb = os.path.getsize(o.out) // 1024
    print(f"hero -> {o.out}  {W}x{H}  {total:.1f}s  {kb} KB" + ("   (OVER BUDGET: lower --fps/--w or shorten --seg)" if kb > o.max_kb else ""))
    return 0 if kb <= o.max_kb else 3

if __name__ == "__main__":
    sys.exit(main())
