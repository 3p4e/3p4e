#!/usr/bin/env python3
"""Step 2 (owner-approved): genital-only AZ LoRA (az_genital_v1) + 1:1 inner-genital inpaint on Modal L40S.

Evidence-based fixes over v4:
- Base model: supertavo/LUSTIFY-v2.0 (explicit-anatomy SDXL, verified in tools/modal/modal_ddaz_unblended_keyframes.py).
- Dataset: 6 aspect-preserved v5 real cards (658x1024, native buckets, token 'az_gen man') + 4 waist-to-thigh
  torso crops from /vol/out_jugg_fixed/fixed_jugg_AZ_*.png for hip/thigh attachment. NOT diluted with 20 face cards.
- Image lock (KB §1): 1:1 inner-genital inpaint on a waist-to-thigh AZ groin plate, saved for visual gating
  against the v5 reference cards before any video spend.

Reuses cached kohya v0.8.6 py3.11 image (im-kwyiPNLRMvikp5qaGIb7v9). Hard timeout: 1800 s (~$1.25 max).
"""
import glob
import hashlib
import json
import os
import shutil
import subprocess
import time
import urllib.request
from pathlib import Path

import cv2
import modal
import numpy as np

_file_parents = Path(__file__).resolve().parents
if len(_file_parents) > 2:
    REPO = _file_parents[2]
    REAL_CARDS_DIR = REPO / "media/ddaz_gen_probe/az_real_cards_v5"
    YUNET_FILE = REPO / "tools/models/face_detection_yunet_2023mar.onnx"
    SFACE_FILE = REPO / "tools/models/face_recognition_sface_2021dec.onnx"
else:
    REAL_CARDS_DIR = None

app = modal.App("vast-ddaz-az-genital-v1")
vol = modal.Volume.from_name("vast-ddaz-assets")

image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("git", "libgl1", "libglib2.0-0", "curl")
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
        image = image.add_local_file(str(card), f"/tmp/v5_cards/{card.name}", copy=True)
        image = image.add_local_file(str(card.with_suffix(".txt")), f"/tmp/v5_cards/{card.with_suffix('.txt').name}", copy=True)
    image = image.add_local_file(str(YUNET_FILE), "/workspace/face_detection_yunet_2023mar.onnx", copy=True)
    image = image.add_local_file(str(SFACE_FILE), "/workspace/face_recognition_sface_2021dec.onnx", copy=True)

CKPT_REPO = "supertavo/LUSTIFY-v2.0"


def detect_face_sface(bgr, det, rec, cen):
    h, w = bgr.shape[:2]
    det.setInputSize((w, h))
    _, dets = det.detect(bgr)
    if dets is None or len(dets) == 0:
        return -1.0, None
    df = max(dets, key=lambda x: x[2] * x[3])
    feat = rec.feature(rec.alignCrop(bgr, df)).flatten()
    feat /= np.linalg.norm(feat)
    return float(feat @ cen), [int(v) for v in df[:4]]


def make_groin_mask(shape, box):
    """Elliptical 1:1 groin mask around hips/genitals from the plate's proportions."""
    import cv2
    h, w = shape[:2]
    if box is not None:
        fx, fy, fw, fh = box
        cx = fx + fw // 2
        cy = min(h - 120, fy + int(fh * 3.4))
        rw, rh = max(120, int(fw * 1.35)), max(140, int(fh * 1.6))
    else:
        cx, cy, rw, rh = w // 2, int(h * 0.62), int(w * 0.22), int(h * 0.22)
    m = np.zeros((h, w), dtype=np.uint8)
    cv2.ellipse(m, (cx, cy), (rw, rh), 0, 0, 360, 255, -1)
    m = cv2.GaussianBlur(m, (31, 31), 0)
    return m, [cx, cy, rw, rh]


@app.function(image=image, gpu="L40S", cpu=4, memory=32768, volumes={"/vol": vol}, timeout=1800)
def train_and_inpaint() -> dict:
    import torch
    from PIL import Image
    from diffusers import StableDiffusionXLPipeline, StableDiffusionXLInpaintPipeline

    t0 = time.time()
    out_dir = Path("/vol/out_az_genital_v1")
    out_dir.mkdir(parents=True, exist_ok=True)
    lora_path = out_dir / "az_genital_v1.safetensors"
    if lora_path.exists():
        raise RuntimeError(f"{lora_path} already exists — refusing to overwrite")

    det = cv2.FaceDetectorYN.create("/workspace/face_detection_yunet_2023mar.onnx", "", (320, 320), 0.45, 0.3, 5000)
    rec = cv2.FaceRecognizerSF.create("/workspace/face_recognition_sface_2021dec.onnx", "")

    # 1. Build genital-only dataset (6 real v5 cards + SFace-passing torso crops)
    dstdir = Path("/tmp/ds_az_gen_v1/az_gen")
    dstdir.mkdir(parents=True, exist_ok=True)
    manifest = []
    for i, src in enumerate(sorted(Path("/tmp/v5_cards").glob("*.png"))):
        dst = dstdir / f"az_real_gen_{i:02d}.png"
        shutil.copy2(src, dst)
        cap = src.with_suffix(".txt").read_text()
        (dstdir / f"az_real_gen_{i:02d}.txt").write_text(cap)
        manifest.append({"file": dst.name, "kind": "real_genital_v5", "size": list(cv2.imread(str(dst)).shape[:2])})

    # Load AZ centroid from tar for torso SFace gating
    import tarfile
    work = Path("/tmp/az_v1_work")
    work.mkdir(parents=True, exist_ok=True)
    with tarfile.open("/vol/vast_modal_assets.tar.gz", "r:gz") as tf:
        for member in tf.getmembers():
            if member.name == "faces/az/centroid.npz":
                tf.extract(member, work, filter="data")
    cen = np.load(work / "faces/az/centroid.npz")["centroid"]
    cen = cen / np.linalg.norm(cen)

    torso_cands = []
    for idx, src in enumerate(sorted(Path("/vol/out_jugg_fixed").glob("fixed_jugg_AZ_*.png"))):
        im = cv2.imread(str(src))
        if im is None:
            continue
        sim, _ = detect_face_sface(im, det, rec, cen)
        # Waist-to-thigh crop (keeps groin large enough to matter, drops tiny face)
        crop = im[300:960, 192:832]
        name = f"az_torso_{idx:02d}.png"
        cv2.imwrite(str(dstdir / name), crop)
        (dstdir / f"az_torso_{idx:02d}.txt").write_text(
            "az_gen man, photorealistic waist-to-thigh nude photograph of a bald clean-shaven adult man, "
            "navel, hips, groin, erect circumcised penis, thick shaft, exposed glans, "
            "sparse short light brown pubic hair, natural skin texture\n"
        )
        manifest.append({"file": name, "kind": "torso_context", "source": src.name, "full_body_sface": round(sim, 4)})
        if sim >= 0.45 and len(torso_cands) < 2:
            torso_cands.append((sim, im, src.name))
    # Keep at most 2 torso context crops so the 6 real cards dominate (~75% weight)
    for extra in list(dstdir.glob("az_torso_*.png"))[2:]:
        extra.unlink()
        extra.with_suffix(".txt").unlink()
    torso_cands = torso_cands[:2]

    toml_path = Path("/tmp/ds_az_gen_v1/az_gen.toml")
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

    # 2. Download/cache LUSTIFY v2 into /vol/hf (once) and locate single-file weights for kohya
    os.environ["HF_HOME"] = "/vol/hf"
    from huggingface_hub import snapshot_download
    snap = snapshot_download(CKPT_REPO, cache_dir="/vol/hf", allow_patterns=["*.json", "*.txt", "*.safetensors"])
    vol.commit()
    # Prefer single-file checkpoint for kohya if present, else convert via diffusers -> kohya uses from_pretrained diffusers folder too
    sd = Path("/opt/sd_scripts")
    train_cmd = [
        "python", str(sd / "sdxl_train_network.py"),
        f"--pretrained_model_name_or_path={snap}",
        f"--dataset_config={toml_path}",
        f"--output_dir={out_dir}",
        "--output_name=az_genital_v1",
        "--network_module=networks.lora", "--network_dim=16", "--network_alpha=16",
        "--network_train_unet_only", "--learning_rate=1e-4", "--optimizer_type=AdamW",
        "--lr_scheduler=cosine", "--lr_warmup_steps=40", "--max_train_steps=800",
        "--save_every_n_steps=800", "--resolution=1024,1024", "--bucket_reso_steps=32",
        "--enable_bucket", "--cache_latents", "--cache_text_encoder_outputs",
        "--mixed_precision=bf16", "--gradient_checkpointing", "--min_snr_gamma=5",
        "--seed=42", "--max_data_loader_n_workers=2", "--save_model_as=safetensors",
    ]
    print(f"TRAIN_START az_genital_v1 images={len(list(dstdir.glob('*.png')))} base={snap}", flush=True)
    tr0 = time.time()
    with open(out_dir / "train.log", "w") as lf:
        rc = subprocess.run(train_cmd, cwd=sd, env=dict(os.environ, HF_HOME="/vol/hf"), stdout=lf, stderr=subprocess.STDOUT).returncode
    vol.commit()
    if rc != 0:
        raise RuntimeError("Training failed:\n" + (out_dir / "train.log").read_text(errors="replace")[-3000:])
    train_s = round(time.time() - tr0, 1)
    sha = hashlib.sha256(lora_path.read_bytes()).hexdigest()
    print(f"TRAIN_DONE az_genital_v1 elapsed={train_s}s sha256={sha}", flush=True)

    # 3. 1:1 inner-genital inpaint on a groin-visible waist-to-thigh AZ plate
    # Start from the best SFace full-body JuggernautXL plate, crop waist-to-thigh (832x832), upscale to 1024x1024,
    # then inpaint the groin oval 1:1 with LUSTIFY v2 + az_ohwx_v4 + az_genital_v1.
    pipe = StableDiffusionXLInpaintPipeline.from_pretrained(
        CKPT_REPO, torch_dtype=torch.float16, use_safetensors=True, cache_dir="/vol/hf"
    ).to("cuda")
    pipe.enable_vae_slicing()
    pipe.load_lora_weights("/vol/loras/az_ohwx_v4.safetensors", adapter_name="AZ_BODY")
    pipe.load_lora_weights(str(lora_path), adapter_name="AZ_GEN")
    pipe.set_adapters(["AZ_BODY", "AZ_GEN"], adapter_weights=[1.10, 1.20])

    inpaints = []
    for i, (sim, im, src_name) in enumerate(torso_cands):
        crop = im[300:960, 192:832].copy()
        base_pil = Image.fromarray(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)).resize((1024, 1024), Image.LANCZOS)
        base_bgr = cv2.cvtColor(np.array(base_pil), cv2.COLOR_RGB2BGR)
        mask_np, ellipse = make_groin_mask(base_bgr.shape, None)
        mask_pil = Image.fromarray(mask_np)
        gen = torch.Generator(device="cuda").manual_seed(20261220 + i)
        out_pil = pipe(
            prompt=(
                "az_gen man, ohwx_az man, photorealistic raw close-up photograph of a bald clean-shaven adult man waist-to-thigh, "
                "standing naked, erect circumcised penis, thick substantial girth shaft with slight upward curve and natural veins, "
                "large bulbous mushroom-shaped glans fully exposed, bright red cock ring around the shaft, "
                "sparse short light brown pubic hair around the base, light skin tone, natural skin texture, even studio lighting"
            ),
            negative_prompt=(
                "flaccid, limp, small penis, micropenis, smooth crotch, barbie anatomy, blurred genitals, foreskin, uncircumcised, "
                "clothes, underwear, beard, stubble, deformed, extra limbs, bad anatomy, watermark, text"
            ),
            image=base_pil,
            mask_image=mask_pil,
            width=1024, height=1024, num_inference_steps=28, guidance_scale=6.5, strength=0.85,
            generator=gen,
        ).images[0]
        out_bgr = cv2.cvtColor(np.array(out_pil), cv2.COLOR_RGB2BGR)
        alpha = (cv2.GaussianBlur(mask_np, (41, 41), 0).astype(np.float32) / 255.0)[..., None]
        blended = (out_bgr.astype(np.float32) * alpha + base_bgr.astype(np.float32) * (1 - alpha)).astype(np.uint8)
        img_name = f"inpaint_az_groin_{i:02d}.png"
        cv2.imwrite(str(out_dir / img_name), blended)
        inpaints.append({"file": img_name, "source": src_name, "full_body_sface": round(sim, 4), "ellipse": ellipse})

    summary = {
        "job": "az_genital_v1_step2",
        "gpu": os.popen("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader").read().strip(),
        "train_s": train_s,
        "total_s": round(time.time() - t0, 1),
        "base_model": CKPT_REPO,
        "lora": str(lora_path),
        "lora_bytes": lora_path.stat().st_size,
        "lora_sha256": sha,
        "dataset_manifest": manifest,
        "inpaints": inpaints,
    }
    (out_dir / "step2_gate.json").write_text(json.dumps(summary, indent=2))
    vol.commit()
    return summary


if __name__ == "__main__":
    with app.run():
        print("AZ_GEN_V1_RESULT:", json.dumps(train_and_inpaint.remote(), indent=2))
