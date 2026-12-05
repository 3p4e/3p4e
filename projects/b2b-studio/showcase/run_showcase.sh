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
if [ "$SHOWCASE_LEGACY" = "1" ]; then   # old setup (int8 LTX dev, fp8 Qwen + 8-step Lightning)
get comfyicu/LTX-2.5/resolve/main/diffusion_models/ltx-2.5-22b-dev-transformer-comfy-int8-convrot.safetensors /workspace/hf/diffusion_models
ln -sf /workspace/hf/diffusion_models/ltx-2.5-22b-dev-transformer-comfy-int8-convrot.safetensors $CM/diffusion_models/
get Comfy-Org/Qwen-Image/resolve/main/split_files/diffusion_models/qwen_image_fp8_e4m3fn.safetensors $CM/diffusion_models
get Comfy-Org/Qwen-Image-Edit/resolve/main/split_files/diffusion_models/qwen_image_edit_2509_fp8_e4m3fn.safetensors $CM/diffusion_models
get Comfy-Org/Qwen-Image/resolve/main/split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors $CM/text_encoders
get lightx2v/Qwen-Image-Lightning/resolve/main/Qwen-Image-Lightning-8steps-V1.0.safetensors $CM/loras
get lightx2v/Qwen-Image-Lightning/resolve/main/Qwen-Image-Edit-2509/Qwen-Image-Edit-2509-Lightning-8steps-V1.0-bf16.safetensors $CM/loras
else                                     # v2 (5 Dec bake-off): full-precision LTX dev + Gemma, Qwen edit 2511 / 2512 bf16, HiDream-O1, Ming 0.2
get comfyicu/LTX-2.5/resolve/main/diffusion_models/ltx-2.5-22b-dev-transformer-bf16.safetensors $CM/diffusion_models
get comfyicu/LTX-2.5/resolve/main/text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors $CM/text_encoders
get Comfy-Org/Qwen-Image-Edit/resolve/main/split_files/diffusion_models/qwen_image_edit_2511_bf16.safetensors $CM/diffusion_models
get Comfy-Org/Qwen-Image/resolve/main/split_files/diffusion_models/qwen_image_2512_bf16.safetensors $CM/diffusion_models
get Comfy-Org/Qwen-Image/resolve/main/split_files/text_encoders/qwen_2.5_vl_7b.safetensors $CM/text_encoders
( hf download HiDream-ai/HiDream-O1-Image --local-dir /workspace/hf/hidream > /workspace/hf_hidream.log 2>&1 && L GOT hidream || L GET_FAIL hidream ) &
( hf download inclusionAI/Ming-Image-0.2-Design --local-dir /workspace/hf/ming --exclude "assets/*" > /workspace/hf_ming.log 2>&1 && L GOT ming || L GET_FAIL ming ) &
cd /workspace; [ -d HiDream-O1-Image ] || git clone -q --depth 1 https://github.com/HiDream-ai/HiDream-O1-Image
[ -d Ming-Image ] || git clone -q --depth 1 https://github.com/inclusionAI/Ming-Image
[ -d venv_img ] || python3 -m venv --system-site-packages /workspace/venv_img
pip freeze | grep -iE '^(torch|torchvision|torchaudio)==' > /workspace/torch_pin.txt
/workspace/venv_img/bin/pip install -q -c /workspace/torch_pin.txt "transformers==4.57.1" "diffusers==0.36.0" accelerate einops peft scipy tokenizers safetensors sentencepiece > /workspace/pip_img.log 2>&1
/workspace/venv_img/bin/python $S/patch_hidream.py >> /workspace/setup.log 2>&1   # SDPA stand-in for flash_attn (the repo asserts on it)
wait; L IMG_MODELS_READY
fi
get Comfy-Org/Qwen-Image/resolve/main/split_files/vae/qwen_image_vae.safetensors $CM/vae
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
# 3. renders (v2: every shot on the full-precision dev model; legacy: distilled jobs first, then dev)
for f in "$@"; do mkdir -p $S/out/$f
  python3 $S/ltx_showcase.py $S/films/$f $S/kf/$f $S/out/$f >> /workspace/showcase_render.log 2>&1
  L RENDER_DONE $f $(ls $S/out/$f/*.mp4 2>/dev/null | wc -l)/$(python3 -c "import json;print(len(json.load(open('$S/films/$f/jobs.json'))['jobs']))")
done
# 4. pack everything for the relay pull
cd $S && tar czf /workspace/showcase_assets.tmp.tgz kf out 2>/dev/null && mv /workspace/showcase_assets.tmp.tgz /workspace/showcase_assets.tgz; L ASSETS_PACKED
