#!/bin/bash
# cinematic keyframes on the box: Qwen-Image-Edit-2511 bf16 (open source, Apache-2.0), full sampling. Output /workspace/tb/kfc. Log /workspace/cine.log
exec >> /workspace/cine.log 2>&1
cd /workspace/ComfyUI
F=Comfy-Org/Qwen-Image-Edit_ComfyUI/resolve/main/split_files/diffusion_models/qwen_image_edit_2511_bf16.safetensors
for t in 1 2 3 4 5; do [ -f models/diffusion_models/$(basename $F) ] && [ ! -f models/diffusion_models/$(basename $F).aria2 ] && break; aria2c -q -x 16 -s 16 -k 20M --file-allocation=none -c -d models/diffusion_models -o $(basename $F) "https://huggingface.co/$F"; done
echo "$(date +%T) GOT2511 $(stat -c %s models/diffusion_models/$(basename $F))"
mkdir -p /workspace/tb/kfc && cp /workspace/tb/kf/*_title.png /workspace/tb/kfc/
while [ ! -f /workspace/PILOT_DONE ]; do sleep 20; done
curl -s -X POST http://127.0.0.1:8188/free -H 'Content-Type: application/json' -d '{"unload_models":true,"free_memory":true}' >/dev/null
python3 /workspace/tb/title_edit_cine.py /workspace/tb/edits_cine.json /workspace/tb/kfc
echo "$(date +%T) CINE_KF_DONE"; touch /workspace/CINE_KF_DONE
