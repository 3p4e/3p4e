"""Technogym 'First Stroke' render on Modal (LTX-2.5 distilled, same ComfyUI graph as modal_ltx.py).

Prepared 21 Dec 2026. NOT yet run. Run only after the owner has visually approved keyframes fs01..fs05.

Checks (no Modal account, no spend):   python3 projects/b2b-studio/render/modal_first_stroke.py
One-shot test (default, ~1 GPU shot):  modal run projects/b2b-studio/render/modal_first_stroke.py
Single or several ids:                 modal run ... --only fs04   |   --only fs01,fs02
All five (needs owner approval):       modal run ... --only all

Rules kept from MODAL_LTX_HANDOVER.md: reuse the existing Volume bigdogma-ltx-cache (never recreate it), one writer per
output path, accepted clips are never overwritten (re-rolls need a new id), every MP4 is validated (>100 KB, ffprobe) and
checksummed into /outputs/first_stroke/manifest.json, the app stops when the entrypoint ends. Tokens come from the
authorized Modal profile (azu-sozon); no secret appears in this file.
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDIO = HERE.parent
JOBS_FILE = STUDIO / "technogym" / "first_stroke_jobs.json"
KF_DIR = STUDIO / "technogym" / "kf"
VOLUME_NAME = "bigdogma-ltx-cache"
OUT_SUBDIR = "first_stroke"


def load_jobs():
    cfg = json.loads(JOBS_FILE.read_text())
    return cfg, {j["id"]: j for j in cfg["jobs"]}


def check_local(selected=None):
    """Local, free checks. Returns a list of problems (empty means ready)."""
    cfg, jobs = load_jobs()
    ids = list(jobs) if not selected else selected
    problems = []
    for i in ids:
        j = jobs.get(i)
        if j is None:
            problems.append(f"unknown job id {i}")
            continue
        kf = KF_DIR / j["start"]
        if not kf.is_file():
            problems.append(f"missing keyframe {kf.relative_to(STUDIO.parent)}")
        elif kf.stat().st_size < 20_000:
            problems.append(f"keyframe too small {kf.name}")
        for k in ("prompt", "seed", "w", "h", "frames"):
            if k not in j:
                problems.append(f"{i}: missing {k}")
    if len({j['seed'] for j in jobs.values()}) != len(jobs):
        problems.append("duplicate seeds")
    return problems


try:
    import modal
except ImportError:  # local check without the modal package
    modal = None

if modal is not None:
    volume = modal.Volume.from_name(VOLUME_NAME)
    image = modal.Image.from_registry("pytorch/pytorch:2.8.0-cuda12.6-cudnn9-devel").apt_install(
        "ffmpeg", "git", "aria2", "curl"
    )
    if modal.is_local():
        # copy=True bakes the files into the image; keyframes must exist before the build
        image = (
            image.add_local_file(HERE / "setup_full.sh", "/workspace/setup_full.sh", copy=True)
            .add_local_file(HERE / "ltx_batch.py", "/workspace/ltx_batch.py", copy=True)
            .add_local_file(JOBS_FILE, "/workspace/v3bundle/jobs.json", copy=True)
            .add_local_dir(KF_DIR, "/workspace/v3bundle/kf", copy=True)
        )
    app = modal.App("bigdogma-ltx-first-stroke", image=image)

    @app.function(gpu="L40S", cpu=8, memory=65536, timeout=2 * 60 * 60, volumes={"/models": volume})
    def render(ids: list) -> dict:
        import os
        import shutil
        import subprocess
        import time

        t0 = time.time()
        out_dir = Path("/models/outputs") / OUT_SUBDIR
        os.makedirs("/models/hf", exist_ok=True)
        os.makedirs(out_dir, exist_ok=True)
        os.makedirs("/workspace/out", exist_ok=True)
        if not os.path.islink("/workspace/hf"):
            if os.path.exists("/workspace/hf"):
                shutil.rmtree("/workspace/hf")
            os.symlink("/models/hf", "/workspace/hf")
        # accepted clips already in the volume are copied in so the batch skips them (never overwritten)
        for i in ids:
            prev = out_dir / f"{i}.mp4"
            if prev.is_file() and prev.stat().st_size > 100_000:
                shutil.copy2(prev, f"/workspace/out/{i}.mp4")
        subprocess.run(["bash", "/workspace/setup_full.sh"], check=True)
        t_setup = time.time()
        subprocess.run(["python3", "/workspace/ltx_batch.py", "--only", ",".join(ids)], check=True)
        t_render = time.time()

        results, problems = [], []
        manifest_path = out_dir / "manifest.json"
        manifest = json.loads(manifest_path.read_text()) if manifest_path.is_file() else {}
        for i in ids:
            src = Path(f"/workspace/out/{i}.mp4")
            dst = out_dir / f"{i}.mp4"
            if not src.is_file() or src.stat().st_size < 100_000:
                problems.append(f"{i}: no valid MP4")
                continue
            probe = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "stream=width,height,nb_frames,r_frame_rate",
                 "-of", "json", str(src)], capture_output=True, text=True)
            if probe.returncode != 0:
                problems.append(f"{i}: ffprobe failed")
                continue
            if not dst.is_file():
                shutil.copy2(src, dst)
                status = "new"
            else:
                status = "kept existing (not overwritten)"
            digest = hashlib.sha256(dst.read_bytes()).hexdigest()
            manifest[i] = {"bytes": dst.stat().st_size, "sha256": digest}
            results.append({"id": i, "status": status, "bytes": dst.stat().st_size, "sha256": digest,
                            "probe": json.loads(probe.stdout)})
        manifest_path.write_text(json.dumps(manifest, indent=2))
        volume.commit()
        return {
            "ids": ids,
            "setup_seconds": round(t_setup - t0, 1),
            "render_seconds": round(t_render - t_setup, 1),
            "results": results,
            "problems": problems,
            "gpu": os.popen("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader").read().strip(),
            "volume_path": f"/outputs/{OUT_SUBDIR}/",
        }

    @app.local_entrypoint()
    def main(only: str = "fs01"):
        _, jobs = load_jobs()
        ids = list(jobs) if only == "all" else [x.strip() for x in only.split(",") if x.strip()]
        problems = check_local(ids)
        if problems:
            raise SystemExit("Not ready:\n - " + "\n - ".join(problems))
        print(json.dumps(render.remote(ids), indent=2))
        print(f"Next: modal volume get {VOLUME_NAME} outputs/{OUT_SUBDIR} ./first_stroke_out ; "
              f"compare sha256 with manifest.json ; modal app list (confirm stopped)")


if __name__ == "__main__":
    probs = check_local()
    print(json.dumps({"jobs": len(load_jobs()[1]), "problems": probs}, indent=2))
    sys.exit(1 if probs else 0)
