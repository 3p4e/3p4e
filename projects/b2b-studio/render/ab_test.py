#!/usr/bin/env python3
"""A/B test: does a previz depth guide make LTX-2.5 follow a planned camera move better than text alone?

Runs in four steps. 'plan', 'build' and 'score' run anywhere (no GPU); 'discover' runs ON the GPU box next to ComfyUI.
Nothing here spends money or contacts a service except 'discover', which only reads the local ComfyUI.

  G=previz/out; J="--job ../technogym/first_stroke_jobs.json --shot fs04"
  STAGE 1 (about 6 clips), the adapter made for this job:   P="--clay-guide $G/fs04_clay/fs04.mp4"
  STAGE 2, only if stage 1 fails:
  P="--guide $G/fs04_depthcam/fs04.mp4 --wire-guide $G/fs04_wirecam/fs04.mp4 --full-guide $G/fs04_depth/fs04.mp4"
  python3 ab_test.py plan  $J $P
  python3 ab_test.py build $J $P --out ab_bundle
  python3 ab_test.py discover                        (on the box; writes ab_nodes.json)
  python3 ab_test.py score --bundle ab_bundle/fs04 --outputs <dir with ab_*.mp4> --beauty $G/fs04/fs04.mp4
  python3 ab_test.py selftest                        (checks the scorer on synthetic clips with a known answer; run it before trusting a score)

Variants (same start keyframe, same prompt, same steps; only the guide differs; every variant runs the same set of seeds):
  ab_A_text       text only (control)
  ab_F10_clay     grey clay playblast through Lightricks' LTX-2.5 IC-LoRA Layout-To-Render, strength 1.0. Runs with run_layout.sh, not ComfyUI.
                  The clay blocks DO appear as objects in the shot, so blocks and keyframe must show what the client may see.
  ab_B06_cam      camera-only depth guide, strength 0.6
  ab_B09_cam      camera-only depth guide, strength 0.9
  ab_E06_wirecam  camera-only edge guide, strength 0.6 (needs an edge/Canny or union control). Skipped unless --wire-guide is given
  ab_E09_wirecam  camera-only edge guide, strength 0.9
  ab_D09_full     full depth guide incl. generic product blocks, strength 0.9. DIAGNOSTIC ONLY, never for delivery
                  (it carries invented product geometry). One seed. Skipped unless --full-guide is given.
Clip ids get _s1, _s2 ... per seed. One seed cannot tell a guide effect from luck, so the default is 3.
Wan 2.2 Fun Control / Fun Camera is a separate follow-up on the same bundle (different workflow); see the review doc.
"""
import argparse, hashlib, json, os, re, shlex, shutil, statistics, subprocess, sys, urllib.request, warnings

VARIANTS = [("ab_A_text", None, None), ("ab_F10_clay", "clay", 1.0), ("ab_B06_cam", "cam", 0.6), ("ab_B09_cam", "cam", 0.9),
            ("ab_E06_wirecam", "wirecam", 0.6), ("ab_E09_wirecam", "wirecam", 0.9), ("ab_D09_full", "full", 0.9)]
# guide kind -> (CLI attribute, file suffix in the bundle, control type the GPU graph needs)
GUIDES = {"clay": ("clay_guide", "clay", "layout"),
          "cam": ("guide", "depthcam", "depth"), "wirecam": ("wire_guide", "wirecam", "canny"), "full": ("full_guide", "depthfull", "depth")}


def clips(a):
    """(clip id, guide kind, strength, seed offset) for every clip in the test; the diagnostic runs one seed only."""
    for vid, kind, strength in VARIANTS:
        if kind and not getattr(a, GUIDES[kind][0]):
            continue
        for k in range(1 if kind == "full" else a.seeds):
            yield f"{vid}_s{k + 1}", kind, strength, k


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


def check(cfg, job, a):
    problems, notes = [], []
    n = job["frames"]
    if (n - 1) % 8:
        problems.append(f"frames {n} is not 8n+1 (LTX needs 73, 97, 121 ...)")
    seen = {}
    for attr, suffix, _ in GUIDES.values():
        path = getattr(a, attr)
        if not path:
            continue
        g, digest = probe(path), sha256(path)
        if g["frames"] != n:
            problems.append(f"{suffix} guide has {g['frames']} frames, job needs {n}")
        if (g["w"], g["h"]) != (job["w"], job["h"]):
            problems.append(f"{suffix} guide is {g['w']}x{g['h']}, job is {job['w']}x{job['h']}")
        if digest in seen:
            problems.append(f"{suffix} and {seen[digest]} guides are the same file")
        seen[digest] = suffix
    if not seen:
        problems.append("no guide given: pass --clay-guide (stage 1) and/or --guide, --wire-guide, --full-guide")
    if a.clay_guide and (job["w"] % 64 or job["h"] % 64):
        problems.append(f"Layout-To-Render needs width and height divisible by 64, job is {job['w']}x{job['h']}")
    kf = os.path.join(os.path.dirname(os.path.abspath(a.job)), "kf", job["start"])
    if not os.path.exists(kf):
        notes.append(f"keyframe {job['start']} not made yet (needs owner approval before any render): {kf}")
    return problems, notes, kf


def cmd_plan(a):
    cfg, job = load_job(a.job, a.shot)
    problems, notes, _ = check(cfg, job, a)
    todo = list(clips(a))
    n_var = len(todo)
    secs = a.secs_per_clip
    cost = n_var * secs / 3600 * a.rate
    print(f"shot {a.shot}: {n_var} clips ({len({c[0].rsplit('_s', 1)[0] for c in todo})} variants, {a.seeds} seeds) x ~{secs:.0f} s per clip at ${a.rate}/h = about ${cost:.2f} of GPU time (render only, estimate)")
    print("  add setup time separately (see AMD_FIRST_STROKE_PLAN.md); run all variants on the box that is already set up")
    for p in problems:
        print("PROBLEM:", p)
    for n_ in notes:
        print("NOTE:", n_)
    print("READY" if not problems else "NOT READY")
    return 0 if not problems else 1


def cmd_build(a):
    cfg, job = load_job(a.job, a.shot)
    problems, notes, kf = check(cfg, job, a)
    if problems:
        sys.exit("fix first: " + "; ".join(problems))
    out = os.path.join(a.out, a.shot)
    os.makedirs(os.path.join(out, "guides"), exist_ok=True)
    os.makedirs(os.path.join(out, "kf"), exist_ok=True)
    for attr, suffix, _ in GUIDES.values():
        if getattr(a, attr):
            shutil.copy(getattr(a, attr), os.path.join(out, "guides", f"{a.shot}_{suffix}.mp4"))
    if os.path.exists(kf):
        shutil.copy(kf, os.path.join(out, "kf", job["start"]))
    if a.clay_guide:                                    # the keyframe for the clay variant must be painted over this exact frame
        sh(["ffmpeg", "-y", "-v", "error", "-i", a.clay_guide, "-frames:v", "1", os.path.join(out, "kf", "clay_first_frame.png")])
        with open(os.path.join(out, "run_layout.sh"), "w") as f:
            f.write(LAYOUT_SH.format(shot=a.shot, start=job["start"], prompt=shlex.quote(job["prompt"]), w=job["w"], h=job["h"], n=job["frames"],
                                     fps=cfg["fps"], seeds=" ".join(str(job["seed"] + k) for k in range(a.seeds))))
    jobs = []
    for vid, kind, strength, k in clips(a):
        j = {**job, "id": vid, "seed": job["seed"] + k}
        if kind:
            _, suffix, control = GUIDES[kind]
            j["guide"] = {"video": f"guides/{a.shot}_{suffix}.mp4", "kind": control, "strength": strength}
        jobs.append(j)
    bundle = {"_note": "A/B test bundle. Same keyframe, prompt and seed set in every variant; only the guide differs. D09 is diagnostic only.",
              "negative": cfg["negative"], "fps": cfg["fps"], "steps": cfg["steps"], "cfg": cfg["cfg"], "jobs": jobs}
    json.dump(bundle, open(os.path.join(out, "jobs.json"), "w"), indent=1)
    open(os.path.join(out, "RUNBOOK.md"), "w").write(RUNBOOK.format(shot=a.shot, n=len(jobs)))
    print(f"bundle written: {out}  ({len(jobs)} clips)")
    for n_ in notes:
        print("NOTE:", n_)
    return 0


LAYOUT_SH = """#!/usr/bin/env bash
# ab_F10_clay_s*: LTX-2.5 IC-LoRA Layout-To-Render, two-stage distilled. Same command line as projects/az/clay/run_mt.py (worked at 1280x704), without any AZ LoRA.
# Run from the bundle folder on the GPU box. HF = weights folder, LTX = checkout of Lightricks/LTX-2 (uv env ready), OUT = output folder.
set -euo pipefail
HF=${{HF:-/workspace/hf}}; LTX=${{LTX:-/workspace/LTX-2}}; OUT=${{OUT:-/workspace/out}}; B=$(cd "$(dirname "$0")" && pwd); mkdir -p "$OUT"
[ -s "$B/kf/{start}" ] || {{ echo "missing approved keyframe kf/{start} (paint it over kf/clay_first_frame.png; never use the grey frame itself)"; exit 2; }}
k=0
for seed in {seeds}; do
  k=$((k + 1)); dst="$OUT/ab_F10_clay_s$k.mp4"; [ -s "$dst" ] && continue
  (cd "$LTX" && uv run python -m ltx_pipelines.ic_lora \\
    --transformer-path "$HF/diffusion_models/ltx-2.5-22b-distilled-transformer-bf16.safetensors" \\
    --text-encoder-path "$HF/text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors" \\
    --video-vae-path "$HF/vae/ltx-2.5-video-vae-bf16.safetensors" --audio-vae-path "$HF/vae/ltx-2.5-audio-vae-bf16.safetensors" \\
    --spatial-upsampler-path "$HF/latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors" \\
    --lora "$HF/ic/ltx-2.5-22b-ic-lora-layout-to-render-1.0.safetensors" 1.0 --stage-2-ic-lora \\
    --video-conditioning "$B/guides/{shot}_clay.mp4" 1.0 --image "$B/kf/{start}" -1 1.0 --prompt {prompt} \\
    --width {w} --height {h} --num-frames {n} --frame-rate {fps} --seed "$seed" --output-path "$dst")
done
"""

RUNBOOK = """# A/B runbook ({shot}, {n} clips). Needs owner approval of spend and of the keyframe first.

0. STAGE 1 first: ab_A_text (ltx_batch.py) and ab_F10_clay (`bash run_layout.sh`). If F passes, stop: the other guides are not needed.
   The keyframe is painted over kf/clay_first_frame.png so product and room sit exactly where the clay has them; use the same keyframe for A.
   Known limit: A runs in ComfyUI (one stage, int8 weights), F in Lightricks' two-stage pipeline (bf16). Judge camera and geometry, not sharpness.
   Steps 1 and 2 below are STAGE 2 only. Depth and edge control for LTX-2.5 = Union Control, whose card is trained on LTX-2.3; use the official
   LTX-2.5 workflow file (LTX-2.5_ICLoRA_Union_Control_Distilled.json) as the graph. Its reference video runs at half the output size.
1. On the GPU box (already set up, ComfyUI running): `python3 ab_test.py discover` -> ab_nodes.json. Send it back or read it: it lists the LTX
   guide / IC-LoRA / video-loader node classes and the control LoRA files that this ComfyUI install really has.
2. Wire the guided graph from ab_nodes.json into a copy of ltx_batch.py (the `guide` field in jobs.json says which video, control type (depth or canny) and strength).
   The stock ltx_batch.py has no guide nodes and refuses these jobs on purpose; remove that check only in the copy that wires them.
   Validate the graph against /object_info before queueing (ltx_batch.py already prints VALIDATE). Do not guess node names.
   Check that the control LoRA matches the base model we actually run (LTX-2.5 22B distilled): several published IC-LoRAs target LTX-2 or 2.3.
3. Run ab_A_text_s1.. first (`--only ab_A_text_s1,ab_A_text_s2,ab_A_text_s3`; no guide, works with the existing ltx_batch.py), then the guided ones. One at a time, outputs to /workspace/out/<id>.mp4.
4. Pull every output off the box, checksum, then `python3 ab_test.py score ...`. Record setup minutes, seconds per clip, VRAM, credit used.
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


def gray_frames(path, w=320, h=176):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, h, w).astype("float32")


def motion_curve(frames, band=(0.0, 0.4)):
    """Horizontal background shift per frame (px at 320 wide, + = camera moves right), by phase correlation.
    Only the top band is used: in a tracking shot the product stays still in frame and would hide the camera move."""
    import numpy as np
    f = frames[:, int(band[0] * frames.shape[1]):int(band[1] * frames.shape[1])]
    f = f - f.mean(axis=(1, 2), keepdims=True)
    F = np.fft.fft2(f * np.outer(np.hanning(f.shape[1]), np.hanning(f.shape[2])))
    out = [0.0]
    for t in range(1, len(f)):
        if min(f[t - 1].std(), f[t].std()) < 1.0:      # flat background: nothing to track
            out.append(float("nan"))
            continue
        R = F[t - 1] * F[t].conj()
        row = np.fft.ifft2(R / np.maximum(np.abs(R), 1e-6 * np.abs(R).max())).real[0]
        i = int(np.argmax(row))
        l, c, r = row[i - 1], row[i], row[(i + 1) % len(row)]
        d = l - 2 * c + r
        x = i + (0.5 * (l - r) / d if abs(d) > 1e-9 else 0.0)
        out.append(float(x if x < len(row) / 2 else x - len(row)))
    out = np.array(out)
    k = np.pad(out, 2, mode="edge")                     # 5-frame median removes single-frame mis-locks
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)  # all-NaN windows stay NaN on purpose
        return np.nanmedian(np.stack([k[i:i + len(out)] for i in range(5)]), axis=0)


def planned_curve(path):
    """Sideways camera speed per frame from camera.json (written by render.mjs). This is the plan itself, not an estimate from pixels."""
    import numpy as np
    fr = json.load(open(path))["frames"]
    p, r = np.array([x["pos"] for x in fr]), np.array([x["right"] for x in fr])
    return np.concatenate([[0.0], (np.diff(p, axis=0) * r[1:]).sum(1)])


def follow(plan, curve):
    """Agreement with the plan, -1..1 (cosine, no mean removed, so a constant drift does not pass and a reversed move is negative)."""
    import numpy as np
    n = min(len(plan), len(curve))
    a_, b_ = plan[1:n], curve[1:n]
    ok = np.isfinite(b_)
    if ok.mean() < 0.8:
        return None
    a_, b_ = a_[ok], b_[ok]
    d = np.linalg.norm(a_) * np.linalg.norm(b_)
    return float(a_ @ b_ / d) if d > 1e-6 else 0.0


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def cmd_score(a):
    from PIL import Image
    jobs = json.load(open(os.path.join(a.bundle, "jobs.json")))["jobs"]
    cam = a.plan or os.path.join(os.path.dirname(a.beauty), "camera.json")
    if not os.path.exists(cam):
        sys.exit(f"no planned camera path at {cam}; re-run render.mjs for the beauty pass")
    plan = planned_curve(cam)
    if abs(plan).max() < 1e-6:
        sys.exit("the planned camera has no sideways move; this score does not apply to the shot")
    rows, sheets, scores, base = [], [], {}, {}
    for j in jobs:                                      # text-only clips per seed, to detect guides that were silently ignored
        p = os.path.join(a.outputs, j["id"] + ".mp4")
        if not j.get("guide") and os.path.exists(p):
            base[j["seed"]] = gray_frames(p)
    for j in jobs:
        p = os.path.join(a.outputs, j["id"] + ".mp4")
        if not os.path.exists(p):
            rows.append((j["id"], "missing", "", "", ""))
            continue
        info, fr = probe(p), gray_frames(p)
        c = follow(plan, motion_curve(fr))
        scores.setdefault(j["id"].rsplit("_s", 1)[0], []).append(c)
        diff = "control"
        if j.get("guide"):
            b = base.get(j["seed"])
            n = min(len(b), len(fr)) if b is not None else 0
            d = float(abs(b[:n] - fr[:n]).mean()) if n else None
            diff = "no text-only clip" if d is None else f"{d:.1f}" + (" SAME AS TEXT-ONLY: guide was not applied" if d < 0.5 else "")
        rows.append((j["id"], f"{info['w']}x{info['h']} {info['frames']}f", "not measurable" if c is None else f"{c:+.2f}", diff, sha256(p)[:12]))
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
             "| clip | size | follows planned camera (-1..1) | pixel difference from text-only, same seed | sha256 (12) |", "|---|---|---|---|---|"]
    lines += ["| " + " | ".join(r) + " |" for r in rows]
    lines += ["", "| variant | clips measured | lowest | median | highest |", "|---|---|---|---|---|"]
    for v, c in scores.items():
        k = sorted(x for x in c if x is not None)
        lines.append(f"| {v} | {len(k)} of {len(c)} | " + (f"{k[0]:+.2f} | {statistics.median(k):+.2f} | {k[-1]:+.2f} |" if k else "- | - | - |"))
    lines += ["", "The score compares sideways background motion (top 40 % of the frame) with the planned camera path. It does not see product shape, speed scale or defects. "
              "A guide only wins if its LOWEST seed beats the text-only MEDIAN. The owner's eyes decide.", "",
              "Owner checklist per variant (yes/no): one continuous glide | camera follows the planned path | no new machine shape | no guide columns or lines printed into the room | product still matches the keyframe | no slop defects (hands, morphing)",
              "", "Costs to record: setup minutes ___ | seconds per clip ___ | VRAM ___ | credit used ___", "", "Decision: ______ (guide in production / planning tool only)"]
    open(os.path.join(a.report_dir, "ab_report.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines[4:]))
    return 0


def cmd_selftest(a):
    """Synthetic tracking shots with a known answer: textured background moves, a big foreground 'product' stays still, plus grain."""
    import numpy as np
    rng = np.random.default_rng(1)
    n, h, w = 121, 176, 320
    plan = np.zeros(n)
    plan[19:101] = np.minimum(1, np.minimum(np.arange(82) + 1, 82 - np.arange(82)) / 10)
    spec = np.fft.rfft2(rng.normal(size=(h, 2048))) / (1 + 40 * np.hypot(np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(2048)[None]))
    wall = np.fft.irfft2(spec, s=(h, 2048))
    wall = 110 + 30 * wall / wall.std()

    def clip(speed, texture=1.0):
        pos, xs, out = 600 + np.cumsum(speed), np.arange(w), []
        for x in pos:
            i = int(np.floor(x)); f = x - i
            fr = 110 + texture * ((1 - f) * wall[:, i + xs] + f * wall[:, i + xs + 1] - 110)
            fr[80:130, 60:260] = 200
            out.append(fr + rng.normal(0, 2 if texture else 0, fr.shape))
        return np.array(out, dtype="float32")

    cases = [("follows the plan", clip(plan * 4), lambda s: s > 0.95), ("camera never moves", clip(plan * 0), lambda s: abs(s) < 0.3),
             ("moves the wrong way", clip(-plan * 4), lambda s: s < -0.95), ("stops half way", clip(np.where(np.arange(n) < 60, plan, 0) * 4), lambda s: 0.5 < s < 0.85),
             ("flat background", clip(plan * 4, 0.0), lambda s: s is None)]
    bad = 0
    for name, fr, ok in cases:
        s = follow(plan, motion_curve(fr))
        good = bool(ok(s))
        bad += not good
        print(f"{'ok  ' if good else 'FAIL'} {name}: {'not measurable' if s is None else f'{s:+.2f}'}")
    return 1 if bad else 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("plan", "build"):
        s = sub.add_parser(name)
        s.add_argument("--job", required=True)
        s.add_argument("--shot", required=True)
        s.add_argument("--guide", help="camera-only depth guide mp4 (variants B)")
        s.add_argument("--clay-guide", help="clay playblast mp4 from 'render.mjs <shot> clay' (variant F, test this first)")
        s.add_argument("--wire-guide", help="camera-only edge guide mp4 from 'render.mjs <shot> wirecam' (variants E)")
        s.add_argument("--seeds", type=int, default=3, help="seeds per variant (default 3)")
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
    s.add_argument("--plan", help="camera.json (default: next to --beauty)")
    s.add_argument("--report-dir", default="ab_report")
    sub.add_parser("selftest")
    a = p.parse_args()
    sys.exit({"plan": cmd_plan, "build": cmd_build, "discover": cmd_discover, "score": cmd_score, "selftest": cmd_selftest}[a.cmd](a))


if __name__ == "__main__":
    main()
