#!/bin/bash
# Fix remaining defects on box 61677130 (US Delaware RTX A6000 48GB):
#   1. ComfyUI SOURCE never cloned (mkdir-before-clone made dir non-empty).
#      -> clone to temp, rsync --ignore-existing into /workspace/ComfyUI so the
#         already-downloaded models/ and custom_nodes/ survive.
#   2. Model filenames must MATCH submit_sunder_batch.py constants EXACTLY:
#        UNET="ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors"
#        TE  ="gemma4-12b-with-proj-ltx-2.5-bf16.safetensors"         (bf16, NOT int8)
#        VVAE="ltx-2.5-video-vae-bf16.safetensors"
#      -> download the bf16 TE via curl; symlink the real files to those exact names.
# Log: /workspace/fix_source.log  Marker: /workspace/FIX_SOURCE_DONE
set -u
exec > /workspace/fix_source.log 2>&1
echo "START $(date -u)"
mark() { echo "[$(date -u +%H:%M:%S)] $*"; }
MDIR=/workspace/ComfyUI/models
SRC=/workspace/comfyicu_ltx25
REPO=https://huggingface.co/comfyicu/LTX-2.5/resolve/main

# ---------- 1. ComfyUI source ----------
mark "fix ComfyUI source"
if [ ! -f /workspace/ComfyUI/main.py ]; then
  rm -rf /workspace/ComfyUI_src
  git clone --depth 1 https://github.com/comfyanonymous/ComfyUI.git /workspace/ComfyUI_src 2>&1 | tail -1
  rsync -a --ignore-existing /workspace/ComfyUI_src/ /workspace/ComfyUI/
  rm -rf /workspace/ComfyUI_src
  echo "SOURCE_MERGED"
else
  echo "SOURCE_ALREADY_PRESENT"
fi
ls -la /workspace/ComfyUI/main.py /workspace/ComfyUI/requirements.txt 2>&1

# ---------- 2. install ComfyUI requirements (filter out torch + native-extracted deps) ----------
mark "install ComfyUI requirements (filtered)"
cd /workspace/ComfyUI
if [ -f requirements.txt ]; then
  grep -viE '^\s*(torch|torchvision|torchaudio|comfy-aimdo|comfy-kitchen)([=<>]|\s|$)' requirements.txt > /tmp/req_fixed.txt
  python3 -m pip install --no-input --break-system-packages -r /tmp/req_fixed.txt 2>&1 | tail -4
else
  echo "NO requirements.txt"
fi

# ---------- 3. download bf16 gemma TE (proven submit constant) via curl ----------
mark "download bf16 gemma TE"
TE_DIR="$MDIR/text_encoders"
mkdir -p "$TE_DIR"
TE_SRC_URL="$REPO/text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors"
TE_NAME="gemma4-12b-with-proj-ltx-2.5-bf16.safetensors"
if [ -L "$TE_DIR/$TE_NAME" ] || [ -f "$TE_DIR/$TE_NAME" ]; then
  echo "SKIP bf16 TE present"
else
  echo "DL bf16 TE from $TE_SRC_URL"
  curl -sL --max-time 3600 -o "$SRC/text_encoders/$TE_NAME" "$TE_SRC_URL"
  ln -sf "$SRC/text_encoders/$TE_NAME" "$TE_DIR/$TE_NAME"
  echo "LINKED $TE_DIR/$TE_NAME"
fi

# ---------- 4. fix symlink names to EXACT proven constants ----------
mark "fix model symlink names"
rm -f "$MDIR/checkpoints/ltx-2.5-22b-distilled-comfy-int8.safetensors"
rm -f "$MDIR/text_encoders/gemma4-12b-ltx25-int8.safetensors"
UNETNAME="ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors"
VVAENAME="ltx-2.5-video-vae-bf16.safetensors"
mkdir -p "$MDIR/checkpoints" "$MDIR/diffusion_models" "$MDIR/vae"
ln -sf "$SRC/diffusion_models/$UNETNAME" "$MDIR/checkpoints/$UNETNAME"
ln -sf "$SRC/diffusion_models/$UNETNAME" "$MDIR/diffusion_models/$UNETNAME"
ln -sf "$SRC/vae/$VVAENAME" "$MDIR/vae/$VVAENAME"

# ---------- 5. verify ----------
mark "verify"
echo "--- checkpoints ---"; ls -la "$MDIR/checkpoints/"
echo "--- text_encoders ---"; ls -la "$MDIR/text_encoders/"
echo "--- vae ---"; ls -la "$MDIR/vae/"
echo "--- main.py present ---"; ls -la /workspace/ComfyUI/main.py
echo "--- bf16 TE bytes ---"; stat -c '%s' "$SRC/text_encoders/$TE_NAME" 2>/dev/null || echo MISSING
mark "FIX_SOURCE_DONE"
date -u > /workspace/FIX_SOURCE_DONE
echo "SUCCESS $(date -u)"