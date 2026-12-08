#!/bin/bash
# Corrected LTX-2.5 ComfyUI provisioning. Fixes the prov_sunder_quick.sh bug where
# mkdir created /workspace/ComfyUI before git clone, so the main repo never cloned.
set -u
exec > /workspace/prov_fix.log 2>&1
echo "START $(date -u)"
mark() { echo "[$(date -u +%H:%M:%S)] $*"; }
PY=python3
mark "python = $PY"

mark "preserving LTXVideo custom node"
if [ -d /workspace/ComfyUI/custom_nodes/ComfyUI-LTXVideo/.git ]; then
  mv /workspace/ComfyUI/custom_nodes/ComfyUI-LTXVideo /workspace/_ltxvideo_save
  mark "moved LTXVideo to /workspace/_ltxvideo_save"
else
  mark "LTXVideo clone not found - will re-clone"
  rm -rf /workspace/_ltxvideo_save
fi

mark "removing broken ComfyUI dir"
rm -rf /workspace/ComfyUI

mark "fresh cloning ComfyUI"
if ! git clone --depth 1 https://github.com/comfyanonymous/ComfyUI.git /workspace/ComfyUI; then
  # retry master if depth-1 default branch fails
  git clone https://github.com/comfyanonymous/ComfyUI.git /workspace/ComfyUI || { mark 'CLONE_FAIL'; exit 2; }
fi
mark "ComfyUI cloned: $(cd /workspace/ComfyUI && git rev-parse --short HEAD)"

mark "restoring LTXVideo custom node"
if [ -d /workspace/_ltxvideo_save ]; then
  mkdir -p /workspace/ComfyUI/custom_nodes
  mv /workspace/_ltxvideo_save /workspace/ComfyUI/custom_nodes/ComfyUI-LTXVideo
  mark "LTXVideo restored"
else
  git clone --depth 1 https://github.com/Lightricks/ComfyUI-LTXVideo.git \
    /workspace/ComfyUI/custom_nodes/ComfyUI-LTXVideo || { mark 'LTX_CLONE_FAIL'; exit 3; }
  mark "LTXVideo re-cloned"
fi

mark "installing requirements"
cd /workspace/ComfyUI
"$PY" -m pip install -q -r requirements.txt 2>&1 | tail -3 || mark "ComfyUI req install had errors"
"$PY" -m pip install -q -r custom_nodes/ComfyUI-LTXVideo/requirements.txt 2>&1 | tail -3 || mark "LTXVideo req install had errors"
mark "requirements done"

mark "model dirs"
MDIR=/workspace/ComfyUI/models
mkdir -p "$MDIR/checkpoints" "$MDIR/text_encoders" "$MDIR/vae" "$MDIR/loras" "$MDIR/latent_upscale_models"
mark "installing huggingface_hub"
export HF_HUB_ENABLE_HF_TRANSFER=1
"$PY" -m pip install -q "huggingface_hub>=0.25" 2>&1 | tail -2

mark "downloading 3 proven model files (comfyicu/LTX-2.5)"
"$PY" - "$MDIR" <<'PYEOF'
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
    if os.path.exists(dstp) and os.path.getsize(dstp) > 0:
        print("SKIP exists", dst, flush=True); continue
    print("DL", use, flush=True)
    p = hf_hub_download(repo_id=REPO, filename=use, local_dir="/workspace/comfyicu_ltx25", local_dir_use_symlinks=False)
    os.makedirs(os.path.dirname(dstp), exist_ok=True)
    if os.path.islink(dstp): os.unlink(dstp)
    os.symlink(p, dstp)
    print("LINKED", dst, "size", os.path.getsize(dstp), flush=True)
print("ALL_MODELS_DONE", flush=True)
PYEOF
rc=$?
if [ $rc -ne 0 ]; then mark "MODEL DL FAILED rc=$rc"; exit 13; fi

mark "PROV_FIX_DONE"
date -u > /workspace/PROV_FIX_DONE
echo "SUCCESS $(date -u)"
