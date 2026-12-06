#!/bin/bash
# Trimmed proof-box setup: LTX-2.5 dev bf16 + HiDream-O1 + Ming-Image only (no Qwen/Flux/Kand/SeedVR2)
export PATH=/venv/main/bin:$PATH DEBIAN_FRONTEND=noninteractive HF_HUB_ENABLE_HF_TRANSFER=1
cd /workspace; mkdir -p hf logs bake v3bundle/kf
L(){ echo "$(date +%T) $*" >> /workspace/logs/setup.log; }
command -v git >/dev/null || (apt-get update -qq && apt-get install -y -qq git)
pip install -q -U "huggingface_hub[hf_transfer]" >> logs/pip.log 2>&1
dl(){ for t in 1 2 3 4 5 6; do [ -f "$3/$(basename $2)" ] && [ ! -f "$3/$(basename $2).aria2" ] && break; aria2c -q -x 16 -s 16 -k 20M --file-allocation=none -c -d "$3" -o "$(basename $2)" "https://huggingface.co/$1/resolve/main/$2"; sleep 2; done; [ -f "$3/$(basename $2)" ] && L "GOT $1/$2" || L "GET_FAIL $1/$2"; }
D=/workspace/hf
( dl comfyicu/LTX-2.5 diffusion_models/ltx-2.5-22b-dev-transformer-bf16.safetensors $D/diffusion_models
  dl comfyicu/LTX-2.5 text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors $D/text_encoders
  dl comfyicu/LTX-2.5 vae/ltx-2.5-video-vae-bf16.safetensors $D/vae
  dl comfyicu/LTX-2.5 vae/ltx-2.5-audio-vae-bf16.safetensors $D/vae; L LTX_DONE ) &
( hf download HiDream-ai/HiDream-O1-Image --local-dir $D/hidream >> logs/hf_hidream.log 2>&1 && L HIDREAM_DONE || L HIDREAM_FAIL ) &
( hf download inclusionAI/Ming-Image-0.2-Design --local-dir $D/ming --exclude "assets/*" >> logs/hf_ming.log 2>&1 && L MING_DONE || L MING_FAIL ) &
pip freeze | grep -iE '^(torch|torchvision|torchaudio)==' > /workspace/torch_pin.txt
[ -d ComfyUI ] || git clone -q --depth 1 https://github.com/comfyanonymous/ComfyUI
cd ComfyUI
[ -d custom_nodes/ComfyUI-LTXVideo ] || git clone -q --depth 1 https://github.com/Lightricks/ComfyUI-LTXVideo custom_nodes/ComfyUI-LTXVideo
pip install -q -c /workspace/torch_pin.txt -r requirements.txt >> /workspace/logs/pip.log 2>&1
pip install -q -c /workspace/torch_pin.txt -r custom_nodes/ComfyUI-LTXVideo/requirements.txt >> /workspace/logs/pip.log 2>&1
ln -sf /workspace/hf/diffusion_models /workspace/ComfyUI/models/diffusion_models 2>/dev/null || true
ln -sf /workspace/hf/text_encoders /workspace/ComfyUI/models/text_encoders 2>/dev/null || true
ln -sf /workspace/hf/vae /workspace/ComfyUI/models/vae 2>/dev/null || true
L COMFY_INSTALLED
cd /workspace
( [ -d HiDream-O1-Image ] || git clone -q --depth 1 https://github.com/HiDream-ai/HiDream-O1-Image
  [ -d Ming-Image ] || git clone -q --depth 1 https://github.com/inclusionAI/Ming-Image
  python3 -m venv --system-site-packages /workspace/venv_img
  /workspace/venv_img/bin/pip install -q -c torch_pin.txt "transformers==4.57.1" "diffusers==0.36.0" accelerate einops peft scipy tokenizers safetensors sentencepiece >> logs/pip_img.log 2>&1
  L "VENV_IMG $?" ) &
wait
L ALL_DONE
