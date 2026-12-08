#!/bin/bash
# LTX-2.5 I2V proof provisioning for a bare Vast.ai A100.
# Matches the PROVEN recipe in tools/vast/submit_proof.py exactly:
#   3 model files: distilled INT8 checkpoint + INT8 Gemma TE + video VAE.
# Runs detached; log -> /workspace/prov.log; marker -> /workspace/PROV_DONE.
set -u
exec > /workspace/prov.log 2>&1
echo "START $(date -u)"
mark() { echo "[$(date -u +%H:%M:%S)] $*"; }

# ---- python detection (install only if truly absent) ----
mark "python detection"
PY=""
for cand in python3 python; do
  if command -v "$cand" >/dev/null 2>&1; then PY="$cand"; break; fi
done
if [ -z "$PY" ]; then
  mark "no python found, installing via apt"
  export DEBIAN_FRONTEND=noninteractive
  apt-get update -qq >/dev/null 2>&1 || apt-get update
  apt-get install -y -qq python3 python3-venv python3-pip git ffmpeg >/dev/null 2>&1 || true
  for cand in python3 python; do
    if command -v "$cand" >/dev/null 2>&1; then PY="$cand"; break; fi
  done
fi
if [ -z "$PY" ]; then mark "FATAL: no python"; exit 10; fi
mark "python = $PY ($($PY --version 2>&1))"

# ---- CUDA/torch sanity ----
mark "torch check"
if ! "$PY" -c "import torch; print(torch.__version__, torch.cuda.is_available())" 2>/dev/null; then
  mark "torch missing -> installing cu132"
  "$PY" -m pip install -q torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu132 2>&1 | tail -3
fi
"$PY" -c "import torch; assert torch.cuda.is_available(); print('CUDA_OK', torch.__version__)" || { mark 'CUDA_FAIL'; exit 11; }

# ---- huggingface tooling ----
mark "installing huggingface_hub[hf_transfer]"
"$PY" -m pip install -q --upgrade pip 2>/dev/null || true
"$PY" -m pip install -q "huggingface_hub[hf_transfer]" 2>&1 | tail -2
export HF_HUB_ENABLE_HF_TRANSFER=1

# ---- ComfyUI + LTX nodes ----
MDIR=/workspace/ComfyUI/models
mkdir -p "$MDIR/checkpoints" "$MDIR/text_encoders" "$MDIR/vae" "$MDIR/loras" "$MDIR/latent_upscale_models"
mark "cloning ComfyUI"
if [ ! -d /workspace/ComfyUI/.git ]; then
  git clone --depth 1 https://github.com/comfyanonymous/ComfyUI.git /workspace/ComfyUI 2>&1 | tail -1
fi
mark "cloning ComfyUI-LTXVideo"
if [ ! -d /workspace/ComfyUI/custom_nodes/ComfyUI-LTXVideo/.git ]; then
  git clone --depth 1 https://github.com/Lightricks/ComfyUI-LTXVideo.git \
    /workspace/ComfyUI/custom_nodes/ComfyUI-LTXVideo 2>&1 | tail -1
fi
mark "installing requirements"
cd /workspace/ComfyUI
"$PY" -m pip install -q -r requirements.txt 2>&1 | tail -2
"$PY" -m pip install -q -r custom_nodes/ComfyUI-LTXVideo/requirements.txt 2>&1 | tail -2

# ---- download the 3 proven model files ----
mark "downloading 3 model files"
"$PY" - $MDIR <<'PYEOF'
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
fallback = {
    "text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors": "text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors",
}
for src, dst in wanted.items():
    use = src if src in af else fallback.get(src)
    if not use or use not in af:
        print("MISSING", src, "fallback", use, flush=True); sys.exit(20)
    dstp = os.path.join(mdir, dst)
    if os.path.exists(dstp):
        print("SKIP exists", dst); continue
    print("DL", use, flush=True)
    hf_hub_download(repo_id=REPO, filename=use,
                    local_dir="/workspace/comfyicu_ltx25",
                    local_dir_use_symlinks=False)
    tmp = os.path.join("/workspace/comfyicu_ltx25", use)
    os.makedirs(os.path.dirname(dstp), exist_ok=True)
    os.symlink(tmp, dstp)
    print("LINKED", dst, flush=True)
print("ALL_MODELS_DONE", flush=True)
PYEOF
rc=$?
if [ $rc -ne 0 ]; then mark "MODEL DL FAILED rc=$rc"; exit 13; fi

mark "PROV_DONE"
date -u > /workspace/PROV_DONE
echo "SUCCESS $(date -u)"
