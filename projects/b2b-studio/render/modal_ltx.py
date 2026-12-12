"""One-shot BIG DOGMA LTX-2.5 proof of concept on Modal.

Run from the repository root after configuring the authorized Modal profile:
    modal run projects/b2b-studio/render/modal_ltx.py

Only modal_a01 is included. Models and output use the existing v2 Volume
bigdogma-ltx-cache. GPU access requires workspace billing authorization.
"""
import json
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
STUDIO = HERE.parent
volume = modal.Volume.from_name("bigdogma-ltx-cache")

image = (
    modal.Image.from_registry("pytorch/pytorch:2.8.0-cuda12.6-cudnn9-devel")
    .apt_install("ffmpeg", "git", "aria2", "curl")
    .add_local_file(HERE / "setup_full.sh", "/workspace/setup_full.sh", copy=True)
    .add_local_file(HERE / "ltx_batch.py", "/workspace/ltx_batch.py", copy=True)
    .add_local_file(HERE / "modal_jobs.json", "/workspace/v3bundle/jobs.json", copy=True)
    .add_local_file(
        STUDIO / "foton_action/kf/a01.png",
        "/workspace/v3bundle/kf/a01.png",
        copy=True,
    )
)

app = modal.App("bigdogma-ltx-poc", image=image)


@app.function(
    gpu="L40S",
    cpu=8,
    memory=65536,
    timeout=2 * 60 * 60,
    volumes={"/models": volume},
)
def render_shot() -> dict:
    import os
    import shutil
    import subprocess
    import time

    started = time.time()
    os.makedirs("/models/hf", exist_ok=True)
    os.makedirs("/models/outputs", exist_ok=True)
    os.makedirs("/workspace", exist_ok=True)
    if not os.path.islink("/workspace/hf"):
        if os.path.exists("/workspace/hf"):
            shutil.rmtree("/workspace/hf")
        os.symlink("/models/hf", "/workspace/hf")

    subprocess.run(["bash", "/workspace/setup_full.sh"], check=True)
    setup_finished = time.time()
    subprocess.run(["python3", "/workspace/ltx_batch.py"], check=True)
    render_finished = time.time()

    source = Path("/workspace/out/modal_a01.mp4")
    if not source.is_file() or source.stat().st_size < 100_000:
        raise RuntimeError("LTX completed without a valid output MP4")
    target = Path("/models/outputs/modal_a01.mp4")
    shutil.copy2(source, target)
    volume.commit()

    return {
        "shot": "modal_a01",
        "bytes": target.stat().st_size,
        "setup_seconds": round(setup_finished - started, 1),
        "render_seconds": round(render_finished - setup_finished, 1),
        "output_volume_path": "/outputs/modal_a01.mp4",
        "gpu": os.popen(
            "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader"
        ).read().strip(),
    }


@app.local_entrypoint()
def main():
    result = render_shot.remote()
    print(json.dumps(result, indent=2))
