# Multi-language HLS (owner 2026-11-28): one language-neutral picture (FLANG=xx cut) + one voice/music track per language.
#   <out>/<id>[_9x16]/master.m3u8 -> v0/v1/v2 (720p/480p/360p video only, 9:16: 1080/720/480 high) + a_mk / a_en / a_zh (AAC 160k)
# The player (vplay.js) picks the page's language track and shows a language button.
#   python3 pack_multilang.py <xx dir> <dir with <id>_<lang>[_9x16].mp4 per language or a URL template> <out> [ids...]
import os, sys, subprocess, json
XX, OUT = sys.argv[1], sys.argv[3]; SRC = json.loads(sys.argv[2])   # {"mk": "https://…/v2/f/{name}.mp4", "en": "/…/fm_en/{name}_en.mp4", …}
NAMES = {"mk": "Македонски", "en": "English", "zh": "中文", "sr": "Srpski", "sq": "Shqip", "sl": "Slovenščina", "hr": "Hrvatski", "bg": "Български"}
ONLY = set(sys.argv[4:])
def run(a): subprocess.run(a, check=True)
def pack(fid, vert):
    name = fid + ("_9x16" if vert else ""); src = f"{XX}/{fid}_xx{'_9x16' if vert else ''}.mp4"; out = f"{OUT}/{name}"
    if os.path.exists(f"{out}/master.m3u8"): return "exists"
    os.makedirs(out, exist_ok=True); langs = list(SRC)
    ins = ["-i", src]
    for L in langs: ins += ["-i", SRC[L].format(name=name, id=fid, sfx="_9x16" if vert else "")]
    sizes = [(1080, 1920), (720, 1280), (480, 854)] if vert else [(1280, 720), (854, 480), (640, 360)]
    rates = ["2400k", "1300k", "700k"] if vert else ["1600k", "850k", "450k"]
    fc = "[0:v]split=3[s0][s1][s2];" + ";".join(f"[s{i}]scale={w}:{h}[v{i}]" for i, (w, h) in enumerate(sizes))
    maps = sum([["-map", f"[v{i}]"] for i in range(3)], []) + sum([["-map", f"{k + 1}:a:0"] for k in range(len(langs))], [])
    enc = []
    for i in range(3): enc += [f"-c:v:{i}", "libx264", f"-b:v:{i}", rates[i], f"-maxrate:v:{i}", rates[i], f"-bufsize:v:{i}", rates[i]]
    enc += ["-preset", "medium", "-profile:v", "main", "-g", "48", "-keyint_min", "48", "-sc_threshold", "0", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-ar", "48000"]
    vsm = " ".join(f"v:{i},agroup:aud,name:v{i}" for i in range(3)) + " " + " ".join(
        f"a:{k},agroup:aud,language:{L},name:a_{L}{',default:yes' if k == 0 else ''}" for k, L in enumerate(langs))
    run(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", fc] + maps + enc +
        ["-f", "hls", "-hls_time", "4", "-hls_playlist_type", "vod", "-hls_segment_filename", f"{out}/%v/s%03d.ts",
         "-master_pl_name", "master.m3u8", "-var_stream_map", vsm, f"{out}/%v/index.m3u8"])
    import re
    m = open(f"{out}/master.m3u8").read()   # readable language names in the menu
    m = re.sub(r'NAME="[^"]*"(,DEFAULT=\w+,LANGUAGE="(\w+)")', lambda x: f'NAME="{NAMES.get(x.group(2), x.group(2))}"{x.group(1)}', m)
    open(f"{out}/master.m3u8", "w").write(m)
    return "ok"
if __name__ == "__main__":
    ids = sorted({f[:-7] for f in os.listdir(XX) if f.endswith("_xx.mp4")})
    for fid in ids:
        if ONLY and fid not in ONLY: continue
        for vert in (False, True):
            try: print(fid, vert, pack(fid, vert), flush=True)
            except Exception as e: print(fid, vert, "FAIL", str(e)[-300:], flush=True)
