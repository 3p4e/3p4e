#!/bin/bash
# Standalone: install huggingface_hub + download the 3 proven LTX-2.5 INT8 models.
# Runs detached; log -> /workspace/dl.log; marker -> /workspace/DL_DONE.
exec > /workspace/dl.log 2>&1
set -u
echo "START $(date -u)"
mark() { echo "[$(date -u +%H:%M:%S)] $*"; }
PY=python3
export HF_HUB_ENABLE_HF_TRANSFER=1

mark "install huggingface_hub"
"$PY" -m pip install -q "huggingface_hub>=0.25" "huggingface_hub[hf_transfer]" 2>&1 | tail -5 || true
"$PY" -c "import huggingface_hub; print('HF_OK', huggingface_hub.__version__)" || { mark 'HF_IMPORT_FAIL'; exit 5; }

MDIR=/workspace/ComfyUI/models
mkdir -p "$MDIR/checkpoints" "$MDIR/text_encoders" "$MDIR/vae" "$MDIR/loras" "$MDIR/latent_upscale_models"
mark "starting 3-model download"
"$PY" - "$MDIR" <<'PYEOF'
import os, sys
try:
    from huggingface_hub import list_repo_files, hf_hub_download
except Exception:
    from huggingface_hub import list_repo_files
    from huggingface_hub import hf_hub_download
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
mark "DL_DONE"
date -u > /workspace/DL_DONE
echo "SUCCESS $(date -u)"
