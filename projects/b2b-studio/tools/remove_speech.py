#!/usr/bin/env python3
"""Remove speech (voice-over / dialogue) from every film the two sites serve: owner 2026-12-03, "only audio music in the videos from now on".

Runs ON the Mumbai server (no secrets). Re-runnable: new pitch pages uploaded later are fixed by running it again.
  python3 remove_speech.py                  # MP4s + HLS copies on the pitch site and the studio site (default roots)
  python3 remove_speech.py --dry-run        # report only
  python3 remove_speech.py --root DIR ...   # other roots (the HLS cache is always included so hard links stay shared)

How a voiced copy is recognised: its whole-file md5 or its audio-stream md5 (ffmpeg -c copy -f md5) is one of the voiced originals
listed in W/map.json. Each original audio stream has a music-only replacement W/clean_aud/<id>.m4a, made in the cloud container with
Demucs htdemucs (vocals stem dropped, drums+bass+other kept), loudness -16 LUFS / TP -1.5, AAC 160k 48 kHz, same length; every one
was checked with silero-vad. The picture is never re-encoded: video packets are stream-copied and their md5 is verified unchanged,
and the new audio is checked to sit at the same time offset as the old one (cross-correlation of the music bed).

MP4: every path sharing the old inode is re-pointed (link + atomic rename) to ONE new file, so the deduplication stays; identical new
outputs (-fflags +bitexact) are linked together too. Studio pages carry ?v=<md5[:10]> on media URLs (30-day browser cache): those
hashes are updated in the studio HTML/JS so browsers fetch the new file.
HLS (<dir>/hls/<name>/ next to <dir>/<name>.mp4): language renditions a_mk/a_en get the one music track (stream copy, the player's
language buttons keep working); muxed renditions v0..v2 get their video stream-copied with the music track (AAC at the old bitrate).
Folders that share files (hls_cache hard links) are rebuilt once and re-linked. master.m3u8 is touched so hls_build.sh keeps it.
Excluded (owner 4 Dec): Foton Macedonia keeps Macedonian speech, see EXCLUDE_DIRS / EXCLUDE_PAT.
Backups: B/aud_voiced_originals.tar (every original voiced audio stream), B/hls_orig/*.tar (original a_mk/a_en folders), the
manifest B/manifest.jsonl; the voiced masters stay untouched in /opt/bd_masters. Restore = remux the backed-up audio stream.
"""
import os, sys, re, json, hashlib, subprocess, time, argparse, shutil, tarfile, glob

W = "/opt/bd_work/speech"                          # map.json, clean_aud/, state.json
B = "/opt/bd_work/backup_speech_20261203"
STUDIO = "/opt/stacks/bigdogma-site/site"
PITCH = "/opt/stacks/ai-studio-pitch/site"
CACHE = "/opt/stacks/hls_cache"
ROOTS = [PITCH, STUDIO + "/films", STUDIO + "/media"]
# owner 4 Dec: Foton Macedonia keeps Macedonian speech. Never touch these pages / files (MP4 or HLS), on any re-run.
EXCLUDE_DIRS = ["t-VBa7D1O8SvJ2qM", "t-pjg2dGccmtOp4M"]   # Foton Motor / Foton Македонија pitch pages
EXCLUDE_PAT = re.compile(r"foton", re.I)                  # any path naming Foton; plus any pitch page whose index.html mentions Foton
_xcache = {}


def excluded(p):
    """owner 4 Dec: Foton Macedonia keeps Macedonian speech"""
    if EXCLUDE_PAT.search(p): return True
    if p.startswith(PITCH + "/"):
        tok = p[len(PITCH) + 1:].split("/")[0]
        if tok in EXCLUDE_DIRS: return True
        if tok not in _xcache:
            try: _xcache[tok] = bool(EXCLUDE_PAT.search(open(f"{PITCH}/{tok}/index.html", encoding="utf-8", errors="ignore").read()))
            except OSError: _xcache[tok] = False
        return _xcache[tok]
    return False


A_OFFSET = "0.104667"   # a_xx renditions: the packer put audio t=0 at video t=0 (PTS 1.4833); measured on cf_agro_1_story


def sh(a, **k):
    return subprocess.run(a, capture_output=True, text=True, **k)


def md5f(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def smd5(p, sel):
    r = sh(["ffmpeg", "-v", "error", "-i", p, "-map", sel, "-c", "copy", "-f", "md5", "-"])
    return r.stdout.strip().replace("MD5=", "") if r.returncode == 0 else ""


def dur(p):
    try: return float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).stdout.strip())
    except ValueError: return 0.0


def has_audio(p):
    return sh(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", p]).stdout.strip() != ""


def lag(a, b):
    """(seconds, corr): where b's audio content sits on a's PTS timeline (0 = same place); None without numpy"""
    try: import numpy as np
    except ImportError: return None
    def pcm(f):
        st = sh(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=start_time", "-of", "csv=p=0", f]).stdout.strip().split("\n")[0]
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-map", "0:a:0", "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True).stdout
        return float(st or 0), np.frombuffer(raw, np.float32)
    (sa, x), (sb, y) = pcm(a), pcm(b); n = min(len(x), len(y)); L = 800
    if n < 8000: return None
    X = np.fft.rfft(x[:n], 2 * n); Y = np.fft.rfft(y[:n], 2 * n); c = np.fft.irfft(X * np.conj(Y)); c = np.concatenate([c[-L:], c[:L]])
    k = int(np.argmax(c)) - L
    return round(sa + k / 8000 - sb, 3), float(c[k + L] / (np.linalg.norm(x[:n]) * np.linalg.norm(y[:n]) + 1e-9))


def lag_ok(a, b):
    r = lag(a, b)
    return r is None or (abs(r[0]) <= 0.01 and r[1] >= 0.2), r


def load(p, d):
    try: return json.load(open(p))
    except (OSError, ValueError): return d


def save(p, o):
    t = p + ".tmp"; json.dump(o, open(t, "w")); os.replace(t, p)


def log(m):
    with open(f"{B}/manifest.jsonl", "a") as f: f.write(json.dumps(m) + "\n")


class Job:
    def __init__(s, args):
        s.args = args; s.MAP = load(f"{W}/map.json", None)
        if not s.MAP: sys.exit(f"missing {W}/map.json")
        s.ST = load(f"{W}/state.json", {})
        for k in ("md5", "amd5", "new", "hash10"): s.ST.setdefault(k, {})
        s.rev = {v: k for k, v in s.ST["new"].items()}   # new file md5 -> old file md5

    def fmd5(s, p):
        st = os.stat(p); ck = f"{st.st_ino}:{st.st_size}:{int(st.st_mtime)}"
        h = s.ST["md5"].get(ck) or md5f(p); s.ST["md5"][ck] = h; return h, ck

    def clean_for(s, p):
        """music-only track for this file's audio (also for a file already swapped), else None"""
        h, ck = s.fmd5(p); h = s.rev.get(h, h)
        a = s.MAP["md5"].get(h)
        if a is None:
            if not has_audio(p): return None
            a = s.ST["amd5"].get(ck) or smd5(p, "0:a:0"); s.ST["amd5"][ck] = a
        c = s.MAP["amd5"].get(a)
        return f"{W}/clean_aud/{c}.m4a" if c else None

    # ---------------- MP4
    def mp4(s):
        groups = {}
        for R in s.args.root:
            for dp, dn, fn in os.walk(R):
                dn[:] = [d for d in dn if d != "hls"]
                for n in fn:
                    if n.endswith(".mp4") and not n.startswith("."):
                        p = os.path.join(dp, n); st = os.stat(p); groups.setdefault((st.st_dev, st.st_ino), []).append(p)
        new_md5s = set(s.ST["new"].values()); done = fail = 0; byout = {}
        for (dev, ino), paths in sorted(groups.items(), key=lambda x: x[1][0]):
            paths = [q for q in paths if not excluded(q)]          # Foton paths keep the old (voiced) inode
            if not paths or (s.args.only and not any(s.args.only in q for q in paths)): continue
            p = paths[0]; st = os.stat(p); h, _ = s.fmd5(p)
            if h in new_md5s: byout.setdefault(h, p); continue
            clean = s.clean_for(p)
            if not clean: continue
            if s.args.dry_run: print("WOULD", len(paths), p); done += 1; continue
            if not os.path.exists(clean): print("NO CLEAN TRACK", p, clean); fail += 1; continue
            tmp = os.path.join(os.path.dirname(p), f".{os.path.basename(p)}.{os.getpid()}.tmp.mp4")
            r = sh(["ffmpeg", "-v", "error", "-y", "-i", p, "-i", clean, "-map", "0:v:0", "-map", "1:a:0", "-c", "copy",
                    "-map_metadata", "0", "-movflags", "+faststart", "-fflags", "+bitexact", tmp])
            why = r.stderr[-200:] if r.returncode else ""
            if not why and abs(dur(tmp) - dur(p)) > 0.25: why = "duration mismatch"
            if not why and smd5(tmp, "0:v:0") != smd5(p, "0:v:0"): why = "video changed"
            if not why:
                ok, lr = lag_ok(p, tmp)
                if not ok: why = f"audio offset {lr}"
            if why:
                print("FAIL", p, why); fail += 1
                if os.path.exists(tmp): os.remove(tmp)
                continue
            nh = md5f(tmp)
            if nh in byout and os.path.exists(byout[nh]) and os.stat(byout[nh]).st_dev == dev and md5f(byout[nh]) == nh:
                os.remove(tmp); os.link(byout[nh], tmp)
            else:
                os.chmod(tmp, st.st_mode & 0o7777)
                try: os.chown(tmp, st.st_uid, st.st_gid)
                except PermissionError: pass
            for q in paths:
                sw = q + f".{os.getpid()}.swap"; os.link(tmp, sw); os.replace(sw, q)
            os.remove(tmp); byout.setdefault(nh, paths[0]); s.ST["new"][h] = nh; s.rev[nh] = h; new_md5s.add(nh)
            s.ST["hash10"][h[:10]] = nh[:10]
            log({"t": time.strftime("%F %T"), "paths": paths, "old_md5": h, "clean": os.path.basename(clean), "new_md5": nh})
            done += 1; print("OK", len(paths), p, flush=True)
            if done % 20 == 0: save(f"{W}/state.json", s.ST)
        return done, fail

    # ---------------- HLS
    def hls(s):
        dirs = {}
        for R in s.args.root + [CACHE]:
            for m in glob.glob(f"{R}/**/master.m3u8", recursive=True):
                d = os.path.dirname(m); st = os.stat(m); dirs.setdefault((st.st_dev, st.st_ino), []).append(d)
        done = fail = 0
        for key, ds in sorted(dirs.items(), key=lambda x: x[1][0]):
            ds = [d for d in ds if not excluded(d)]                  # Foton folders keep their voiced files
            live = [d for d in ds if not d.startswith(CACHE)]
            if not live or (s.args.only and not any(s.args.only in d for d in ds)): continue                                    # cache-only entries: nothing serves them
            if all(os.path.exists(f"{d}/.music_only") for d in ds): continue
            if any(excluded(d) for d in dirs[key]):                  # a shared cache folder: leave the cache, rebuild only live ones
                ds = live
            src = None
            for d in live:
                mp = os.path.join(os.path.dirname(os.path.dirname(d)), os.path.basename(d) + ".mp4")
                if os.path.exists(mp): src = mp; break
            if not src: continue
            clean = s.clean_for(src)
            if not clean: continue
            d0 = live[0]; master = open(f"{d0}/master.m3u8").read()
            arens = re.findall(r'TYPE=AUDIO[^\n]*URI="([^"/]+)/index\.m3u8"', master)
            vrens = [r for r in sorted(os.listdir(d0)) if re.fullmatch(r"v\d", r) and os.path.exists(f"{d0}/{r}/s000.ts")]
            mux = [r for r in vrens if has_audio(f"{d0}/{r}/s000.ts")]
            if not arens and not mux: continue
            if s.args.dry_run: print("WOULD HLS", len(ds), d0, arens or mux); done += 1; continue
            if not os.path.exists(clean): print("NO CLEAN TRACK", d0); fail += 1; continue
            stage = f"{W}/stage/{os.getpid()}"; shutil.rmtree(stage, ignore_errors=True); why = ""
            for r in arens + mux:
                off = 0.0 if r in mux else float(A_OFFSET)          # packers differ by an AAC frame or two: measure and correct
                for attempt in range(3):
                    shutil.rmtree(f"{stage}/{r}", ignore_errors=True); os.makedirs(f"{stage}/{r}")
                    if r in arens:
                        a = ["ffmpeg", "-v", "error", "-y", "-i", clean, "-map", "0:a", "-c:a", "copy", "-output_ts_offset", f"{off:.6f}"]
                    else:
                        br = sh(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=bit_rate", "-of", "csv=p=0", f"{d0}/{r}/s000.ts"]).stdout.strip()
                        br = {"v0": "128k", "v1": "96k", "v2": "64k"}.get(r, "128k") if not br.isdigit() else str(max(64, round(int(br) / 32000) * 32)) + "k"
                        a = ["ffmpeg", "-v", "error", "-y", "-i", f"{d0}/{r}/index.m3u8", "-itsoffset", f"{off:.6f}", "-i", clean, "-map", "0:v:0", "-map", "1:a:0",
                             "-c:v", "copy", "-c:a", "aac", "-b:a", br, "-ar", "48000", "-ac", "2"]
                    rr = sh(a + ["-f", "hls", "-hls_time", "4", "-hls_playlist_type", "vod", "-hls_segment_filename", f"{stage}/{r}/s%03d.ts", f"{stage}/{r}/index.m3u8"])
                    if rr.returncode: why = f"{r}: {rr.stderr[-200:]}"; break
                    if r in mux and smd5(f"{stage}/{r}/index.m3u8", "0:v:0") != smd5(f"{d0}/{r}/index.m3u8", "0:v:0"): why = f"{r}: video changed"; break
                    ok, lr = lag_ok(f"{d0}/{r}/index.m3u8", f"{stage}/{r}/index.m3u8")
                    if ok: why = ""; break
                    why = f"{r}: audio offset {lr}"
                    if lr[1] < 0.2 or abs(lr[0]) > 0.09: break
                    off += lr[0]
                if why: break
            if why: print("FAIL HLS", d0, why); fail += 1; shutil.rmtree(stage, ignore_errors=True); continue
            os.system(f"chmod -R a+rX '{stage}'")
            if arens:                                                # original language folders -> backup tar (once)
                tb = f"{B}/hls_orig/{d0.split('/site/')[-1].replace('/', '__')}.tar"; os.makedirs(os.path.dirname(tb), exist_ok=True)
                if not os.path.exists(tb):
                    with tarfile.open(tb + ".part", "w") as t:
                        for r in arens: t.add(f"{d0}/{r}", arcname=r)
                    os.replace(tb + ".part", tb)
            for d in ds:                                             # every folder sharing these files, cache included
                for r in arens + mux:
                    if not os.path.isdir(f"{d}/{r}"): continue
                    nw, old = f"{d}/.{r}.new", f"{d}/.{r}.old"
                    shutil.rmtree(nw, ignore_errors=True); shutil.rmtree(old, ignore_errors=True)
                    sh(["cp", "-al", f"{stage}/{r}", nw]); os.rename(f"{d}/{r}", old); os.rename(nw, f"{d}/{r}"); shutil.rmtree(old)
                open(f"{d}/.music_only", "w").write(time.strftime("%F %T\n")); os.utime(f"{d}/master.m3u8")
            shutil.rmtree(stage, ignore_errors=True)
            log({"t": time.strftime("%F %T"), "hls": ds, "renditions": arens + mux, "clean": os.path.basename(clean)})
            done += 1; print("HLS", len(ds), d0, arens + mux, flush=True)
        return done, fail

    # ---------------- studio ?v=<md5[:10]> cache keys
    def hashes(s):
        if s.args.dry_run: return 0
        n = 0; pat = re.compile(r"\?v=([0-9a-f]{10})\b")
        for f in glob.glob(f"{STUDIO}/*.html") + glob.glob(f"{STUDIO}/*.js"):
            t = open(f, encoding="utf-8").read()
            u = pat.sub(lambda m: "?v=" + s.ST["hash10"].get(m.group(1), m.group(1)), t)
            # voice-over subtitles go with the voice (owner 2026-12-03); only films with subs ever had a voice-over
            u = re.sub(r'("sub": )\{[^{}]*\.vtt[^{}]*\}', r"\1{}", u)
            if u != t:
                tmp = f + ".speech.tmp"; open(tmp, "w", encoding="utf-8").write(u); shutil.copymode(f, tmp); os.replace(tmp, f); n += 1
        return n


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--root", nargs="*", default=ROOTS)
    ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--no-hls", action="store_true")
    ap.add_argument("--only", default="", help="test: only paths containing this text"); args = ap.parse_args()
    os.makedirs(B, exist_ok=True); J = Job(args)
    d, f = J.mp4(); save(f"{W}/state.json", J.ST); print(f"mp4 swapped {d}, failed {f}", flush=True)
    if not args.no_hls:
        d, f = J.hls(); save(f"{W}/state.json", J.ST); print(f"hls swapped {d}, failed {f}", flush=True)
    print("studio pages with updated ?v= keys:", J.hashes())
