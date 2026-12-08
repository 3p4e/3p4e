#!/bin/bash
# Launch ComfyUI with the LTX-2.5 video graph on the rented box.
# Called remotely: setsid nohup bash launch_comfy_ltx25.sh </dev/null >/dev/null 2>&1 &
cd /workspace/ComfyUI || exit 1
exec python3 main.py --listen 127.0.0.1 --port 8188
