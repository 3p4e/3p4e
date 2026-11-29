# Multi-language versions of the older showcase films (sector_*, timelapse_*, showreel_macedonian_industry), owner rule:
# no Macedonian voice on non-MK pages. These films were mixed by cut/music_mix.py (library track from music/ace_final from 0 s,
# volume 0.16, 0.8 s fade-in, 2.5 s fade-out, voice-ducked) so the English mix is rebuilt the same way:
#   <out>/<id>_xx.mp4  picture up to the old end card + the neutral two-line brand card (sector_ml.neutral_card)
#   <out>/<id>_mk.m4a  the published audio
#   <out>/<id>_en.m4a  same music + Kokoro English lines (subtitles/translations.json "en") at the Macedonian lines' start times (subtitles/timing.json)
#   python3 legacy_ml.py <published mp4 dir> <out dir> <ids...>      (then r2/sector_ml_deploy.sh packs and swaps everything in <out>)
import os, re, sys, json, subprocess
import soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
S = "/tmp/claude-0/-home-user-3p4e/50442171-da10-52d9-9948-b5cc07f6bc8a/scratchpad"
PUB, OUT, IDS = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3:]
os.makedirs(OUT, exist_ok=True); T = f"{OUT}/tmp_legacy"; os.makedirs(T, exist_ok=True)
FH = f"{S}/brand/fonts/Oswald-600.ttf"; FR = f"{S}/brand/fonts/Oswald-400.ttf"
ENC = ["-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "24"]
TM = json.load(open(f"{ROOT}/subtitles/timing.json", encoding="utf-8")); TR = json.load(open(f"{ROOT}/subtitles/translations.json", encoding="utf-8"))
MM = open(f"{ROOT}/cut/music_mix.py", encoding="utf-8").read()
NAMES = dict(zip("FAM CORP CON AUTO LUX IND UP SHOW".split(),
             "1_family 2_corporate 3_construction 4_automotive 5_luxury 6_industrial 7_upbeat 8_showreel".split()))
FEMALE = {m.group(1) for m in re.finditer(r'\("(\w+)","\w\w","Kore"', open(f"{ROOT}/vo/batch2.py", encoding="utf-8").read())}
def run(a): subprocess.run(a, check=True)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
def card_start(src, total):
    for pic in (0.93, 0.85):
        r = subprocess.run(["ffmpeg", "-nostdin", "-i", src, "-vf", f"blackdetect=d=1.0:pix_th=0.16:pic_th={pic}", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
        segs = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r)]
        segs = [x for x in segs if x[1] >= total - 0.15 and x[0] > total * 0.45]
        if segs: return segs[0][0]
    return None
def neutral_card(W, H, d, out):
    v = H > W; cy = H // 2 - (30 if v else 20)
    L = [(FH, "BIG DOGMA", 84 if v else 72, "white", cy, .15), (FR, "AI STUDIO | MK", 40 if v else 32, "0xf2c14e", cy + (110 if v else 88), .5),
         (FR, "AI-generated video", 26 if v else 20, "0x9a9a9a", H - (120 if v else 40), .3)]
    vf = ",".join(f"drawtext=fontfile={ft}:text='{t}':fontsize={s}:fontcolor={c}:x=(w-tw)/2:y={y}:alpha='min(1,max(0,(t-{a})/0.3))'" for ft, t, s, c, y, a in L)
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x0b0b0d:s={W}x{H}:r=24:d={d:.2f}", "-vf", f"drawbox=x=(iw-160)/2:y={cy - 34}:w=160:h=4:color=0xf2c14e:t=fill,{vf}", "-an"] + ENC + [out])
K = None
def one(fid):
    global K
    src = f"{PUB}/{fid}.mp4"
    if not os.path.exists(src): return "no published film"
    m = re.search(r'"%s": (\w+)' % fid, MM); track = f"{S}/music/ace_final/{NAMES[m.group(1)]}.mp3" if m else None
    lines = TR.get(fid, {}).get("en") or []; starts = [l["t0"] for l in TM.get(fid, {}).get("lines", [])]
    if not track or not os.path.exists(track) or not lines or len(lines) != len(starts): return "missing music/lines"
    total = dur(src); cs = card_start(src, total)
    if cs is None: cs = max(total * 0.6, total - 4.0)   # no dark card found: keep the last 4 s as the card
    W, H = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split(","))
    head, card = f"{T}/{fid}_h.mp4", f"{T}/{fid}_c.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-t", f"{cs:.3f}", "-an", "-vf", f"scale={W}:{H}"] + ENC + [head]); neutral_card(W, H, total - cs, card)
    lst = f"{T}/{fid}.txt"; open(lst, "w").write(f"file '{head}'\nfile '{card}'\n")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", f"{OUT}/{fid}_xx.mp4"])
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-c:a", "aac", "-b:a", "160k", f"{OUT}/{fid}_mk.m4a"])
    K = K or Kokoro(f"{S}/work/kk/kokoro-v1.0.int8.onnx", f"{S}/work/kk/voices-v1.0.bin")
    voice = "af_heart" if fid in FEMALE else "am_michael"; wavs = []
    for i, txt in enumerate(lines):
        a, sr = K.create(txt, voice=voice, speed=0.95, lang="en-us"); w = f"{T}/{fid}_e{i}.wav"; sf.write(w, a, sr)
        room = (starts[i + 1] if i + 1 < len(starts) else total - 0.8) - starts[i] - 0.25   # must end before the next line / the film end
        d = len(a) / sr
        if d > room > 0:
            w2 = f"{T}/{fid}_f{i}.wav"; run(["ffmpeg", "-v", "error", "-y", "-i", w, "-af", f"atempo={min(1.3, d / room):.3f}", w2]); w = w2
        wavs.append(w)
    fo = max(0.0, total - 2.5)
    fc = [f"[{i + 1}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(s * 1000)}|{int(s * 1000)}[l{i}]" for i, s in enumerate(starts)]
    fc.append("".join(f"[l{i}]" for i in range(len(wavs))) + f"amix=inputs={len(wavs)}:normalize=0,apad=whole_dur={total:.2f},asplit=2[vo][key]")
    fc.append(f"[0:a]aloop=loop=-1:size=2e9,atrim=0:{total:.2f},volume=0.16,afade=t=in:st=0:d=0.8,afade=t=out:st={fo:.2f}:d=2.5,aformat=sample_rates=48000:channel_layouts=stereo[m]")
    fc.append("[m][key]sidechaincompress=threshold=0.02:ratio=6:attack=20:release=400[md]")
    fc.append(f"[vo][md]amix=inputs=2:duration=first:normalize=0,atrim=0:{total:.2f},loudnorm=I=-16:TP=-1.5[a]")
    run(["ffmpeg", "-v", "error", "-y", "-i", track] + sum([["-i", w] for w in wavs], []) + ["-filter_complex", ";".join(fc), "-map", "[a]", "-ar", "48000", "-c:a", "aac", "-b:a", "160k", f"{OUT}/{fid}_en.m4a"])
    for f in os.listdir(T):
        if f.startswith(fid): os.remove(f"{T}/{f}")
    return f"OK {total:.1f}s card at {cs:.1f}s voice {voice}"
for fid in IDS: print(fid, one(fid), flush=True)
