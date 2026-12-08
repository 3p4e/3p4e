#!/bin/bash
# LTX-2.5 I2V provisioning, CORRECTED (tarball ComfyUI, exact loader filenames).
# Produces the 3 model files under the names tools/vast/submit_proof.py expects.
set -u
exec > /workspace/prov.log 2>&1
echo "START $(date -u)"
mark(){ echo "[$(date -u +%H:%M:%S)] $*"; }

# ---- python ----
PY=""
for c in python3 python; do
  command -v "$c" >/dev/null 2>&1 && { PY="$c"; break; }
done
if [ -z "$PY" ]; then
  mark "no python -> apt install"
  export DEBIAN_FRONTEND=noninteractive
  apt-get update -qq >/dev/null 2>&1 || apt-get update
  apt-get install -y -qq python3 python3-venv python3-pip curl ffmpeg >/dev/null 2>&1 || true
  for c in python3 python; do
    command -v "$c" >/dev/null 2>&1 && { PY="$c"; break; }
  done
fi
[ -z "$PY" ] && { mark FATAL_NO_PYTHON; exit 10; }
mark "python=$PY ($($PY --version 2>&1))"

# ---- torch cu132 (only if missing) ----
if ! "$PY" -c "import torch; torch.cuda.is_available()" 2>/dev/null; then
  mark "install torch cu132"
  "$PY" -m pip install -q torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu132 2>&1 | tail -2
fi
"$PY" -c "import torch; assert torch.cuda.is_available(); print('CUDA_OK', torch.__version__)" || { mark CUDA_FAIL; exit 11; }

# ---- huggingface_hub ----
"$PY" -m pip install -q --upgrade pip 2>/dev/null || true
"$PY" -m pip install -q huggingface_hub 2>&1 | tail -1

# ---- ComfyUI via codeload tarball (no git) ----
mark "fetch ComfyUI tarball"
rm -rf /workspace/ComfyUI /workspace/comfy_t 2>/dev/null
mkdir -p /workspace/comfy_t
curl -sL --retry 3 --max-time 600 -o /workspace/comfy_t/cui.tar.gz \
  https://github.com/comfyanonymous/ComfyUI/archive/refs/heads/master.tar.gz || { mark CUI_TAR_FAIL; exit 12; }
tar -xzf /workspace/comfy_t/cui.tar.gz -C /workspace/comfy_t 2>/dev/null
mv /workspace/comfy_t/ComfyUI-master /workspace/ComfyUI
mark "cui main.py=$([ -f /workspace/ComfyUI/main.py ] && echo OK || echo MISSING)"

# ---- LTXVideo via tarball ----
mark "fetch LTXVideo tarball"
mkdir -p /workspace/ComfyUI/custom_nodes
curl -sL --retry 3 --max-time 600 -o /workspace/comfy_t/ltxv.tar.gz \
  https://github.com/Lightricks/ComfyUI-LTXVideo/archive/refs/heads/main.tar.gz || { mark LTX_TAR_FAIL; exit 13; }
tar -xzf /workspace/comfy_t/ltxv.tar.gz -C /workspace/comfy_t 2>/dev/null
mv /workspace/comfy_t/ComfyUI-LTXVideo-main /workspace/ComfyUI/custom_nodes/ComfyUI-LTXVideo
mark "ltxv nodes.py=$([ -f /workspace/ComfyUI/custom_nodes/ComfyUI-LTXVideo/nodes.py ] && echo OK || echo MISSING)"

# ---- requirements ----
mark "install requirements"
cd /workspace/ComfyUI
"$PY" -m pip install -q -r requirements.txt 2>&1 | tail -2
"$PY" -m pip install -q -r custom_nodes/ComfyUI-LTXVideo/requirements.txt 2>&1 | tail -2

# ---- download 3 model files with EXACT loader filenames ----
mark "download 3 model files (~50GB)"
MDIR=/workspace/ComfyUI/models
"$PY" - "$MDIR" <<'PYEOF'
import os, sys, shutil
from huggingface_hub import hf_hub_download
root = sys.argv[1]
REPO = "comfyicu/LTX-2.5"
# (source path in mirror, destination filename the loaders + submit_proof.py use)
files = [
    ("diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors",
     "checkpoints/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors"),
    ("text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors",
     "text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors"),
    ("vae/ltx-2.5-video-vae-bf16.safetensors",
     "vae/ltx-2.5-video-vae-bf16.safetensors"),
]
for src, dstrel in files:
    dst = os.path.join(root, dstrel)
    if os.path.exists(dst) and os.path.getsize(dst) > 500_000_000:
        print("SKIP", dstrel, flush=True);
        continue
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    print("DL", src, flush=True)
    p = hf_hub_download(repo_id=REPO, filename=src)
    shutil.move(p, dst)
    print("DONE", dstrel, os.path.getsize(dst)//1073741824, "GB", flush=True)
print("MODELS_OK", flush=True)
PYEOF
rc=$?
[ $rc -ne 0 ] && { mark "MODEL_DL_FAIL rc=$rc"; exit 14; }

mark "PROV_DONE"
date -u > /workspace/PROV_DONE
echo "SUCCESS $(date -u)"
