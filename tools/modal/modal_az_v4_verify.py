#!/usr/bin/env python3
"""Native unblended AZ v4 LoRA verification on Modal L40S (JuggernautXL v6 + az_ohwx_v4).

Run from the repository root after configuring the authorized Modal profile:
    /opt/venv/bin/modal run tools/modal/modal_az_v4_verify.py

Self-contained because `modal run <script.py>` uploads only this file to /root/.
Compares scales 1.15 and 1.25 on the canonical seeds 301 (front) and 302 (three-quarter)
against the enrolled AZ centroid (SFace >= 0.50).
"""
import json
import tarfile
import time
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
JOBS_FILE = REPO / "projects/gay-porn-videos/modal_az_v4_jobs.json"

app = modal.App("vast-ddaz-az-v4-verify")
vol = modal.Volume.from_name("vast-ddaz-assets")
image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("git", "libgl1", "libglib2.0-0")
    .pip_install("torch==2.8.0", "torchvision==0.23.0", extra_index_url="https://download.pytorch.org/whl/cu128")
    .pip_install(
        "diffusers==0.35.1", "transformers==4.55.4", "accelerate==1.10.1", "peft==0.17.1",
        "controlnet-aux==0.0.9", "safetensors", "opencv-python-headless", "numpy<2.2", "scipy",
        "insightface==0.7.3", "onnxruntime==1.20.1",
        "ftfy==6.3.1", "voluptuous==0.15.2", "schedulefree==1.4.1", "pytorch-optimizer==3.10.0",
        "prodigy-plus-schedule-free==1.9.2", "prodigyopt==1.1.2", "lion-pytorch==0.2.3",
        "tensorboard", "rich", "bitsandbytes", "imagesize==1.4.1", "omegaconf", "easydict", "toml==0.10.2",
    )
    .run_commands("git clone --depth 1 --branch v0.8.6 https://github.com/kohya-ss/sd-scripts.git /opt/sd_scripts && cd /opt/sd_scripts && test \"$(git rev-parse HEAD)\" = 683f3d6ab34891a429f1f10f847be4db3739bdfd")
)

if JOBS_FILE.exists():
    image = image.add_local_file(str(JOBS_FILE), "/workspace/modal_az_v4_jobs.json", copy=True)


@app.function(image=image, gpu="L40S", cpu=4, memory=32768, volumes={"/vol": vol}, timeout=600)
def verify_az_v4():
    import cv2
    import numpy as np
    import torch
    from diffusers import StableDiffusionXLPipeline

    cfg = json.loads(Path("/workspace/modal_az_v4_jobs.json").read_text())
    t0 = time.time()
    work = Path("/tmp/vast")
    work.mkdir(parents=True, exist_ok=True)
    with tarfile.open("/vol/vast_modal_assets.tar.gz", "r:gz") as tf:
        tf.extractall(work, filter="data")
    pipe = StableDiffusionXLPipeline.from_pretrained(
        cfg["base_model"],
        torch_dtype=torch.float16,
        cache_dir="/vol/hf",
    ).to("cuda")
    det = cv2.FaceDetectorYN.create(
        str(work / "tools/models/face_detection_yunet_2023mar.onnx"), "", (320, 320), 0.45, 0.3, 5000
    )
    rec = cv2.FaceRecognizerSF.create(str(work / "tools/models/face_recognition_sface_2021dec.onnx"), "")
    out_dir = Path(cfg["output_dir"])
    out_dir.mkdir(exist_ok=True)
    neg = cfg["negative"]
    w, h = cfg["width"], cfg["height"]
    loaded = None
    out = {}
    for job in cfg["jobs"]:
        who = job["who"]
        adapter_key = (who, job["lora"], job["scale"])
        if loaded != adapter_key:
            pipe.unload_lora_weights()
            pipe.load_lora_weights(job["lora"], adapter_name=job["id"])
            loaded = adapter_key
        pipe.set_adapters([job["id"]], adapter_weights=[job["scale"]])
        im = pipe(
            prompt=job["prompt"],
            negative_prompt=neg,
            width=w,
            height=h,
            num_inference_steps=cfg["steps"],
            guidance_scale=cfg["cfg"],
            generator=torch.Generator("cuda").manual_seed(job["seed"]),
        ).images[0]
        bgr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
        fname = f"{job['id']}.png"
        cv2.imwrite(str(out_dir / fname), bgr)
        det.setInputSize((w, h))
        _, dets = det.detect(bgr)
        best = -1.0
        box = None
        if dets is not None:
            cen = np.load(work / "faces" / who.lower() / "centroid.npz")["centroid"]
            cen = cen / np.linalg.norm(cen)
            df = sorted(dets, key=lambda x: (x[1] > 320, -(x[2] * x[3])))[0]
            feat = rec.feature(rec.alignCrop(bgr, df)).flatten()
            feat /= np.linalg.norm(feat)
            best = float(feat @ cen)
            box = [int(v) for v in df[:4]]
        passed = best >= 0.50 and box is not None and box[1] < h * 0.45
        row = {"who": who, "file": fname, "sface": round(best, 4), "box": box, "pass": passed, "bytes": (out_dir / fname).stat().st_size}
        out.setdefault(who, []).append(row)
        print(f"V4NATIVE {fname} sface={best:.4f} pass={passed} box={box}", flush=True)
    (out_dir / "verify_gate.json").write_text(json.dumps(out, indent=2))
    vol.commit()
    return {"elapsed_s": round(time.time() - t0, 1), "results": out}


if __name__ == "__main__":
    with app.run():
        print("AZ_V4_VERIFY:", json.dumps(verify_az_v4.remote(), indent=2))
