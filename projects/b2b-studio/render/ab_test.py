#!/usr/bin/env python3
"""A/B test: does a previz guide make LTX-2.5 follow a planned camera move better than text alone?

Runs in four steps. 'plan', 'build' and 'score' run anywhere (no GPU); 'discover' runs ON the GPU box next to ComfyUI.
Nothing here spends money or contacts a service except 'discover', which only reads the local ComfyUI.

  python3 ab_test.py plan  --job ../technogym/first_stroke_jobs.json --shot fs04 --guide previz/out/fs04_depthcam/fs04.mp4 \
                           --wire-guide previz/out/fs04_wirecam/fs04.mp4 --layout-guide previz/out/fs04_clay/fs04.mp4
  python3 ab_test.py build ... same arguments, plus --full-guide previz/out/fs04_depth/fs04.mp4 --out ab_bundle
  python3 ab_test.py discover                        (on the box; writes ab_nodes.json)
  python3 ab_test.py score --bundle ab_bundle/fs04 --outputs <dir with ab_*.mp4> --beauty previz/out/fs04/fs04.mp4 \
                           --motion-ref previz/out/fs04_depthcam/fs04.mp4

Variants (same start keyframe, same seed, same prompt, same steps; only the guide differs):
  ab_A_text     text only (control)
  ab_B06_cam    camera-only depth guide, strength 0.6   <- the candidate for client product shots
  ab_B09_cam    camera-only depth guide, strength 0.9
  ab_E06_wire   camera-only wireframe guide (wirecam), strength 0.6. Skipped unless --wire-guide is given.
  ab_E09_wire   camera-only wireframe guide (wirecam), strength 0.9. Skipped unless --wire-guide is given.
  ab_L10_layout grey clay playblast of the full scene, strength 1.0: the official Layout-To-Render method. Skipped unless --layout-guide
                is given. DIAGNOSTIC ONLY unless --layout-accurate says the proxy geometry comes from official photos or CAD: this method
                copies the shapes it is given, so generic blocks give a block-shaped product.
  ab_D09_full   full depth guide incl. generic product blocks, strength 0.9. DIAGNOSTIC ONLY, never for delivery
                (it carries invented product geometry). Skipped unless --full-guide is given.
Wan 2.2 Fun Control / Fun Camera is a separate follow-up on the same bundle (different workflow); see the review doc.
"""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, urllib.request

VARIANTS = [("ab_A_text", None, None), ("ab_B06_cam", "cam", 0.6), ("ab_B09_cam", "cam", 0.9),
            ("ab_E06_wire", "wire", 0.6), ("ab_E09_wire", "wire", 0.9), ("ab_L10_layout", "layout", 1.0), ("ab_D09_full", "full", 0.9)]
# kind -> (file name part in the bundle, control type the box graph must use)
GUIDE_KINDS = {"cam": ("depthcam", "depth"), "wire": ("wirecam", "edge"), "layout": ("clay", "layout-to-render"), "full": ("depthfull", "depth")}


def guides_of(a):
    """The guide files that were given, by kind."""
    paths = {"cam": a.guide, "wire": a.wire_guide, "layout": a.layout_guide, "full": a.full_guide}
    return {k: v for k, v in paths.items() if v}


def variants_for(guides):
    return [v for v in VARIANTS if v[1] is None or v[1] in guides]


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout


def probe(path):
    out = sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
              "stream=width,height,nb_read_frames,r_frame_rate", "-of", "json", path])
    s = json.loads(out)["streams"][0]
    return {"w": int(s["width"]), "h": int(s["height"]), "frames": int(s["nb_read_frames"]), "fps": s["r_frame_rate"]}


def load_job(path, shot):
    cfg = json.load(open(path))
    job = next((j for j in cfg["jobs"] if j["id"] == shot), None)
    if not job:
        sys.exit(f"shot {shot} not found in {path}")
    return cfg, job


def check(cfg, job, guides, job_path):
    problems, notes = [], []
    n = job["frames"]
    if (n - 1) % 8:
        problems.append(f"frames {n} is not 8n+1 (LTX needs 73, 97, 121 ...)")
    div = 64 if "layout" in guides else 32
    if job["w"] % div or job["h"] % div:
        problems.append(f"size {job['w']}x{job['h']} is not divisible by {div} ({'two-stage layout render' if div == 64 else 'LTX'})")
    for kind, guide in guides.items():
        if not os.path.exists(guide):
            problems.append(f"{kind} guide not found: {guide}")
            continue
        g = probe(guide)
        if g["frames"] != n:
            problems.append(f"{kind} guide has {g['frames']} frames, job needs {n}")
        if (g["w"], g["h"]) != (job["w"], job["h"]):
            problems.append(f"{kind} guide is {g['w']}x{g['h']}, job is {job['w']}x{job['h']}")
    if "layout" in guides:
        notes.append(f"layout variant: make keyframe {job['start']} from the FIRST clay frame (finished look, same framing) and use it for every variant")
    kf = os.path.join(os.path.dirname(os.path.abspath(job_path)), "kf", job["start"])
    if not os.path.exists(kf):
        notes.append(f"keyframe {job['start']} not made yet (needs owner approval before any render): {kf}")
    return problems, notes, kf


def cmd_plan(a):
    cfg, job = load_job(a.job, a.shot)
    guides = guides_of(a)
    problems, notes, _ = check(cfg, job, guides, a.job)
    n_var = len(variants_for(guides))
    secs = a.secs_per_clip
    cost = n_var * secs / 3600 * a.rate
    print(f"shot {a.shot}: {n_var} variants x ~{secs:.0f} s per clip at ${a.rate}/h = about ${cost:.2f} of GPU time (render only, estimate)")
    print("  add setup time separately (see AMD_FIRST_STROKE_PLAN.md); run all variants on the box that is already set up")
    for p in problems:
        print("PROBLEM:", p)
    for n_ in notes:
        print("NOTE:", n_)
    print("READY" if not problems else "NOT READY")
    return 0 if not problems else 1


def cmd_build(a):
    cfg, job = load_job(a.job, a.shot)
    guides = guides_of(a)
    problems, notes, kf = check(cfg, job, guides, a.job)
    if problems:
        sys.exit("fix first: " + "; ".join(problems))
    out = os.path.join(a.out, a.shot)
    os.makedirs(os.path.join(out, "guides"), exist_ok=True)
    os.makedirs(os.path.join(out, "kf"), exist_ok=True)
    for kind, path in guides.items():
        shutil.copy(path, os.path.join(out, "guides", f"{a.shot}_{GUIDE_KINDS[kind][0]}.mp4"))
    if os.path.exists(kf):
        shutil.copy(kf, os.path.join(out, "kf", job["start"]))
    jobs = []
    for vid, kind, strength in variants_for(guides):
        j = {k: v for k, v in job.items() if k != "id"}
        j["id"] = vid
        j["seed"] = job["seed"]
        if kind:
            name, control = GUIDE_KINDS[kind]
            j["guide"] = {"video": f"guides/{a.shot}_{name}.mp4", "kind": control, "strength": strength}
            if kind == "full" or (kind == "layout" and not a.layout_accurate):
                j["diagnostic_only"] = True
        jobs.append(j)
    bundle = {"_note": "A/B test bundle. Same keyframe, seed and prompt in every variant; only the guide differs. Jobs with diagnostic_only are never delivered.",
              "negative": cfg["negative"], "fps": cfg["fps"], "steps": cfg["steps"], "cfg": cfg["cfg"], "jobs": jobs}
    json.dump(bundle, open(os.path.join(out, "jobs.json"), "w"), indent=1)
    open(os.path.join(out, "RUNBOOK.md"), "w").write(RUNBOOK.format(shot=a.shot, n=len(jobs)))
    print(f"bundle written: {out}  ({len(jobs)} variants)")
    for n_ in notes:
        print("NOTE:", n_)
    return 0


RUNBOOK = """# A/B runbook ({shot}, {n} variants). Needs owner approval of spend and of the keyframe first.

1. On the GPU box (already set up, ComfyUI running): `python3 ab_test.py discover` -> ab_nodes.json. Send it back or read it: it lists the LTX
   guide / IC-LoRA / video-loader node classes and the control LoRA files that this ComfyUI install really has.
2. Wire the guided graph from ab_nodes.json into a copy of ltx_batch.py (the `guide` field in jobs.json says which video and strength).
   Validate the graph against /object_info before queueing (ltx_batch.py already prints VALIDATE). Do not guess node names.
   Check that the control LoRA matches the base model we actually run (LTX-2.5 22B distilled): several published IC-LoRAs target LTX-2 or 2.3.
   Guide kinds: depth and edge use a depth / edge (union) control LoRA; layout-to-render uses the official Layout-To-Render IC-LoRA at 1.0.
   The layout card describes a two-stage render. Use the same stages for ab_A_text and every variant: if layout runs in two stages, so does the control,
   otherwise the test compares pipelines and not guides. Never use a grey clay frame as the start keyframe.
3. Run variant ab_A_text first (needs no guide, works with the existing ltx_batch.py), then the guided ones. One at a time, outputs to /workspace/out/<id>.mp4.
4. Pull every output off the box, checksum, then `python3 ab_test.py score ... --motion-ref <camera-only depth guide>`. Record setup minutes, seconds per clip, VRAM, credit used.
5. The owner judges the contact sheets. Pass rule in docs/VIDEO_PIPELINE_REVIEW_2026-12-22.md section 5.
"""


def cmd_discover(a):
    base = a.comfy.rstrip("/")
    info = json.load(urllib.request.urlopen(base + "/object_info", timeout=120))
    pat = re.compile(a.pattern, re.I)
    found = {}
    for name, d in info.items():
        if pat.search(name):
            inp = d.get("input", {})
            found[name] = {"required": {k: (v[0] if isinstance(v[0], str) else "list/enum") for k, v in inp.get("required", {}).items()},
                           "optional": {k: (v[0] if isinstance(v[0], str) else "list/enum") for k, v in inp.get("optional", {}).items()}}
    loras = []
    for cls in ("LoraLoaderModelOnly", "LoraLoader", "LTXICLoRALoaderModelOnly"):
        if cls in info:
            req = info[cls]["input"]["required"]
            if "lora_name" in req and isinstance(req["lora_name"][0], list):
                loras = sorted(set(loras) | set(req["lora_name"][0]))
    control_loras = [l for l in loras if re.search(r"ic|control|depth|canny|pose|union", l, re.I)]
    json.dump({"nodes": found, "lora_files": loras, "control_lora_candidates": control_loras}, open("ab_nodes.json", "w"), indent=1)
    print(f"{len(found)} matching node classes, {len(loras)} lora files, {len(control_loras)} control-LoRA candidates -> ab_nodes.json")
    for n in sorted(found):
        print("  ", n)
    return 0


def gray_frames(path, w=160, h=88):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, h, w).astype("float32")


def motion_curve(frames):
    """Rough global horizontal shift between consecutive frames (phase correlation). A coarse camera-motion signature, not a measurement."""
    import numpy as np
    out = [0.0]
    win = np.outer(np.hanning(frames.shape[1]), np.hanning(frames.shape[2]))
    for a_, b_ in zip(frames[:-1], frames[1:]):
        A, B = np.fft.fft2((a_ - a_.mean()) * win), np.fft.fft2((b_ - b_.mean()) * win)
        R = A * B.conj()
        R /= np.maximum(np.abs(R), 1e-8)
        r = np.fft.ifft2(R).real
        iy, ix = np.unravel_index(np.argmax(r), r.shape)
        dx = ix if ix < r.shape[1] // 2 else ix - r.shape[1]
        out.append(float(dx))
    return np.array(out)


def corr(a, b):
    import numpy as np
    n = min(len(a), len(b))
    a, b = a[:n] - a[:n].mean(), b[:n] - b[:n].mean()
    d = np.linalg.norm(a) * np.linalg.norm(b)
    return float(a @ b / d) if d > 1e-8 else 0.0


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def cmd_score(a):
    from PIL import Image
    jobs = json.load(open(os.path.join(a.bundle, "jobs.json")))["jobs"]
    ref = motion_curve(gray_frames(a.motion_ref or a.beauty))
    rows, sheets = [], []
    for j in jobs:
        p = os.path.join(a.outputs, j["id"] + ".mp4")
        if not os.path.exists(p):
            rows.append((j["id"], "missing", "", "", ""))
            continue
        info = probe(p)
        c = corr(ref, motion_curve(gray_frames(p)))
        rows.append((j["id"], f"{info['w']}x{info['h']} {info['frames']}f", f"{c:+.2f}", sha256(p)[:12], ""))
        sheets.append((j["id"], p, info["frames"]))
    os.makedirs(a.report_dir, exist_ok=True)
    marks = [0.25, 0.5, 0.75, 1.0]
    if sheets:
        W, H = 320, 176
        img = Image.new("RGB", (W * len(marks), H * (len(sheets) + 1)), (20, 20, 20))
        def grab(path, n, k):
            tmp = os.path.join(a.report_dir, "_f.png")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-vf", f"select=eq(n\\,{max(0, min(n - 1, int(k * n) - 1))}),scale={W}:{H}", "-frames:v", "1", tmp], check=True)
            return Image.open(tmp).convert("RGB")
        bf = probe(a.beauty)["frames"]
        for ci, k in enumerate(marks):
            img.paste(grab(a.beauty, bf, k), (ci * W, 0))
        for ri, (vid, p, n) in enumerate(sheets, 1):
            for ci, k in enumerate(marks):
                img.paste(grab(p, n, k), (ci * W, ri * H))
        img.save(os.path.join(a.report_dir, "ab_sheet.jpg"))
    lines = ["# A/B report", "", "Top row of ab_sheet.jpg = previz (the plan). Rows below = variants in table order. Columns = 25, 50, 75, 100 % of the clip.", "",
             "| variant | size | camera-motion correlation with previz | sha256 (12) |", "|---|---|---|---|"]
    lines += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} |" for r in rows]
    lines += ["", "Correlation is a coarse hint (phase correlation of global horizontal shift). The owner's eyes decide.", "",
              "Owner checklist per variant (yes/no): one continuous glide | camera follows the planned path | no new machine shape | no slop defects (hands, morphing)",
              "", "Costs to record: setup minutes ___ | seconds per clip ___ | VRAM ___ | credit used ___", "", "Decision: ______ (guide in production / planning tool only)"]
    open(os.path.join(a.report_dir, "ab_report.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines[:12]))
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("plan", "build"):
        s = sub.add_parser(name)
        s.add_argument("--job", required=True)
        s.add_argument("--shot", required=True)
        s.add_argument("--guide", required=True, help="camera-only depth guide mp4")
        s.add_argument("--wire-guide", help="camera-only wireframe guide mp4 (render.mjs <shot> wirecam; variants E)")
        s.add_argument("--layout-guide", help="grey clay playblast mp4 (render.mjs <shot> clay; variant L)")
        s.add_argument("--layout-accurate", action="store_true", help="proxy geometry comes from official photos or CAD; without it variant L is diagnostic only")
        s.add_argument("--full-guide", help="full depth guide mp4 (diagnostic variant D only)")
        if name == "plan":
            s.add_argument("--rate", type=float, default=2.0, help="GPU $/h (AMD credit about 2.0)")
            s.add_argument("--secs-per-clip", type=float, default=240, help="estimate incl. guide overhead; replace with the measured value")
        else:
            s.add_argument("--out", default="ab_bundle")
    s = sub.add_parser("discover")
    s.add_argument("--comfy", default="http://127.0.0.1:8188")
    s.add_argument("--pattern", default=r"guide|ic.?lora|control|depth|canny|pose|loadvideo|load.?video|videohelper|vhs_")
    s = sub.add_parser("score")
    s.add_argument("--bundle", required=True)
    s.add_argument("--outputs", required=True)
    s.add_argument("--beauty", required=True, help="previz beauty mp4 (the plan)")
    s.add_argument("--motion-ref", help="camera-only depth guide mp4 for the motion score; the beauty previz has a plain background and shows no movement mid-glide")
    s.add_argument("--report-dir", default="ab_report")
    a = p.parse_args()
    sys.exit({"plan": cmd_plan, "build": cmd_build, "discover": cmd_discover, "score": cmd_score}[a.cmd](a))


if __name__ == "__main__":
    main()
