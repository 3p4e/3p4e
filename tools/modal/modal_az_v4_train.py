#!/usr/bin/env python3
"""Train az_ohwx_v4 LoRA on Modal L40S using JuggernautXL v6 + kohya sd-scripts v0.8.6.

Reuses the exact cached image definition from modal_ddaz_jugg_v3.py
(im-kwyiPNLRMvikp5qaGIb7v9, Python 3.11, torch 2.8.0+cu128) so image build = $0.

Dataset (30–34 images):
  - 20 AZ face cards from vast_modal_assets.tar.gz (az_img/*_*.jpg + captions)
  - 4 clean 1:1-head JuggernautXL body plates (/vol/out_jugg_fixed/fixed_jugg_AZ_*.png)
  - SFace-filtered waist-to-thigh torso crops (only where face SFace >= 0.50)
  - 6 real AZp genital cards (az_real_cards_v4/*.png, resized 512 -> 1024 INTER_CUBIC)

Hard timeout: 1800 s (~$1.24 max on L40S + 4 CPU + 32 GiB RAM), inside free allowance.
"""
import glob
import hashlib
import json
import os
import shutil
import subprocess
import tarfile
import time
from pathlib import Path

import cv2
import modal
import numpy as np

# Only resolve repo root on the local client; inside the Modal container __file__ is /root/<script>.py
_file_parents = Path(__file__).resolve().parents
if len(_file_parents) > 2:
    REAL_CARDS_DIR = _file_parents[2] / "media/ddaz_gen_probe/az_real_cards_v4"
else:
    REAL_CARDS_DIR = None

app = modal.App("vast-ddaz-az-v4-train")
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
    .run_commands(
        "git clone --depth 1 --branch v0.8.6 https://github.com/kohya-ss/sd-scripts.git /opt/sd_scripts "
        "&& cd /opt/sd_scripts && test \"$(git rev-parse HEAD)\" = 683f3d6ab34891a429f1f10f847be4db3739bdfd"
    )
)

if REAL_CARDS_DIR is not None:
    for card in sorted(REAL_CARDS_DIR.glob("*.png")):
        image = image.add_local_file(str(card), f"/tmp/real_cards/{card.name}", copy=True)


def detect_face_sface(bgr, det, rec, cen):
    h, w = bgr.shape[:2]
    det.setInputSize((w, h))
    _, dets = det.detect(bgr)
    if dets is None or len(dets) == 0:
        return -1.0
    cands = sorted(dets, key=lambda x: (x[1] > 320, -(x[2] * x[3])))
    df = cands[0]
    feat = rec.feature(rec.alignCrop(bgr, df)).flatten()
    feat /= np.linalg.norm(feat)
    return float(feat @ cen)


@app.function(image=image, gpu="L40S", cpu=4, memory=32768, volumes={"/vol": vol}, timeout=1800)
def train_az_v4():
    t0 = time.time()
    out_dir = Path("/vol/out_jugg_v4_loras")
    out_dir.mkdir(parents=True, exist_ok=True)
    log_path = out_dir / "train_az.log"

    # Guard against concurrent writer on same output
    if (out_dir / "az_ohwx_v4.safetensors").exists():
        raise RuntimeError("/vol/out_jugg_v4_loras/az_ohwx_v4.safetensors already exists — refusing to overwrite")

    work = Path("/tmp/vast_az_v4")
    work.mkdir(parents=True, exist_ok=True)
    with tarfile.open("/vol/vast_modal_assets.tar.gz", "r:gz") as tf:
        tf.extractall(work, filter="data")

    det = cv2.FaceDetectorYN.create(str(work / "tools/models/face_detection_yunet_2023mar.onnx"), "", (320, 320), 0.45, 0.3, 5000)
    rec = cv2.FaceRecognizerSF.create(str(work / "tools/models/face_recognition_sface_2021dec.onnx"), "")
    cen = np.load(work / "faces/az/centroid.npz")["centroid"]
    cen = cen / np.linalg.norm(cen)

    dstdir = Path("/tmp/ds_az_v4/az")
    dstdir.mkdir(parents=True, exist_ok=True)
    token = "ohwx_az man,"
    manifest = []

    # 1. Face cards (20) from v3 archive
    for i, p in enumerate(sorted(glob.glob(str(work / "az_img/*_*.jpg")))):
        dst = dstdir / f"az_face_{i:03d}.jpg"
        shutil.copy2(p, dst)
        cap_p = Path(p).with_suffix(".txt")
        cap = cap_p.read_text().strip() if cap_p.exists() else f"{token} portrait of a bald clean-shaven adult man"
        (dstdir / f"az_face_{i:03d}.txt").write_text(cap + "\n")
        manifest.append({"file": dst.name, "kind": "face"})

    # 2. Clean 1:1-head JuggernautXL body plates + SFace-filtered torso crops
    fix_dir = Path("/vol/out_jugg_fixed")
    n_body = 0
    n_torso = 0
    for idx, src in enumerate(sorted(fix_dir.glob("fixed_jugg_AZ_*.png"))):
        im = cv2.imread(str(src))
        if im is None:
            continue
        pose = src.stem.replace("fixed_jugg_AZ_", "").rsplit("_", 1)[0]
        dst = dstdir / f"az_nude_{idx:03d}.png"
        shutil.copy2(src, dst)
        (dstdir / f"az_nude_{idx:03d}.txt").write_text(
            f"{token} photorealistic nude studio photograph of a bald clean-shaven adult man standing naked, soft hanging flaccid penis, natural pubic hair, natural skin texture, {pose}\n"
        )
        manifest.append({"file": dst.name, "kind": "body", "source": src.name})
        n_body += 1

        sface = detect_face_sface(im, det, rec, cen)
        if sface >= 0.50:
            torso = cv2.resize(im[300:960, 232:792], (832, 832), interpolation=cv2.INTER_CUBIC)
            tname = f"az_torso_{idx:03d}.png"
            cv2.imwrite(str(dstdir / tname), torso)
            (dstdir / f"az_torso_{idx:03d}.txt").write_text(
                f"{token} photorealistic waist-to-thigh nude photograph of a bald clean-shaven adult man, hips, pubic hair, soft hanging flaccid penis, {pose}\n"
            )
            manifest.append({"file": tname, "kind": "torso", "source": src.name, "sface": round(sface, 4)})
            n_torso += 1
        else:
            manifest.append({"file": f"torso_{src.name}", "kind": "torso_skipped_sface_below_0.50", "sface": round(sface, 4)})

    # 3. Real AZp genital cards (6) resized 512 -> 1024
    n_gen = 0
    for i, src in enumerate(sorted(Path("/tmp/real_cards").glob("*.png"))):
        im = cv2.imread(str(src))
        if im is None:
            continue
        im1024 = cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_CUBIC)
        gname = f"az_real_genital_{i:03d}.png"
        cv2.imwrite(str(dstdir / gname), im1024)
        (dstdir / f"az_real_genital_{i:03d}.txt").write_text(
            f"{token} photorealistic close-up nude photograph of an adult man groin, pubic hair, soft hanging flaccid penis, natural skin texture\n"
        )
        manifest.append({
            "file": gname, "kind": "real_genital",
            "source": src.name,
            "source_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
        })
        n_gen += 1

    toml_path = Path("/tmp/ds_az_v4/az.toml")
    toml_path.write_text(f'''[[datasets]]
resolution = [1024, 1024]
min_bucket_reso = 256
max_bucket_reso = 1024
bucket_reso_steps = 32
enable_bucket = true
  [[datasets.subsets]]
  image_dir = "{dstdir}"
  caption_extension = ".txt"
  num_repeats = 1
''')

    sd = Path("/opt/sd_scripts")
    cmd = [
        "python", str(sd / "sdxl_train_network.py"),
        "--pretrained_model_name_or_path=frankjoshua/juggernautXL_version6Rundiffusion",
        f"--dataset_config={toml_path}",
        f"--output_dir={out_dir}",
        "--output_name=az_ohwx_v4",
        "--network_module=networks.lora", "--network_dim=16", "--network_alpha=16",
        "--network_train_unet_only", "--learning_rate=1e-4", "--optimizer_type=AdamW",
        "--lr_scheduler=cosine", "--lr_warmup_steps=50", "--max_train_steps=800",
        "--save_every_n_steps=800", "--resolution=1024,1024", "--bucket_reso_steps=32",
        "--enable_bucket", "--cache_latents", "--cache_text_encoder_outputs",
        "--mixed_precision=bf16", "--gradient_checkpointing", "--min_snr_gamma=5",
        "--seed=42", "--max_data_loader_n_workers=2", "--save_model_as=safetensors",
    ]
    print(f"TRAIN_START az_ohwx_v4 face=20 body={n_body} torso={n_torso} real_genital={n_gen}", flush=True)
    env = dict(os.environ, HF_HOME="/vol/hf")
    with open(log_path, "w") as lf:
        rc = subprocess.run(cmd, cwd=sd, env=env, stdout=lf, stderr=subprocess.STDOUT).returncode
    vol.commit()
    if rc != 0:
        tail = log_path.read_text(errors="replace")[-3000:]
        raise RuntimeError(f"Training failed rc={rc}:\n{tail}")

    lora_path = out_dir / "az_ohwx_v4.safetensors"
    sha = hashlib.sha256(lora_path.read_bytes()).hexdigest()
    summary = {
        "elapsed_s": round(time.time() - t0, 1),
        "counts": {"face": 20, "body": n_body, "torso": n_torso, "real_genital": n_gen},
        "lora": str(lora_path),
        "bytes": lora_path.stat().st_size,
        "sha256": sha,
        "manifest": manifest,
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    vol.commit()
    print(f"TRAIN_DONE az_ohwx_v4 sha256={sha} elapsed_s={summary['elapsed_s']}", flush=True)
    return summary


@app.local_entrypoint()
def main():
    print("AZ_V4_RESULT:", json.dumps(train_az_v4.remote(), indent=2))
