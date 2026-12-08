#!/bin/bash
# No-pip model download via direct HTTPS. Matches submit_sunder_batch.py constants
# and ComfyUI loader folders exactly (UNETLoader->diffusion_models,
# CLIPLoader->text_encoders, VAELoader->vae).
exec > /workspace/curl_dl.log 2>&1
set -u
echo "START $(date -u)"
mark() { echo "[$(date -u +%H:%M:%S)] $*"; }
BASE="https://huggingface.co/comfyicu/LTX-2.5/resolve/main"
M=/workspace/ComfyUI/models
mkdir -p "$M/diffusion_models" "$M/text_encoders" "$M/vae"

# use aria2c if present (fast multi-conn), else wget -c, else curl
DLTOOL=""
if command -v aria2c >/dev/null 2>&1; then DLTOOL=aria2c
elif command -v wget >/dev/null 2>&1; then DLTOOL=wget
elif command -v curl >/dev/null 2>&1; then DLTOOL=curl
fi
mark "download tool = $DLTOOL"

dl() {
  local url="$1" dst="$2"
  if [ -s "$dst" ]; then mark "SKIP exists $dst ($(stat -c%s "$dst") bytes)"; return 0; fi
  case "$DLTOOL" in
    aria2c) aria2c -x16 -s16 -c -d "$(dirname "$dst")" -o "$(basename "$dst")" "$url" ;;
    wget)    wget -c --tries=5 --timeout=60 -O "$dst.part" "$url" && mv "$dst.part" "$dst" ;;
    curl)    curl -L -C - --retry 5 -o "$dst" "$url" ;;
  esac
  [ -s "$dst" ] && { mark "DONE $dst ($(stat -c%s "$dst") bytes)"; return 0; }
  mark "FAILED $dst"; return 1
}

mark "downloading 3 files"
dl "$BASE/diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors" "$M/diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors" || exit 11
dl "$BASE/text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors" "$M/text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors" || exit 12
dl "$BASE/vae/ltx-2.5-video-vae-bf16.safetensors" "$M/vae/ltx-2.5-video-vae-bf16.safetensors" || exit 13
mark "ALL_DONE"
date -u > /workspace/DL_DONE
echo "SUCCESS $(date -u)"
