#!/bin/bash
# GPU-box driver for the slop regeneration (owner 2026-11-29). Idempotent; restart after a box reboot with: nohup bash regen_box.sh &
# 1 LTX-2.5 setup (setup_full.sh) + Qwen-Image-Edit-2509 fp8 + Lightning LoRA downloads   2 keyframe edits (qwen_edit.py)
# 3 candidates A (original keyframe, new seed)   4 waits for /workspace/v3bundle/jobs_B.json (written after the edits are reviewed), renders B
# Progress: /workspace/regen.log ; clips: /workspace/out/<film>_s<k>_{A,B}.mp4 ; DONE marker /workspace/REGEN_DONE
exec >> /workspace/regen.log 2>&1
cd /workspace
bash /workspace/setup_full.sh > /workspace/setup.log 2>&1
R=https://huggingface.co
cd /workspace/ComfyUI
get() { mkdir -p models/$2; for t in 1 2 3 4 5; do [ -f models/$2/$(basename $1) ] && [ ! -f models/$2/$(basename $1).aria2 ] && break; aria2c -q -x 16 -s 16 -k 20M --file-allocation=none -c -d models/$2 -o $(basename $1) "$R/$1"; done; echo "GOT $1"; }
get Comfy-Org/Qwen-Image-Edit/resolve/main/split_files/diffusion_models/qwen_image_edit_2509_fp8_e4m3fn.safetensors diffusion_models
get Comfy-Org/Qwen-Image/resolve/main/split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors text_encoders
get Comfy-Org/Qwen-Image/resolve/main/split_files/vae/qwen_image_vae.safetensors vae
get lightx2v/Qwen-Image-Lightning/resolve/main/Qwen-Image-Edit-2509/Qwen-Image-Edit-2509-Lightning-8steps-V1.0-bf16.safetensors loras
curl -s -X POST http://127.0.0.1:8188/api/refresh >/dev/null 2>&1; pkill -f "main.py --listen"; sleep 3
nohup python3 main.py --listen 127.0.0.1 --port 8188 > /workspace/comfy.log 2>&1 &
for i in $(seq 1 90); do curl -sf http://127.0.0.1:8188/system_stats >/dev/null && break; sleep 5; done
echo "$(date +%T) SETUP_OK"
python3 /workspace/qwen_edit.py /workspace/v3bundle/edits.json /workspace/v3bundle/kf
echo "$(date +%T) EDITS_DONE"; touch /workspace/EDITS_DONE
python3 /workspace/ltx_batch.py
echo "$(date +%T) A_DONE"; touch /workspace/A_DONE
while [ ! -f /workspace/v3bundle/jobs_B.json ]; do sleep 30; done
cp /workspace/v3bundle/jobs.json /workspace/v3bundle/jobs_A.json; cp /workspace/v3bundle/jobs_B.json /workspace/v3bundle/jobs.json
python3 /workspace/ltx_batch.py
echo "$(date +%T) B_DONE"; touch /workspace/REGEN_DONE
