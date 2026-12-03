#!/usr/bin/env python3
"""Remove speech (voice-over / dialogue) from every film the two sites serve: owner 2026-12-03, "only audio music in the videos from now on".

Runs ON the Mumbai server (no secrets). Re-runnable: new pitch pages uploaded later are fixed by running it again.
  python3 remove_speech.py                  # pitch site + studio site MP4s (default roots), swap every voiced copy it recognises
  python3 remove_speech.py --hls            # also swap the studio HLS audio renditions (a_mk / a_en, muxed v0-v2 for cf_oled_*, media/hls/howto)
  python3 remove_speech.py --dry-run        # report only
  python3 remove_speech.py --root DIR ...   # other roots

How a voiced copy is recognised: its whole-file md5 or its audio-stream md5 (ffmpeg -c copy -f md5) is one of the voiced originals
listed in W/map.json. Each original audio stream has a music-only replacement W/clean_aud/<id>.m4a, made in the cloud container with
Demucs htdemucs (vocals stem dropped, drums+bass+other kept), loudness -16 LUFS / TP -1.5, AAC 160k 48 kHz, same length; every one
was checked with silero-vad. The picture is stream-copied (video packet md5 is verified unchanged).

Hard links: every path that shares the old inode is re-pointed (link + atomic rename) to ONE new file, so the deduplication stays.
Identical new outputs (-fflags +bitexact) found in separate inodes are linked together too.
Backups: the original voiced audio streams (aud.tar), the original HLS audio folders and a manifest live in B (see below); the voiced
masters stay in /opt/bd_masters. Restore = remux the backed-up audio stream into the file (picture is identical).
"""
import os, sys, json, hashlib, subprocess, time, argparse, shutil, tarfile

W = "/opt/bd_work/speech"                          # map.json, clean_aud/, hls_new/, state.json
B = "/opt/bd_work/backup_speech_20261203"          # aud.tar (original voiced audio), hls_orig/<id>.tar, manifest.jsonl
STUDIO = "/opt/stacks/bigdogma-site/site"
ROOTS = ["/opt/stacks/ai-studio-pitch/site", STUDIO + "/films", STUDIO + "/media"]


def sh(a, **k):
    return subprocess.run(a, capture_output=True, text=True, **k)


def md5f(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def smd5(p, sel):
    """md5 of the packets of one stream (stream copy), '' if absent"""
    r = sh(["ffmpeg", "-v", "error", "-i", p, "-map", sel, "-c", "copy", "-f", "md5", "-"])
    return r.stdout.strip().replace("MD5=", "") if r.returncode == 0 else ""


def dur(p):
    r = sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p])
    try: return float(r.stdout.strip())
    except ValueError: return 0.0


def load(p, d):
    try: return json.load(open(p))
    except (OSError, ValueError): return d


def save(p, o):
    t = p + ".tmp"; json.dump(o, open(t, "w")); os.replace(t, p)


def log(m):
    with open(f"{B}/manifest.jsonl", "a") as f: f.write(json.dumps(m) + "\n")


def swap_mp4(args, MAP, ST):
    md5_to_amd5, amd5_to_clean = MAP["md5"], MAP["amd5"]
    new_md5s = set(ST["new"].values()) | set(MAP.get("new_md5", []))
    groups = {}                                    # inode -> [paths]
    for R in args.root:
        for dp, dn, fn in os.walk(R):
            dn[:] = [d for d in dn if d not in ("hls",)]
            for n in fn:
                if n.endswith(".mp4") and ".swap" not in n and ".tmp" not in n:
                    p = os.path.join(dp, n); st = os.stat(p); groups.setdefault((st.st_dev, st.st_ino), []).append(p)
    done = skipped = 0; byout = {}                 # new md5 -> path (for linking identical outputs)
    for (dev, ino), paths in sorted(groups.items(), key=lambda x: x[1][0]):
        p = paths[0]; st = os.stat(p); ck = f"{ino}:{st.st_size}:{int(st.st_mtime)}"
        h = ST["md5"].get(ck) or md5f(p); ST["md5"][ck] = h
        if h in new_md5s: byout.setdefault(h, p); continue          # already music-only
        a = md5_to_amd5.get(h)
        if a is None:
            if sh(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", p]).stdout.strip() == "":
                continue                                             # silent loop / no audio
            a = ST["amd5"].get(ck) or smd5(p, "0:a:0"); ST["amd5"][ck] = a
        clean = amd5_to_clean.get(a)
        if not clean: continue                                       # not a known voiced audio (music-only film)
        src_clean = f"{W}/clean_aud/{clean}.m4a"
        if args.dry_run: print("WOULD", len(paths), p); done += 1; continue
        tmp = os.path.join(os.path.dirname(p), f".{os.path.basename(p)}.{os.getpid()}.tmp.mp4")
        r = sh(["ffmpeg", "-v", "error", "-y", "-i", p, "-i", src_clean, "-map", "0:v:0", "-map", "1:a:0", "-c", "copy",
                "-map_metadata", "0", "-movflags", "+faststart", "-fflags", "+bitexact", tmp])
        ok = r.returncode == 0 and os.path.exists(tmp)
        if ok and abs(dur(tmp) - dur(p)) > 0.25: ok = False; r = sh(["echo", "duration mismatch"])
        if ok and smd5(tmp, "0:v:0") != smd5(p, "0:v:0"): ok = False; r = sh(["echo", "video changed"])
        if not ok:
            print("FAIL", p, (r.stderr or r.stdout)[-200:]); skipped += 1
            if os.path.exists(tmp): os.remove(tmp)
            continue
        nh = md5f(tmp)
        if nh in byout and os.path.exists(byout[nh]) and os.stat(byout[nh]).st_dev == dev and md5f(byout[nh]) == nh:
            os.remove(tmp); os.link(byout[nh], tmp)                  # reuse an identical new file (keeps dedup)
        else:
            os.chmod(tmp, st.st_mode & 0o7777)
            try: os.chown(tmp, st.st_uid, st.st_gid)
            except PermissionError: pass
        for q in paths:                                              # atomic re-point of every hard link
            s = q + f".{os.getpid()}.swap"; os.link(tmp, s); os.replace(s, q)
        os.remove(tmp); byout.setdefault(nh, paths[0]); ST["new"][h] = nh
        log({"t": time.strftime("%F %T"), "paths": paths, "old_md5": h, "old_amd5": a, "clean": clean, "new_md5": nh})
        done += 1; print("OK", len(paths), p, flush=True)
        if done % 20 == 0: save(f"{W}/state.json", ST)
    return done, skipped


def swap_hls(args):
    """W/hls_new/<rel dir>/<rendition>/ replaces <STUDIO>/<rel dir>/<rendition>/ (a_mk and a_en get the same music track)."""
    n = 0; os.makedirs(f"{B}/hls_orig", exist_ok=True)
    for rel in sorted(load(f"{W}/hls_new/list.json", [])):
        live, new = f"{STUDIO}/{rel}", f"{W}/hls_new/{rel}"
        if not os.path.isdir(live) or not os.path.isdir(new): print("SKIP", rel); continue
        rens = [r for r in sorted(os.listdir(new)) if os.path.isdir(f"{new}/{r}")]
        if os.path.exists(f"{new}/.applied"): continue
        tb = f"{B}/hls_orig/{rel.replace('/', '__')}.tar"
        if not os.path.exists(tb):
            with tarfile.open(tb + ".part", "w") as t:
                for r in (["a_mk", "a_en"] if "a" in rens else rens):
                    if os.path.isdir(f"{live}/{r}"): t.add(f"{live}/{r}", arcname=r)
            os.replace(tb + ".part", tb)
        targets = [(r, r) for r in rens if r != "a"] + ([("a", x) for x in ("a_mk", "a_en") if os.path.isdir(f"{live}/{x}")] if "a" in rens else [])
        if args.dry_run: print("WOULD HLS", rel, [t for _, t in targets]); n += 1; continue
        for src, dst in targets:
            stage = f"{live}/.{dst}.new"; shutil.rmtree(stage, ignore_errors=True); shutil.copytree(f"{new}/{src}", stage)
            os.system(f"chmod -R a+rX '{stage}'")
            old = f"{live}/.{dst}.old"; shutil.rmtree(old, ignore_errors=True)
            os.rename(f"{live}/{dst}", old); os.rename(stage, f"{live}/{dst}"); shutil.rmtree(old)
        open(f"{new}/.applied", "w").write(time.strftime("%F %T")); log({"t": time.strftime("%F %T"), "hls": rel, "renditions": [t for _, t in targets]})
        n += 1; print("HLS", rel, [t for _, t in targets], flush=True)
    return n


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--root", nargs="*", default=ROOTS); ap.add_argument("--hls", action="store_true")
    ap.add_argument("--dry-run", action="store_true"); args = ap.parse_args()
    os.makedirs(B, exist_ok=True)
    MAP = load(f"{W}/map.json", None)
    if not MAP: sys.exit(f"missing {W}/map.json")
    ST = load(f"{W}/state.json", {"md5": {}, "amd5": {}, "new": {}})
    d, s = swap_mp4(args, MAP, ST); save(f"{W}/state.json", ST)
    print(f"mp4 swapped {d}, failed {s}")
    if args.hls: print("hls swapped", swap_hls(args))
