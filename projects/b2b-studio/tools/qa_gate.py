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
  3. AUTO      ffmpeg/ffprobe             video+audio present, no black or frozen stretch, no silent gap (rule 4), outro gold present,
                                          audio not clipped; speech scan (silero-vad) when installed, else "not run".
  4. SIGNOFF   qa/signoff/<id>.json       a person or a model reviewed the detail sheets of THIS exact file (sha256 matches),
                                          listed the defects found (empty list only if none), and at stage publish the OWNER approved it.
A sign-off is void as soon as the file changes (new sha256)."""
import os, sys, json, hashlib, subprocess, argparse, datetime, glob, re
HERE = os.path.dirname(os.path.abspath(__file__))
GOLD = (242, 193, 78)


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def jload(p, default):
    return json.load(open(p)) if os.path.exists(p) else default


def probe(p):
    r = sh(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate,duration:format=duration", "-of", "json", p])
    j = json.loads(r.stdout or "{}")
    v = [s for s in j.get("streams", []) if s["codec_type"] == "video"]
    a = [s for s in j.get("streams", []) if s["codec_type"] == "audio"]
    return {"video": v[0] if v else None, "audio": a[0] if a else None, "dur": float(j.get("format", {}).get("duration", 0) or 0)}


# ---------- automatic checks ----------
def filt(p, vf=None, af=None):
    cmd = ["ffmpeg", "-nostats", "-hide_banner", "-i", p]
    if vf: cmd += ["-vf", vf, "-an"]
    if af: cmd += ["-af", af, "-vn"]
    return sh(cmd + ["-f", "null", "-"]).stderr


def intervals(txt, start_re, end_re):
    s = [float(x) for x in re.findall(start_re, txt)]; e = [float(x) for x in re.findall(end_re, txt)]
    return list(zip(s, e + [None] * (len(s) - len(e))))


def auto_checks(p, stage):
    pr = probe(p); d = pr["dur"]; out = []
    out.append(("video stream", pr["video"] is not None, ""))
    out.append(("audio stream", pr["audio"] is not None, "" if pr["audio"] else "no audio track"))
    if pr["video"]:
        h = int(pr["video"]["height"]); w = int(pr["video"]["width"])
        out.append(("resolution >= 720 short side", min(w, h) >= 720, f"{w}x{h}"))
    out.append(("duration >= 5 s", d >= 5, f"{d:.1f}s"))
    # black frames (not the dark #0D0D0F end card: pix_th 0.03)
    bl = [(a, b) for a, b in intervals(filt(p, vf="blackdetect=d=0.4:pix_th=0.03"), r"black_start:([\d.]+)", r"black_end:([\d.]+)") if a > 0.2]
    out.append(("no black stretch > 0.4 s", not bl, str(bl[:3])))
    # frozen video (the outro text holds still on purpose: ignore the last 3.2 s)
    fz = [(a, b) for a, b in intervals(filt(p, vf="freezedetect=n=-60dB:d=1.6"), r"freeze_start: ([\d.]+)", r"freeze_end: ([\d.]+)") if a < d - 3.2]
    out.append(("no frozen stretch > 1.6 s before the final hold", not fz, str(fz[:3])))
    if pr["audio"]:
        sl = [(a, b) for a, b in intervals(filt(p, af="silencedetect=noise=-50dB:d=1.0"), r"silence_start: ([\d.]+)", r"silence_end: ([\d.]+)") if a < d - 1.2]
        out.append(("no silent gap > 1 s (rule 4)", not sl, str(sl[:3])))
        vol = filt(p, af="volumedetect"); m = re.search(r"max_volume: (-?[\d.]+) dB", vol)
        out.append(("audio not clipped (peak <= -0.3 dB)", (not m) or float(m.group(1)) <= -0.3, m.group(1) + " dB" if m else ""))
    # outro present: gold button pixels in the last frame
    try:
        from PIL import Image; import numpy as np
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.2", "-i", p, "-frames:v", "1", "-vf", "scale=480:-1", "/tmp/_qa_last.png"], stdin=subprocess.DEVNULL, capture_output=True)
        a = np.asarray(Image.open("/tmp/_qa_last.png").convert("RGB")).astype(int)
        gold = int((np.abs(a - np.array(GOLD)).sum(axis=2) < 40).sum())
        out.append(("studio outro on the last frame (gold button)", gold > 800, f"{gold} gold px"))
    except Exception as e:
        out.append(("studio outro on the last frame (gold button)", False, "could not check: " + str(e)[:60]))
    # speech scan (rule 3: no speech for now)
    try:
        import numpy as np, torch
        from silero_vad import load_silero_vad, get_speech_timestamps
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
        wv = torch.from_numpy(np.frombuffer(raw, np.float32).copy())
        ts = get_speech_timestamps(wv, load_silero_vad(onnx=True), sampling_rate=16000, threshold=0.5, min_speech_duration_ms=400)
        sp = sum(t["end"] - t["start"] for t in ts) / 16000
        out.append(("no speech (rule 3, silero-vad)", sp < 0.5, f"{sp:.1f}s speech"))
    except Exception:
        out.append(("no speech (rule 3, silero-vad)", None, "NOT RUN (silero-vad not installed here)"))
    return out


# ---------- shot-aware detail sheets ----------
def sheets(p, outdir, tile=640, cols=3, rows=3, max_gap=1.0):
    import numpy as np
    from PIL import Image, ImageDraw
    os.makedirs(outdir, exist_ok=True)
    d = probe(p)["dur"]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", "fps=24,scale=64:36,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 36 * 64).astype(float); df = np.abs(np.diff(a, axis=0)).mean(axis=1)
    cuts = [0.0] + [round((i + 1) / 24, 3) for i in np.where(df > max(8.0, 4 * float(np.median(df))))[0]]   # hard cuts only; dissolves are caught by the max_gap sampling
    ts = set()
    for c in cuts: ts.add(round(c + 0.15, 2))                                         # just after each cut
    ts.add(round(d - 0.3, 2)); t = 0.0
    while t < d - 0.1: ts.add(round(t, 2)); t += max_gap                              # never more than max_gap between frames
    ts = sorted(x for x in ts if 0 <= x < d - 0.05)
    ims = []
    for t in ts:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", p, "-frames:v", "1", "-vf", f"scale={tile}:-1", outdir + "/_f.png"])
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
    speech_ok = jload(f"{qa}/SPEECH_ALLOWED.json", {}).get("allowed", {}).get(fid)          # owner exception to rule 3, one film id at a time
    for n, ok, det in auto_checks(p, stage):
        if speech_ok and n.startswith("no speech"): n, ok, det = "speech allowed by the owner", True, f"{speech_ok['date']}, {det}"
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
