#!/bin/bash
# setup.sh kf|ltx   installs one generator on the box (upload it, then: setsid nohup bash setup.sh kf > setup.log 2>&1 < /dev/null &)
# kf   image generator: Qwen-Image-Edit-2511 (repaints our low-poly frames, and paints portraits from text alone)
# ltx  video generator: LTX-2.5 + the open Union Control adapter (follows our low-poly depth films); on a kf box it first deletes the image models
# ltxget  only downloads the video models, slowly, while the image generator still works; run ltx afterwards
# No download needs a token. READY appears in /workspace when everything is in place.
export PATH=/venv/main/bin:$PATH   # torch lives there in the vastai/pytorch image
ROLE=$1; R=https://huggingface.co; ok=1; M=""
for p in aria2c:aria2 ffmpeg:ffmpeg git:git curl:curl; do command -v ${p%%:*} >/dev/null || M="$M ${p##*:}"; done
[ -n "$M" ] && { apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq $M >/dev/null; }
get() { mkdir -p "$2"; for t in 1 2 3 4 5; do aria2c -q -x 16 -s 16 -k 20M --file-allocation=none -c -d "$2" -o "$(basename "$1")" ${3:+--header="$3"} "$R/$1" && { echo "$(date +%T) GOT $(basename "$1")"; return 0; }; sleep 5; done; echo "$(date +%T) DOWNLOAD_FAILED $1"; return 1; }
[ "$ROLE" = ltxget ] || rm -f /workspace/READY; cd /workspace; [ -d ComfyUI ] || git clone -q --depth 1 https://github.com/comfyanonymous/ComfyUI; cd ComfyUI; M=models
python3 -c 'import torch; print("torch==" + torch.__version__)' > /workspace/constraints.txt
command -v uv >/dev/null || python3 -m pip install -q uv
pyget() { uv pip install --python "$(command -v python3)" -c /workspace/constraints.txt "$@"; }
[ -f /workspace/.base ] || { pyget -r requirements.txt pillow && touch /workspace/.base; } || ok=0   # before the models: their download fills the line and starves the package server
Q=Comfy-Org/Qwen-Image_ComfyUI/resolve/main/split_files; X=lightx2v; L=comfyicu/LTX-2.5/resolve/main
ltx_models() {
  get $L/vae/ltx-2.5-video-vae-bf16.safetensors $M/vae || ok=0
  get $L/vae/ltx-2.5-audio-vae-bf16.safetensors $M/vae || ok=0
  get $L/latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors $M/latent_upscale_models || ok=0
  get Lightricks/LTX-2.3-22b-IC-LoRA-Union-Control/resolve/main/ltx-2.3-22b-ic-lora-union-control-ref0.5.safetensors $M/loras || ok=0
  get $L/text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors $M/text_encoders || ok=0
  get Comfy-Org/ace_step_1.5_ComfyUI_files/resolve/main/checkpoints/ace_step_1.5_turbo_aio.safetensors $M/checkpoints || ok=0   # music bed, music.py
  get $L/diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors $M/diffusion_models || ok=0
}
if [ "$ROLE" = ltxget ]; then ltx_models; [ $ok = 1 ] && echo LTX_MODELS_HERE || echo LTXGET_FAILED; exit; fi
if [ "$ROLE" = kf ]; then
  get $Q/vae/qwen_image_vae.safetensors $M/vae || ok=0
  get Comfy-Org/HunyuanVideo_1.5_repackaged/resolve/main/split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors $M/text_encoders || ok=0
  get $X/Qwen-Image-Edit-2511-Lightning/resolve/main/Qwen-Image-Edit-2511-Lightning-8steps-V1.0-bf16.safetensors $M/loras || ok=0
  get Comfy-Org/Qwen-Image-Edit_ComfyUI/resolve/main/split_files/diffusion_models/qwen_image_edit_2511_fp8mixed.safetensors $M/diffusion_models || ok=0
else
  # the image generator goes first: stop ComfyUI (by its saved process id), delete the Qwen models
  [ -s /workspace/comfy.pid ] && kill "$(cat /workspace/comfy.pid)" 2>/dev/null; rm -f /workspace/comfy.pid
  find $M -name '*[Qq]wen*.safetensors' -delete
  [ -d custom_nodes/ComfyUI-LTXVideo ] || git clone -q --depth 1 https://github.com/Lightricks/ComfyUI-LTXVideo custom_nodes/ComfyUI-LTXVideo
  pyget -r custom_nodes/ComfyUI-LTXVideo/requirements.txt || ok=0
  ltx_models
fi
python3 -c 'import torch, PIL; assert torch.cuda.is_available(); print(torch.__version__, torch.cuda.get_device_name(0))' || ok=0
[ $ok = 1 ] && touch /workspace/READY && echo READY || echo SETUP_FAILED
