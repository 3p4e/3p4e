#!/bin/bash
# link bake models into ComfyUI, start it, then (after HiDream/Ming finish) run the Qwen-Image-2512 and FLUX 3 Klein keyframes
export PATH=/venv/main/bin:$PATH; C=/workspace/ComfyUI; H=/workspace/hf
mkdir -p $C/models/diffusion_models $C/models/text_encoders $C/models/vae $C/models/SEEDVR2
for f in $H/diffusion_models/*.safetensors; do ln -sf $f $C/models/diffusion_models/; done
for f in $H/text_encoders/*.safetensors; do ln -sf $f $C/models/text_encoders/; done
for f in $H/vae/*.safetensors; do ln -sf $f $C/models/vae/; done
for f in $H/seedvr2/*.safetensors; do ln -sf $f $C/models/SEEDVR2/; done
cd $C; pgrep -f "main.py --listen" >/dev/null || nohup python3 main.py --listen 127.0.0.1 --port 8188 > /workspace/logs/comfy.log 2>&1 &
for i in $(seq 1 120); do curl -sf http://127.0.0.1:8188/system_stats >/dev/null && break; sleep 5; done
echo "$(date +%T) COMFY_UP" >> /workspace/logs/kf.log
until grep -q "KF_END ming" /workspace/logs/kf.log; do sleep 10; done
cd /workspace/bake; python3 kf_comfy.py qwen >> /workspace/logs/kf.log 2>&1; python3 kf_comfy.py flux3 >> /workspace/logs/kf.log 2>&1
echo "$(date +%T) KF_ALL_DONE" >> /workspace/logs/kf.log
