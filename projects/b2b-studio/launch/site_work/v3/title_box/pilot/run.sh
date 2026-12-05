#!/bin/bash
# cinematic pilot: LTX-2.5 dev (full), 30 steps, cfg 3, 8 s, choreographed 3-beat prompts. Log /workspace/pilot.log
exec >> /workspace/pilot.log 2>&1
F=diffusion_models/ltx-2.5-22b-dev-transformer-comfy-int8-convrot.safetensors
for t in 1 2 3 4 5 6; do [ -f /workspace/hf/$F ] && [ ! -f /workspace/hf/$F.aria2 ] && break; aria2c -q -x 16 -s 16 -k 20M --file-allocation=none -c -d /workspace/hf/diffusion_models -o $(basename $F) "https://huggingface.co/comfyicu/LTX-2.5/resolve/main/$F"; done
ln -sf /workspace/hf/$F /workspace/ComfyUI/models/diffusion_models/
echo "$(date +%T) DEV_OK $(stat -c %s /workspace/hf/$F)"
while pgrep -f title_edit.py >/dev/null; do sleep 20; done
curl -s -X POST http://127.0.0.1:8188/free -H 'Content-Type: application/json' -d '{"unload_models":true,"free_memory":true}' >/dev/null
mkdir -p /workspace/pilot_out
python3 /workspace/title_ltx.py /workspace/tb/pilot /workspace/tb/kf /workspace/pilot_out
echo "$(date +%T) PILOT_DONE"; touch /workspace/PILOT_DONE
