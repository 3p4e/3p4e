#!/bin/bash
# GPU-box driver for the hero title clips (5 Dec 2026). Idempotent: restart with  setsid nohup bash /workspace/title_box.sh < /dev/null &
# 1 LTX-2.5 setup (setup_full.sh) + Qwen-Image-Edit-2509 fp8 + Lightning LoRA   2 styled mid keyframes (title_edit.py)   3 LTX clips (title_ltx.py)
# Bundle in /workspace/tb (kf/, edits.json, jobs.json). Log /workspace/title.log; clips /workspace/out/<lang>_<style>.mp4; marker /workspace/TITLE_DONE
exec >> /workspace/title.log 2>&1
cd /workspace
bash /workspace/setup_full.sh > /workspace/setup.log 2>&1
R=https://huggingface.co
cd /workspace/ComfyUI
get() { mkdir -p models/$2; for t in 1 2 3 4 5; do [ -f models/$2/$(basename $1) ] && [ ! -f models/$2/$(basename $1).aria2 ] && break; aria2c -q -x 16 -s 16 -k 20M --file-allocation=none -c -d models/$2 -o $(basename $1) "$R/$1"; done; echo "GOT $1"; }
get Comfy-Org/Qwen-Image-Edit/resolve/main/split_files/diffusion_models/qwen_image_edit_2509_fp8_e4m3fn.safetensors diffusion_models
get Comfy-Org/Qwen-Image/resolve/main/split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors text_encoders
get Comfy-Org/Qwen-Image/resolve/main/split_files/vae/qwen_image_vae.safetensors vae
get lightx2v/Qwen-Image-Lightning/resolve/main/Qwen-Image-Edit-2509/Qwen-Image-Edit-2509-Lightning-8steps-V1.0-bf16.safetensors loras
pkill -f "main.py --listen"; sleep 3
nohup python3 main.py --listen 127.0.0.1 --port 8188 > /workspace/comfy.log 2>&1 &
for i in $(seq 1 90); do curl -sf http://127.0.0.1:8188/system_stats >/dev/null && break; sleep 5; done
echo "$(date +%T) SETUP_OK"
python3 /workspace/title_edit.py /workspace/tb/edits.json /workspace/tb/kf
echo "$(date +%T) EDITS_DONE"; touch /workspace/EDITS_DONE
# keep the edit model out of VRAM before LTX
curl -s -X POST http://127.0.0.1:8188/free -H 'Content-Type: application/json' -d '{"unload_models":true,"free_memory":true}' >/dev/null
python3 /workspace/title_ltx.py /workspace/tb /workspace/tb/kf /workspace/out
echo "$(date +%T) LTX_DONE"; touch /workspace/TITLE_DONE
