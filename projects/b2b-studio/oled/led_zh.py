# Chinese voice for the 18 LED-maker films (zh pitch pages): Kokoro-82M Mandarin (misaki zh G2P), laid out exactly like cut_ledmakers.py
# (line k at k*step+0.4 s, step = (total-4)/clips, music 0.45, 2 s fade-out, loudnorm -14). Brand names stay out of the voice.
#   python3 led_zh.py <published led_*.mp4 dir> <music dir (<key>_<show|maker>.wav)> <out>
#   -> <out>/led_<key>_<t>_xx.mp4 (picture), _en.m4a (published audio), _zh.m4a       then catfilms/pack_sector_ml.py <out> <hls> en,zh
import os, sys, glob, subprocess
import soundfile as sf
from kokoro_onnx import Kokoro
from misaki import zh
S = "/tmp/claude-0/-home-user-3p4e/50442171-da10-52d9-9948-b5cc07f6bc8a/scratchpad"
PUB, MUS, OUT = (os.path.abspath(a) for a in sys.argv[1:4]); os.makedirs(OUT, exist_ok=True)
LINES = {"show": ["讲述故事的屏幕。", "从商店橱窗，到城市天际线。", "为您的屏幕量身打造的原创人工智能内容。"],
         "maker": ["走进工厂，每一颗灯珠都用心打磨。", "精心制造，测试，包装。", "光，为您定制。"]}
SLOT = {"show": [0, 1, 3], "maker": [0, 2, 4]}; CLIPS = {"show": 4, "maker": 5}
def run(a): subprocess.run(a, check=True)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
K = Kokoro(f"{S}/work/kk/kokoro-v1.0.int8.onnx", f"{S}/work/kk/voices-v1.0.bin"); G = zh.ZHG2P()
for src in sorted(glob.glob(f"{PUB}/led_*_*.mp4")):
    fid = os.path.basename(src)[:-4]; key, t = fid[4:].rsplit("_", 1)
    if os.path.exists(f"{OUT}/{fid}_zh.m4a"): continue
    total = dur(src); step = (total - 4) / CLIPS[t]; wavs = []
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-an", "-c:v", "copy", f"{OUT}/{fid}_xx.mp4"])
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-c:a", "aac", "-b:a", "160k", f"{OUT}/{fid}_en.m4a"])
    for i, line in enumerate(LINES[t]):
        ph, _ = G(line); a, sr = K.create(ph, voice="zm_yunjian", speed=1.0, is_phonemes=True, lang="z")
        w = f"{OUT}/{fid}_z{i}.wav"; sf.write(w, a, sr); wavs.append(w)
    am = "".join(f"[{i + 2}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int((k * step + 0.4) * 1000)}|{int((k * step + 0.4) * 1000)},volume=1.6[v{i}];" for i, k in enumerate(SLOT[t]))
    vm = "".join(f"[v{i}]" for i in range(len(wavs)))
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-i", f"{MUS}/{key}_{t}.wav"] + sum([["-i", w] for w in wavs], []) + ["-filter_complex",
         f"[1:a]atrim=0:{total},volume=0.45,afade=t=out:st={total - 2}:d=2[m];{am}{vm}amix=inputs={len(wavs)}:normalize=0[vo];[m][vo]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
         "-map", "[a]", "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}", f"{OUT}/{fid}_zh.m4a"])
    for w in wavs: os.remove(w)
    print(fid, round(total, 1), flush=True)
