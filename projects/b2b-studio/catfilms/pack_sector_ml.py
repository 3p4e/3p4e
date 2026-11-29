# Multi-language HLS for the sector films: <xx>/<id>_xx.mp4 (picture) + <xx>/<id>_<lang>.m4a per language
#   -> <out>/<id>/master.m3u8 with v0/v1/v2 (720/480/360p, 9:16: 1080/720/480 high) and one audio group a_<lang> (player picks the page language)
#   python3 pack_sector_ml.py <dir with *_xx.mp4 and *_<lang>.m4a> <out> mk,en [ids...]
import os, sys, re, subprocess
XX, OUT, LANGS = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3].split(","); ONLY = set(sys.argv[4:])
NAMES = {"mk": "Македонски", "en": "English", "zh": "中文", "sr": "Srpski", "sq": "Shqip", "sl": "Slovenščina", "hr": "Hrvatski", "bg": "Български"}
def run(a): subprocess.run(a, check=True)
def size(f):
    w, h = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().split(","); return int(w), int(h)
def pack(fid):
    src = f"{XX}/{fid}_xx.mp4"; out = f"{OUT}/{fid}"
    if os.path.exists(f"{out}/master.m3u8"): return "exists"
    if not all(os.path.exists(f"{XX}/{fid}_{L}.m4a") for L in LANGS): return "missing audio"
    os.makedirs(out, exist_ok=True); w, h = size(src); vert = h > w
    sizes = [(1080, 1920), (720, 1280), (480, 854)] if vert else [(1280, 720), (854, 480), (640, 360)]
    if vert and w < 1080: sizes = [(720, 1280), (540, 960), (360, 640)]
    rates = ["2400k", "1300k", "700k"] if vert else ["1600k", "850k", "450k"]
    if vert and w < 1080: rates = ["1500k", "900k", "500k"]
    ins = ["-i", src] + sum([["-i", f"{XX}/{fid}_{L}.m4a"] for L in LANGS], [])
    fc = "[0:v]split=3[s0][s1][s2];" + ";".join(f"[s{i}]scale={a}:{b}[v{i}]" for i, (a, b) in enumerate(sizes))
    maps = sum([["-map", f"[v{i}]"] for i in range(3)], []) + sum([["-map", f"{k + 1}:a:0"] for k in range(len(LANGS))], [])
    enc = []
    for i in range(3): enc += [f"-c:v:{i}", "libx264", f"-b:v:{i}", rates[i], f"-maxrate:v:{i}", rates[i], f"-bufsize:v:{i}", rates[i]]
    enc += ["-preset", "medium", "-profile:v", "main", "-g", "48", "-keyint_min", "48", "-sc_threshold", "0", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-ar", "48000"]
    vsm = " ".join(f"v:{i},agroup:aud,name:v{i}" for i in range(3)) + " " + " ".join(f"a:{k},agroup:aud,language:{L},name:a_{L}{',default:yes' if k == 0 else ''}" for k, L in enumerate(LANGS))
    run(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", fc] + maps + enc + ["-f", "hls", "-hls_time", "4", "-hls_playlist_type", "vod", "-hls_segment_filename", f"{out}/%v/s%03d.ts", "-master_pl_name", "master.m3u8", "-var_stream_map", vsm, f"{out}/%v/index.m3u8"])
    m = open(f"{out}/master.m3u8").read()
    m = re.sub(r'NAME="[^"]*"(,DEFAULT=\w+,LANGUAGE="(\w+)")', lambda x: f'NAME="{NAMES.get(x.group(2), x.group(2))}"{x.group(1)}', m)
    open(f"{out}/master.m3u8", "w").write(m); return "ok"
ids = sorted(f[:-7] for f in os.listdir(XX) if f.endswith("_xx.mp4"))
for fid in ids:
    if ONLY and fid not in ONLY: continue
    try: print(fid, pack(fid), flush=True)
    except Exception as e: print(fid, "FAIL", str(e)[-200:], flush=True)
