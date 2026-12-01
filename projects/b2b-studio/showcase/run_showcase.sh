#!/bin/bash
# Showcase films on one GPU box (owner 1 Dec: innovative showcase animations, top 8 of the concept book).
# usage: run_showcase.sh <film id> [film id ...]        e.g. run_showcase.sh riviera smokva shipbottle
# Needs /workspace/showcase/ = this folder (films/, *.py) and, for branded films, the official product photos staged as
#   /workspace/showcase/refs/<film>/<key>.png  (keys and source pages: films/<film>/keyframes/kf_prompts.json "references").
# Stage markers go to /workspace/showcase.log; the relay pulls out/ and kf/ as files appear (pattern of projects/az/box/trickle.sh).
export PATH=/venv/main/bin:/root/.local/bin:/usr/local/nvidia/bin:/usr/local/cuda/bin:/opt/conda/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
S=/workspace/showcase; L(){ echo "$(date +%T) $*" >> /workspace/showcase.log; }
[ $# -gt 0 ] || { echo "usage: $0 <film id> [...]"; exit 1; }
L START "$@"
# 1. ComfyUI + LTX nodes + distilled model (idempotent), then the dev transformer and the Qwen keyframe models
[ -f /workspace/render/setup_full.sh ] && bash /workspace/render/setup_full.sh >> /workspace/setup.log 2>&1
get(){ for t in 1 2 3 4 5 6; do [ -f "$2/$(basename $1)" ] && [ ! -f "$2/$(basename $1).aria2" ] && break
        aria2c -q -x 16 -s 16 -k 20M --file-allocation=none -c -d "$2" -o "$(basename $1)" "https://huggingface.co/$1"; sleep 3; done
       [ -f "$2/$(basename $1)" ] && L GOT "$(basename $1)" || L GET_FAIL "$1"; }
CM=/workspace/ComfyUI/models; mkdir -p $CM/diffusion_models $CM/loras $CM/text_encoders $CM/vae /workspace/hf/diffusion_models
get comfyicu/LTX-2.5/resolve/main/diffusion_models/ltx-2.5-22b-dev-transformer-comfy-int8-convrot.safetensors /workspace/hf/diffusion_models
ln -sf /workspace/hf/diffusion_models/ltx-2.5-22b-dev-transformer-comfy-int8-convrot.safetensors $CM/diffusion_models/
get Comfy-Org/Qwen-Image/resolve/main/split_files/diffusion_models/qwen_image_fp8_e4m3fn.safetensors $CM/diffusion_models
get Comfy-Org/Qwen-Image-Edit/resolve/main/split_files/diffusion_models/qwen_image_edit_2509_fp8_e4m3fn.safetensors $CM/diffusion_models
get Comfy-Org/Qwen-Image/resolve/main/split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors $CM/text_encoders
get Comfy-Org/Qwen-Image/resolve/main/split_files/vae/qwen_image_vae.safetensors $CM/vae
get lightx2v/Qwen-Image-Lightning/resolve/main/Qwen-Image-Lightning-8steps-V1.0.safetensors $CM/loras
get lightx2v/Qwen-Image-Lightning/resolve/main/Qwen-Image-Edit-2509/Qwen-Image-Edit-2509-Lightning-8steps-V1.0-bf16.safetensors $CM/loras
pgrep -f "main.py --listen" >/dev/null || (cd /workspace/ComfyUI && nohup python3 main.py --listen 127.0.0.1 --port 8188 > /workspace/comfy.log 2>&1 &)
for i in $(seq 1 120); do curl -sf -m 5 http://127.0.0.1:8188/system_stats >/dev/null && break; sleep 5; done
L SETUP_DONE
# 2. keyframes for every film first (review the sheet before rendering is cheaper than rendering bad starts)
for f in "$@"; do mkdir -p $S/kf/$f $S/refs/$f
  python3 $S/kf_showcase.py $S/films/$f $S/kf/$f $S/refs/$f >> /workspace/showcase_kf.log 2>&1 || L KF_FAIL $f
  touch $S/kf/$f/KF_DONE; L KF_DONE $f $(ls $S/kf/$f/*.png 2>/dev/null | wc -l)
done
python3 -c "import cv2" 2>/dev/null || pip install -q opencv-python-headless   # /venv/main has no cv2 (1 Dec)
python3 $S/kf_sheet.py $S/kf "$@" >> /workspace/showcase_kf.log 2>&1; L KF_SHEET
[ -f $S/HOLD ] && { L HOLD_FOR_REVIEW; while [ -f $S/HOLD ]; do sleep 30; done; }      # touch HOLD before starting to review keyframes first
# 3. renders: distilled jobs first, then dev (one model switch per film)
for f in "$@"; do mkdir -p $S/out/$f
  python3 $S/ltx_showcase.py $S/films/$f $S/kf/$f $S/out/$f >> /workspace/showcase_render.log 2>&1
  L RENDER_DONE $f $(ls $S/out/$f/*.mp4 2>/dev/null | wc -l)/$(python3 -c "import json;print(len(json.load(open('$S/films/$f/jobs.json'))['jobs']))")
done
# 4. pack everything for the relay pull
cd $S && tar czf /workspace/showcase_assets.tmp.tgz kf out 2>/dev/null && mv /workspace/showcase_assets.tmp.tgz /workspace/showcase_assets.tgz; L ASSETS_PACKED
