#!/bin/bash
# Car clips (Dongfeng 110 + Foton 79) on LTX-2.5 dev bf16, lean settings: 8 steps, CFG 1.0, 1280x704, 121 frames (same as the v11 sector run).
export PATH=/venv/main/bin:/root/.local/bin:/usr/local/nvidia/bin:/usr/local/cuda/bin:/opt/conda/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
L(){ echo "$(date +%T) $*" >> /workspace/showcase.log; }
cd /workspace; L CAR_START
until [ -f /workspace/TOOLS_OK ]; do sleep 5; done
export DEBIAN_FRONTEND=noninteractive
[ -d ComfyUI ] || git clone -q --depth 1 https://github.com/comfyanonymous/ComfyUI
[ -d ComfyUI/custom_nodes/ComfyUI-LTXVideo ] || git clone -q --depth 1 https://github.com/Lightricks/ComfyUI-LTXVideo ComfyUI/custom_nodes/ComfyUI-LTXVideo
python3 -c 'import torch; assert torch.cuda.is_available()' || { L TORCH_FAIL; exit 1; }
pip freeze | grep -iE '^(torch|torchvision|torchaudio)==' > /workspace/torch_pin.txt
cd ComfyUI; pip install -q -c /workspace/torch_pin.txt -r requirements.txt -r custom_nodes/ComfyUI-LTXVideo/requirements.txt >> /workspace/setup.log 2>&1
CM=/workspace/ComfyUI/models; mkdir -p $CM/diffusion_models $CM/text_encoders $CM/vae
R=https://huggingface.co/comfyicu/LTX-2.5/resolve/main
get(){ for t in 1 2 3 4 5 6; do [ -f "$2/$(basename $1)" ] && [ ! -f "$2/$(basename $1).aria2" ] && break
        aria2c -q -x 16 -s 16 -k 20M --file-allocation=none -c -d "$2" -o "$(basename $1)" "$R/$1"; sleep 3; done
       [ -f "$2/$(basename $1)" ] && L GOT "$(basename $1)" || L GET_FAIL "$1"; }
get diffusion_models/ltx-2.5-22b-dev-transformer-bf16.safetensors $CM/diffusion_models
get text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors $CM/text_encoders
get vae/ltx-2.5-video-vae-bf16.safetensors $CM/vae
cd /workspace/ComfyUI; nohup python3 main.py --listen 127.0.0.1 --port 8188 > /workspace/comfy.log 2>&1 &
for i in $(seq 1 120); do curl -sf -m 5 http://127.0.0.1:8188/system_stats >/dev/null && break; sleep 5; done
L SETUP_DONE
mkdir -p /workspace/car/out
python3 /workspace/car/ltx_showcase.py /workspace/car /workspace/car/kf /workspace/car/out >> /workspace/car/render.log 2>&1
L RENDER_DONE $(ls /workspace/car/out/*.mp4 2>/dev/null | wc -l)/189
touch /workspace/car/RENDER_DONE
