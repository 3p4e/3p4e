#!/usr/bin/env python3
"""Film QA gate. Owner decision 2026-12-23, after cf_wine_6_story (graded F on 6 Dec, "rerender") was built into a delivery and
linked to the owner anyway. Rule: UNKNOWN IS NOT CLEAN, and a defect finding must stop the pipeline, not sit in a report.

  qa_gate.py check   <film.mp4> --id <film id> [--stage preview|publish] [--qa-dir DIR]   exit 0 only when every gate passes
  qa_gate.py sheets  <film.mp4> <outdir>        shot-aware detail sheets (cuts + at most 1.2 s between frames, 640 px tiles) to LOOK at
  qa_gate.py signoff <film.mp4> --id <id> --reviewer NAME --viewed-sheets --defects "none|text" [--stage preview|publish] [--note TEXT]

Gates (all must pass; "not run" never counts as a pass at stage publish):
  1. RETIRED   qa/RETIRED.json            film id is retired -> BLOCK, no override.
  2. GRADE     qa/film_grades.json        earlier grade F -> BLOCK until a sign-off for the CURRENT file (sha256) names what was
                                          fixed and re-grades it; D -> needs a sign-off; no record at all -> unknown -> needs a sign-off.
  3. AUTO      ffmpeg/ffprobe             one picture track and one sound track, picture there from the first to the last moment, both readable, no black or
                                          frozen stretch, no silent gap (rule 4), gold button of the outro on the last picture, audio not clipped;
                                          a scan that does not run blocks.
                                          Speech scan (silero-vad) when installed, else "not run".
  4. SIGNOFF   qa/signoff/<id>.json       a person or a model reviewed the detail sheets of THIS exact file (sha256 matches),
                                          listed the defects found (empty list only if none), and at stage publish the OWNER approved it.
A sign-off is void as soon as the file changes (new sha256)."""
import os, sys, io, json, hashlib, subprocess, argparse, datetime, glob, re
HERE = os.path.dirname(os.path.abspath(__file__))
GOLD = (242, 193, 78)


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, errors="replace", stdin=subprocess.DEVNULL)   # a title tag can hold any bytes


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def jload(p, default):
    return json.load(open(p)) if os.path.exists(p) else default


def probe(p):
    r = sh(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate,start_time,duration:stream_disposition=attached_pic:format=duration", "-of", "json", "-i", p])
    j = json.loads(r.stdout or "{}")
    v = [s for s in j.get("streams", []) if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")]   # a cover picture is no film
    a = [s for s in j.get("streams", []) if s["codec_type"] == "audio"]
    return {"video": v[0] if v else None, "audio": a[0] if a else None, "pictures": len(v), "sounds": len(a), "dur": float(j.get("format", {}).get("duration", 0) or 0)}


# ---------- automatic checks ----------
def filt(p, vf=None, af=None):
    cmd = ["ffmpeg", "-nostats", "-hide_banner", "-i", p]
    if vf: cmd += ["-vf", vf, "-an"]
    if af: cmd += ["-af", af, "-vn"]
    r = sh(cmd + ["-f", "null", "-"])
    if r.returncode: raise ValueError("scan did not run: " + (r.stderr.strip().split("\n") or [""])[-1][-80:])
    return r.stderr


def scan(out, name, f):   # a scan that did not run has found nothing, and that is not a pass (2 Jan 2027)
    try: ok, txt = f()
    except Exception as e: ok, txt = False, "could not check: " + str(e)[:100]
    out.append((name, ok, txt))


def intervals(txt, start_re, end_re):
    s = [float(x) for x in re.findall(start_re, txt)]; e = [float(x) for x in re.findall(end_re, txt)]
    return list(zip(s, e + [None] * (len(s) - len(e))))


def auto_checks(p, stage):
    pr = probe(p); d = pr["dur"]; out = []
    out.append(("video stream", pr["video"] is not None, ""))
    out.append(("audio stream", pr["audio"] is not None, "" if pr["audio"] else "no audio track"))
    one = pr["pictures"] <= 1 and pr["sounds"] <= 1
    out.append(("one picture track and one sound track (rule 8)", one, "" if one else f"{pr['pictures']} picture and {pr['sounds']} sound tracks, the scans below see and hear only one of each"))
    if pr["video"]:
        h = int(pr["video"]["height"]); w = int(pr["video"]["width"])
        out.append(("resolution >= 720 short side", min(w, h) >= 720, f"{w}x{h}"))
        # a cut without re-encoding (-c copy) can leave seconds of sound before the first picture, and no scan below sees a picture that is missing (2 Jan 2027)
        v0 = float(pr["video"].get("start_time") or 0); v1 = v0 + float(pr["video"].get("duration") or d - v0)
        out.append(("picture from the first to the last moment", v0 <= 0.2 and d - v1 <= 0.25, f"picture from {v0:.2f} to {v1:.2f} s of {d:.2f} s"))
    out.append(("duration >= 5 s", d >= 5, f"{d:.1f}s"))
    # the checks below look for faults in what ffmpeg can read: if it reads nothing they find nothing, and that is not a pass (2 Jan 2027)
    rd = sh(["ffmpeg", "-v", "error", "-i", p, "-f", "null", "-"])
    # ffmpeg also ends with code 0 when parts cannot be decoded, so its error lines are counted; joined healthy files print the "dts" line, that one is left out
    bad = [x for x in rd.stderr.splitlines() if x.strip() and "increasing dts to muxer" not in x and "Last message repeated" not in x]
    ok = rd.returncode == 0 and not bad
    out.append(("picture and sound can be read", ok, "" if ok else f"{len(bad)} read errors: " + (bad or [""])[-1][-80:]))
    # black frames (not the dark #0D0D0F end card: pix_th 0.03); up to 0.8 s of black may open a film
    # both picture scans look at a small copy: that averages film grain away, which hides a black or frozen stretch from a test of single pixels. Limits
    # tried on 60 real films on 2 Jan 2027: none is taken for frozen up to -46 dB
    def black():
        bl = [(a, b) for a, b in intervals(filt(p, vf="scale=160:-2:flags=area,blackdetect=d=0.4:pix_th=0.03"), r"black_start:([\d.]+)", r"black_end:([\d.]+)") if a > 0.2 or (b or d) > 0.8]
        return not bl, str(bl[:3])
    scan(out, "no black stretch > 0.4 s", black)
    # frozen video (the outro text holds still on purpose: ignore the last 3.2 s)
    def frozen():
        fz = [(a, b) for a, b in intervals(filt(p, vf="scale=64:-2:flags=area,freezedetect=n=-55dB:d=1.6"), r"freeze_start: ([\d.]+)", r"freeze_end: ([\d.]+)") if a < d - 3.2]
        return not fz, str(fz[:3])
    scan(out, "no frozen stretch > 1.6 s before the final hold", frozen)
    if pr["audio"]:
        # where the sound ends early, starts late or has a hole there is nothing to hear: fill it with silence first. Then take the mean loudness of every
        # 0.05 s (the louder channel): the faint noise left where a voice was cut out hides a gap from a test of single samples (2 Jan 2027)
        def silent():
            import numpy as np
            r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-af", f"aresample=async=1:first_pts=0,apad=whole_dur={d}", "-ac", "2", "-ar", "48000", "-f", "f32le", "-"], stdin=subprocess.DEVNULL, capture_output=True)
            x = np.frombuffer(r.stdout, np.float32); n = len(x) // 4800
            if r.returncode or not n: raise ValueError("scan did not run: " + r.stderr.decode(errors="replace").strip()[-80:])
            quiet = np.sqrt((x[:n * 4800].reshape(n, 2400, 2).astype(float) ** 2).mean(axis=1)).max(axis=1) < 10 ** (-50 / 20)
            e = np.flatnonzero(np.diff(np.concatenate(([0], quiet, [0]))))
            sl = [(round(a * 0.05, 2), round(b * 0.05, 2)) for a, b in zip(e[::2].tolist(), e[1::2].tolist()) if b - a >= 20 and a * 0.05 < d - 1.2]
            return not sl, str(sl[:3])
        scan(out, "no silent gap > 1 s (rule 4)", silent)
        def peak():
            m = re.search(r"max_volume: (-?[\d.]+) dB", filt(p, af="volumedetect"))
            return bool(m) and float(m.group(1)) <= -0.3, m.group(1) + " dB" if m else "could not check: no peak was measured"
        scan(out, "audio not clipped (peak <= -0.3 dB)", peak)
    # outro present: the gold button on the last picture
    try:
        from PIL import Image; import numpy as np
        # read straight from ffmpeg: the old temp file kept the last picture of the film checked before (2 Jan 2027)
        for back in ("-0.2", "-8"):   # an end card held as one long picture starts earlier; the last picture counts
            png = subprocess.run(["ffmpeg", "-v", "error", "-sseof", back, "-i", p, "-vf", "scale=480:-1", "-f", "image2pipe", "-c:v", "png", "-"], stdin=subprocess.DEVNULL, capture_output=True).stdout
            if png: break
        if not png: raise ValueError("no picture in the last 8 s")
        a = np.asarray(Image.open(io.BytesIO(png[png.rfind(b"\x89PNG\r\n"):])).convert("RGB")).astype(int)
        g = np.abs(a - np.array(GOLD)).sum(axis=2) < 40; gold = int(g.sum())
        # the button is a filled bar, 36 x 11 % of a wide picture, 68 x 6 % of a tall one; gold somewhere in the picture is no outro (2 Jan 2027)
        y = np.flatnonzero(g.mean(axis=1) >= 0.1); bar = g[y[0]:y[-1] + 1] if len(y) else g[:0]
        x = np.flatnonzero(bar.mean(axis=0) >= 0.3) if len(y) else y; bar = bar[:, x[0]:x[-1] + 1] if len(x) else bar[:, :0]
        bh, bw, fill = bar.shape[0] / g.shape[0], bar.shape[1] / g.shape[1], float(bar.mean()) if bar.size else 0.0
        ok = gold > 800 and 0.25 <= bw <= 0.8 and 0.04 <= bh <= 0.16 and fill >= 0.5
        out.append(("studio outro on the last frame (gold button)", ok, f"{gold} gold px" + ("" if ok else f", gold area {bw:.0%} x {bh:.0%} of the picture, {fill:.0%} filled")))
    except Exception as e:
        out.append(("studio outro on the last frame (gold button)", False, "could not check: " + str(e)[:60]))
    # speech scan (rule 3: no speech for now)
    try:
        import numpy as np, torch
        from silero_vad import load_silero_vad, get_speech_timestamps
    except (ImportError, OSError) as e:   # OSError: installed, but a library is missing
        out.append(("no speech (rule 3, silero-vad)", None, "NOT RUN (silero-vad cannot be loaded here: " + str(e)[:50] + ")"))
        return out
    try:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], stdin=subprocess.DEVNULL, capture_output=True, check=True).stdout
        if not raw: raise ValueError("no sound could be read")
        wv = torch.from_numpy(np.frombuffer(raw, np.float32).copy())
        ts = get_speech_timestamps(wv, load_silero_vad(onnx=True), sampling_rate=16000, threshold=0.5, min_speech_duration_ms=250)   # 400 missed short words
        sp = sum(t["end"] - t["start"] for t in ts) / 16000
        out.append(("no speech (rule 3, silero-vad)", sp < 0.5, f"{sp:.1f}s speech"))
    except Exception as e:   # the tool is here but the scan broke: that is not a pass (2 Jan 2027, it used to read "not installed")
        out.append(("no speech (rule 3, silero-vad)", False, "could not check: " + str(e)[:60]))
    return out


# ---------- shot-aware detail sheets ----------
def sheets(p, outdir, tile=640, cols=3, rows=3, max_gap=1.0):
    import numpy as np
    from PIL import Image, ImageDraw
    os.makedirs(outdir, exist_ok=True)
    d = probe(p)["dur"]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", "fps=24,scale=64:36,format=gray", "-f", "rawvideo", "-"], stdin=subprocess.DEVNULL, capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 36 * 64).astype(float); df = np.abs(np.diff(a, axis=0)).mean(axis=1)
    cuts = [0.0] + [round((i + 1) / 24, 3) for i in np.where(df > max(8.0, 4 * float(np.median(df))))[0]]   # hard cuts only; dissolves are caught by the max_gap sampling
    ts = set()
    for c in cuts: ts.add(round(c + 0.15, 2))                                         # just after each cut
    ts.add(round(d - 0.3, 2)); t = 0.0
    while t < d - 0.1: ts.add(round(t, 2)); t += max_gap                              # never more than max_gap between frames
    ts = sorted(x for x in ts if 0 <= x < d - 0.05)
    ims = []
    for t in ts:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", p, "-frames:v", "1", "-vf", f"scale={tile}:-1", outdir + "/_f.png"], stdin=subprocess.DEVNULL)
        ims.append((t, Image.open(outdir + "/_f.png").convert("RGB").copy()))
    w, h = ims[0][1].size; per = cols * rows; paths = []
    for k in range(0, len(ims), per):
        chunk = ims[k:k + per]; s = Image.new("RGB", (w * cols, h * rows)); dr = ImageDraw.Draw(s)
        for i, (t, im) in enumerate(chunk):
            x, y = (i % cols) * w, (i // cols) * h; s.paste(im, (x, y)); dr.rectangle([x, y, x + 70, y + 20], fill=(0, 0, 0)); dr.text((x + 4, y + 4), f"{t:.1f}s", fill=(255, 220, 0))
        pth = f"{outdir}/sheet_{k // per + 1:02d}.png"; s.save(pth); paths.append(pth)
    os.remove(outdir + "/_f.png")
    json.dump({"file": os.path.basename(p), "sha256": sha256(p), "cuts": cuts, "frames": ts, "sheets": paths}, open(outdir + "/sheets.json", "w"), indent=1)
    return paths, cuts, ts


# ---------- gate ----------
def gate(p, fid, stage, qa):
    retired = jload(f"{qa}/RETIRED.json", {}).get("retired", {})
    grades = jload(f"{qa}/film_grades.json", {}).get("grades", {})
    so = jload(f"{qa}/signoff/{fid}.json", None)
    sha = sha256(p); res = []
    if fid in retired:
        res.append(("RETIRED", False, f"{fid} retired {retired[fid].get('date')}: {retired[fid].get('why')}"))
    else:
        res.append(("RETIRED", True, "not retired"))
    g = grades.get(fid); valid = bool(so and so.get("sha256") == sha and so.get("viewed_sheets") and "defects" in so)
    regraded = valid and so.get("regrade") in ("A", "B", "C") and so.get("fixed")
    if g is None:
        res.append(("GRADE", valid, "no earlier grade on record: UNKNOWN, needs a sign-off for this file" if not valid else "unknown grade, signed off"))
    elif g["grade"] == "F":
        res.append(("GRADE", bool(regraded), f"earlier grade F ({g.get('action')}): " + (g["defects"][0]["what"][:90] if g.get("defects") else "") + ("" if regraded else "  -> blocked until a sign-off names the fix and re-grades A-C")))
    elif g["grade"] == "D":
        res.append(("GRADE", valid, "earlier grade D: needs a sign-off for this file"))
    else:
        res.append(("GRADE", True, f"earlier grade {g['grade']}"))
    for n, ok, det in auto_checks(p, stage):
        res.append(("AUTO " + n, ok if ok is not None else (stage != "publish"), det))
    if not valid:
        res.append(("SIGNOFF", False, "no sign-off for this exact file (sha256 " + sha[:10] + "...)" + (" - the file changed since the sign-off" if so else "")))
    else:
        bad = so["defects"] not in ([], "none", None)
        res.append(("SIGNOFF review", not bad, f"reviewed by {so.get('reviewer')} on {so.get('date')}, defects: {so['defects'] or 'none'}"))
        if stage == "publish":
            ow = so.get("owner_approved")
            res.append(("SIGNOFF owner (publish)", bool(ow), f"owner approved {ow}" if ow else "owner has not approved this file for publishing"))
    return res


def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    c = sp.add_parser("check"); c.add_argument("film"); c.add_argument("--id", required=True); c.add_argument("--stage", default="preview", choices=["preview", "publish"]); c.add_argument("--qa-dir", default=os.path.join(HERE, "..", "qa"))
    s = sp.add_parser("sheets"); s.add_argument("film"); s.add_argument("out")
    g = sp.add_parser("signoff"); g.add_argument("film"); g.add_argument("--id", required=True); g.add_argument("--reviewer", required=True); g.add_argument("--viewed-sheets", action="store_true"); g.add_argument("--defects", required=True)
    g.add_argument("--regrade"); g.add_argument("--fixed"); g.add_argument("--owner-approved"); g.add_argument("--note", default=""); g.add_argument("--qa-dir", default=os.path.join(HERE, "..", "qa"))
    a = ap.parse_args()
    if a.cmd == "sheets":
        pth, cuts, ts = sheets(a.film, a.out); print(f"{len(ts)} frames, {len(cuts)} shots/cuts -> {len(pth)} sheets"); [print(x) for x in pth]; return 0
    if a.cmd == "signoff":
        if not a.viewed_sheets: print("refused: sign-off requires --viewed-sheets (look at the sheets first)"); return 2
        df = [] if a.defects.strip().lower() == "none" else [x.strip() for x in a.defects.split(";") if x.strip()]
        rec = {"id": a.id, "file": os.path.basename(a.film), "sha256": sha256(a.film), "reviewer": a.reviewer, "date": datetime.date.today().isoformat(), "viewed_sheets": True,
               "defects": df, "note": a.note}
        if a.regrade: rec["regrade"] = a.regrade
        if a.fixed: rec["fixed"] = a.fixed
        if a.owner_approved: rec["owner_approved"] = a.owner_approved
        os.makedirs(f"{a.qa_dir}/signoff", exist_ok=True); json.dump(rec, open(f"{a.qa_dir}/signoff/{a.id}.json", "w"), indent=1, ensure_ascii=False); print("signed off", a.id, rec["sha256"][:10]); return 0
    res = gate(a.film, a.id, a.stage, a.qa_dir); ok = True
    for n, v, det in res:
        mark = "PASS" if v else "FAIL"; ok &= bool(v); print(f"  {mark}  {n}  {det}")
    print(("GATE PASSED " if ok else "GATE BLOCKED ") + f"{a.id} [{a.stage}]"); return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
