#!/bin/bash
# Robust: full-log pip install + model download. No -q, no extras, retry loop.
exec > /workspace/dl2.log 2>&1
set -u
echo "START $(date -u)"
mark() { echo "[$(date -u +%H:%M:%S)] $*"; }
PY=python3
export HF_HUB_ENABLE_HF_TRANSFER=1
export PIP_DISABLE_PIP_VERSION_CHECK=1

mark "pip install huggingface_hub (full log)"
for i in 1 2 3; do
  "$PY" -m pip install --no-input huggingface_hub 2>&1
  if "$PY" -c "import huggingface_hub; print('HF_IMPORT_OK', huggingface_hub.__version__)" 2>/dev/null; then
    mark "huggingface_hub installed on attempt $i"; break
  fi
  mark "attempt $i failed, retrying in 10s"; sleep 10
done
"$PY" -c "import huggingface_hub; print('FINAL HF_OK', huggingface_hub.__version__)" || { mark 'HF_IMPORT_FAIL_AFTER_RETRIES'; exit 5; }

MDIR=/workspace/ComfyUI/models
mkdir -p "$MDIR/checkpoints" "$MDIR/text_encoders" "$MDIR/vae" "$MDIR/loras" "$MDIR/latent_upscale_models"
mark "starting 3-model download"
"$PY" - "$MDIR" <<'PYEOF'
import os, sys
from huggingface_hub import hf_hub_download
mdir = sys.argv[1]
REPO = "comfyicu/LTX-2.5"
# exact repo file set is resolved lazily; use known filenames with fallback for TE
files = [
    ("diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors", "checkpoints/ltx-2.5-22b-distilled-comfy-int8.safetensors"),
    ("vae/ltx-2.5-video-vae-bf16.safetensors", "vae/ltx-2.5-video-vae-bf16.safetensors"),
]
try_te = [
    "text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors",
    "text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors",
]
for tn in try_te:
    try:
        p = hf_hub_download(repo_id=REPO, filename=tn, local_dir="/workspace/comfyicu_ltx25", local_dir_use_symlinks=False)
        files.append((tn, "text_encoders/gemma4-12b-ltx25.safetensors"))
        print("TE_RESOLVED", tn, flush=True)
        break
    except Exception as e:
        print("TE_TRY_FAIL", tn, repr(e)[:120], flush=True)

for src, dst in files:
    dstp = os.path.join(mdir, dst)
    if os.path.exists(dstp) and os.path.getsize(dstp) > 0:
        print("SKIP exists", dst, flush=True); continue
    print("DL", src, flush=True)
    p = hf_hub_download(repo_id=REPO, filename=src, local_dir="/workspace/comfyicu_ltx25", local_dir_use_symlinks=False)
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
