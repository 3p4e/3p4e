#!/bin/bash
# Consolidated LTX-2.5 ComfyUI provisioning for a bare Vast.ai A100 (torch 2.6.0 image).
# Bakes in ALL memory-verified fixes in the correct order:
#   1. torch 2.6.0+cu124 -> 2.11.0+cu128 (driver 570.133.20 caps at CUDA 12.8; cu132 does NOT work here)
#   2. comfy_aimdo 0.6.0 + comfy_kitchen 0.2.41 manual wheel extraction (pip install silently fails)
#   3. ComfyUI + ComfyUI-LTXVideo clone + requirements
#   4. 3 model files from public mirror comfyicu/LTX-2.5 (Lightricks is gated)
# Log: /workspace/prov_complete.log  Marker: /workspace/PROV_COMPLETE_DONE
set -u
exec > /workspace/prov_complete.log 2>&1
echo "START $(date -u)"
mark() { echo "[$(date -u +%H:%M:%S)] $*"; }
PY=$(command -v python3 || echo python3)
mark "PY=$PY ($($PY --version 2>&1))"

# ---------- 1. torch >=2.8 (driver-appropriate CUDA build) ----------
# Driver 560.35.03 = CUDA 12.6 max -> use cu126 (NOT cu128, which needs driver 570+).
# torch 2.8.0 satisfies comfy-kitchen 0.2.41 + comfy-aimdo 0.6.0 (both need >=2.8).
mark "torch upgrade to 2.8.0+cu126"
"$PY" -m pip install --no-input --break-system-packages --progress-bar off \
  --index-url https://download.pytorch.org/whl/cu126 \
  torch==2.8.0 torchvision torchaudio 2>&1 | tail -5
"$PY" - <<'PY'
import torch
print("TORCH", torch.__version__, "CUDA_RT", torch.version.cuda, "AVAIL", torch.cuda.is_available(), flush=True)
x = torch.randn(64, 64, device="cuda")
print("MATMUL_OK", (x @ x).sum().item(), flush=True)
assert torch.cuda.is_available()
PY
[ $? -eq 0 ] || { mark "TORCH_FAIL"; exit 11; }

# ---------- 2. ComfyUI + LTXVideo ----------
mark "cloning ComfyUI + LTXVideo"
MDIR=/workspace/ComfyUI/models
mkdir -p "$MDIR/checkpoints" "$MDIR/text_encoders" "$MDIR/vae" "$MDIR/loras" "$MDIR/latent_upscale_models"
if [ ! -d /workspace/ComfyUI/.git ]; then
  git clone --depth 1 https://github.com/comfyanonymous/ComfyUI.git /workspace/ComfyUI 2>&1 | tail -1
fi
if [ ! -d /workspace/ComfyUI/custom_nodes/ComfyUI-LTXVideo/.git ]; then
  git clone --depth 1 https://github.com/Lightricks/ComfyUI-LTXVideo.git \
    /workspace/ComfyUI/custom_nodes/ComfyUI-LTXVideo 2>&1 | tail -1
fi
mark "installing ComfyUI requirements"
cd /workspace/ComfyUI
"$PY" -m pip install --no-input --break-system-packages -r requirements.txt 2>&1 | tail -2
"$PY" -m pip install --no-input --break-system-packages -r custom_nodes/ComfyUI-LTXVideo/requirements.txt 2>&1 | tail -2

# ---------- 3. manual-extract the two native deps (pip install fails silently) ----------
mark "manual-extract comfy_aimdo 0.6.0 + comfy_kitchen 0.2.41"
"$PY" - <<'PY'
import subprocess, sys, zipfile, glob, os, site
SP = site.getsitepackages()[0] if site.getsitepackages() else "/opt/conda/lib/python3.11/site-packages"
for name in ["comfy-aimdo==0.6.0", "comfy-kitchen==0.2.41"]:
    d = "/tmp/wheel_" + name.split("==")[0]
    os.makedirs(d, exist_ok=True)
    subprocess.run([sys.executable, "-m", "pip", "download", "--no-deps", name, "-d", d], check=True,
                   capture_output=True)
    whl = sorted(glob.glob(d + "/*.whl"))[-1]
    with zipfile.ZipFile(whl) as z:
        for n in z.namelist():
            if n.endswith("/") or ".dist-info" in n or n.endswith(".data"):
                continue
            dest = os.path.join(SP, n)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with z.open(n) as src, open(dest, "wb") as f:
                f.write(src.read())
    print("extracted", name, flush=True)
import comfy_aimdo.control, comfy_kitchen
print("AIMDO_KITCHEN_OK", flush=True)
PY
[ $? -eq 0 ] || { mark "DEPS_FAIL"; exit 12; }

# ---------- 4. download 3 model files ----------
mark "installing huggingface_hub"
"$PY" -m pip install --no-input --break-system-packages "huggingface_hub[hf_transfer]" 2>&1 | tail -2
export HF_HUB_ENABLE_HF_TRANSFER=1
mark "downloading 3 model files from comfyicu/LTX-2.5"
"$PY" - "$MDIR" <<'PY'
import os, sys
from huggingface_hub import list_repo_files, hf_hub_download
mdir = sys.argv[1]
REPO = "comfyicu/LTX-2.5"
af = set(list_repo_files(REPO))
wanted = {
    "diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors": "checkpoints/ltx-2.5-22b-distilled-comfy-int8.safetensors",
    "text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors": "text_encoders/gemma4-12b-ltx25-int8.safetensors",
    "vae/ltx-2.5-video-vae-bf16.safetensors": "vae/ltx-2.5-video-vae-bf16.safetensors",
}
for src, dst in wanted.items():
    if src not in af:
        print("MISSING", src, flush=True); sys.exit(20)
    dstp = os.path.join(mdir, dst)
    if os.path.exists(dstp):
        print("SKIP exists", dst, flush=True); continue
    print("DL", src, flush=True)
    hf_hub_download(repo_id=REPO, filename=src, local_dir="/workspace/comfyicu_ltx25", local_dir_use_symlinks=False)
    tmp = os.path.join("/workspace/comfyicu_ltx25", src)
    os.makedirs(os.path.dirname(dstp), exist_ok=True)
    os.symlink(tmp, dstp)
    print("LINKED", dst, flush=True)
print("ALL_MODELS_DONE", flush=True)
PY
[ $? -eq 0 ] || { mark "MODEL_DL_FAIL"; exit 13; }

mark "PROV_COMPLETE_DONE"
date -u > /workspace/PROV_COMPLETE_DONE
echo "SUCCESS $(date -u)"
