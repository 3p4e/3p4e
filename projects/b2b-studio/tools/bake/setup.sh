#!/bin/bash
# Model bake-off box setup (5 Dec 2026). Downloads in parallel, ComfyUI + LTX nodes, separate venvs for HiDream / Ming / Kandinsky / SeedVR2.
export PATH=/venv/main/bin:$PATH DEBIAN_FRONTEND=noninteractive HF_HUB_ENABLE_HF_TRANSFER=1
cd /workspace; mkdir -p hf logs bake
L(){ echo "$(date +%T) $*" >> /workspace/logs/setup.log; }
command -v git >/dev/null || (apt-get update -qq && apt-get install -y -qq git)
pip install -q -U "huggingface_hub[hf_transfer]" uv >> logs/pip.log 2>&1
dl(){ # repo path dir
  for t in 1 2 3 4 5 6; do [ -f "$3/$(basename $2)" ] && [ ! -f "$3/$(basename $2).aria2" ] && break
    aria2c -q -x 16 -s 16 -k 20M --file-allocation=none -c -d "$3" -o "$(basename $2)" "https://huggingface.co/$1/resolve/main/$2"; sleep 2; done
  [ -f "$3/$(basename $2)" ] && L "GOT $1/$2" || L "GET_FAIL $1/$2"; }
D=/workspace/hf
# --- single files for ComfyUI (parallel groups)
( dl comfyicu/LTX-2.5 diffusion_models/ltx-2.5-22b-dev-transformer-bf16.safetensors $D/diffusion_models
  dl comfyicu/LTX-2.5 text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors $D/text_encoders
  dl comfyicu/LTX-2.5 vae/ltx-2.5-video-vae-bf16.safetensors $D/vae
  dl comfyicu/LTX-2.5 vae/ltx-2.5-audio-vae-bf16.safetensors $D/vae; L LTX_DONE ) &
( dl Comfy-Org/Qwen-Image split_files/diffusion_models/qwen_image_2512_bf16.safetensors $D/diffusion_models
  dl Comfy-Org/Qwen-Image split_files/text_encoders/qwen_2.5_vl_7b.safetensors $D/text_encoders
  dl Comfy-Org/Qwen-Image split_files/vae/qwen_image_vae.safetensors $D/vae; L QWEN_DONE ) &
( dl ml-resources/flux-3-image-klein-comfy diffusion_models/flux3-image-klein-bf16.safetensors $D/diffusion_models
  dl ml-resources/flux-3-image-klein-comfy text_encoders/qwen3vl_4b_bf16.safetensors $D/text_encoders
  dl ml-resources/flux-3-image-klein-comfy vae/flux2-vae.safetensors $D/vae; L FLUX3_DONE ) &
( dl numz/SeedVR2_comfyUI seedvr2_ema_7b_fp16.safetensors $D/seedvr2
  dl numz/SeedVR2_comfyUI seedvr2_ema_7b_sharp_fp16.safetensors $D/seedvr2
  dl numz/SeedVR2_comfyUI ema_vae_fp16.safetensors $D/seedvr2; L SEEDVR_DONE ) &
# --- full repos
( hf download HiDream-ai/HiDream-O1-Image --local-dir $D/hidream >> logs/hf_hidream.log 2>&1 && L HIDREAM_DONE || L HIDREAM_FAIL ) &
( hf download inclusionAI/Ming-Image-0.2-Design --local-dir $D/ming --exclude "assets/*" >> logs/hf_ming.log 2>&1 && L MING_DONE || L MING_FAIL ) &
( hf download kandinskylab/Kandinsky-6.0-Pro-distill-5s-Diffusers --local-dir $D/kand_pro --exclude "assets/promo.webp" >> logs/hf_kand.log 2>&1 && L KAND_DONE || L KAND_FAIL
  hf download kandinskylab/Kandinsky-6.0-VSR-5s-Diffusers --local-dir $D/kand_sr >> logs/hf_kand.log 2>&1 && L KANDSR_DONE || L KANDSR_FAIL ) &
# --- ComfyUI (latest) + LTX nodes + SeedVR2 nodes, in /venv/main
pip freeze | grep -iE '^(torch|torchvision|torchaudio)==' > /workspace/torch_pin.txt
[ -d ComfyUI ] || git clone -q --depth 1 https://github.com/comfyanonymous/ComfyUI
cd ComfyUI
[ -d custom_nodes/ComfyUI-LTXVideo ] || git clone -q --depth 1 https://github.com/Lightricks/ComfyUI-LTXVideo custom_nodes/ComfyUI-LTXVideo
[ -d custom_nodes/seedvr2_videoupscaler ] || git clone -q --depth 1 https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler custom_nodes/seedvr2_videoupscaler
pip install -q -c /workspace/torch_pin.txt -r requirements.txt >> /workspace/logs/pip.log 2>&1
pip install -q -c /workspace/torch_pin.txt -r custom_nodes/ComfyUI-LTXVideo/requirements.txt >> /workspace/logs/pip.log 2>&1
pip install -q -c /workspace/torch_pin.txt -r custom_nodes/seedvr2_videoupscaler/requirements.txt >> /workspace/logs/pip.log 2>&1
L COMFY_INSTALLED
# --- venvs that inherit the image's torch
cd /workspace
mk(){ python3 -m venv --system-site-packages /workspace/venv_$1; }
( [ -d HiDream-O1-Image ] || git clone -q https://github.com/HiDream-ai/HiDream-O1-Image; mk hidream
  /workspace/venv_hidream/bin/pip install -q -c torch_pin.txt -r HiDream-O1-Image/requirements.txt >> logs/pip_hidream.log 2>&1; L VENV_HIDREAM $? ) &
( [ -d Ming-Image ] || git clone -q https://github.com/inclusionAI/Ming-Image; mk ming
  /workspace/venv_ming/bin/pip install -q -c torch_pin.txt -r Ming-Image/requirements.txt >> logs/pip_ming.log 2>&1; L VENV_MING $? ) &
( mk kand; /workspace/venv_kand/bin/pip install -q -c torch_pin.txt "git+https://github.com/huggingface/diffusers" transformers accelerate sentencepiece imageio imageio-ffmpeg av >> logs/pip_kand.log 2>&1; L VENV_KAND $? ) &
wait
L ALL_DONE
