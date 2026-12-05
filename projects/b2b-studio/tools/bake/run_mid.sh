#!/bin/bash
# timing ladder for LTX-2.5 dev bf16 on the EV shot (new HiDream keyframe): 1280x704/30, 1536x864/30, 1920x1088/20, then SeedVR2 of the 1280 clip to 1080p
export PATH=/venv/main/bin:$PATH; cd /workspace/bake; L=/workspace/logs/vid.log
until grep -q VID_ALL_DONE $L; do sleep 15; done
python3 - <<'P'
import json; T = json.load(open("tests.json")); s = [x for x in T["shots"] if x["id"] == "sec_evcharge_s2_h"][0]
b = dict(prompt=s["video_prompt"], seed=s["seed"], frames=s["frames"], start="/workspace/bake/kf/hidream/sec_evcharge_s2_h_7.png", cfg=3.5)
J = [dict(b, id="mid_1280_30", w=1280, h=704, steps=30), dict(b, id="mid_1536_30", w=1536, h=864, steps=30), dict(b, id="mid_1920_20", w=1920, h=1088, steps=20)]
json.dump(J, open("jobs_mid.json", "w"), indent=1)
P
pgrep -f "main.py --listen" >/dev/null || (cd /workspace/ComfyUI && nohup python3 main.py --listen 127.0.0.1 --port 8188 > /workspace/logs/comfy2.log 2>&1 &)
for i in $(seq 1 60); do curl -sf http://127.0.0.1:8188/system_stats >/dev/null && break; sleep 5; done
python3 ltx_bake.py jobs_mid.json >> $L 2>&1
curl -s -X POST -H "Content-Type: application/json" -d '{"unload_models": true, "free_memory": true}' http://127.0.0.1:8188/free >/dev/null; sleep 5
cd /workspace/ComfyUI/custom_nodes/seedvr2_videoupscaler; t0=$(date +%s)
python3 inference_cli.py /workspace/bake/vid/mid_1280_30.mp4 --output /workspace/bake/vid/mid_1280_30_seedvr2_1080.mp4 --model_dir /workspace/hf/seedvr2 --dit_model seedvr2_ema_7b_fp16.safetensors \
  --resolution 1080 --batch_size 21 --temporal_overlap 3 --video_backend ffmpeg --vae_decode_tiled >> /workspace/logs/seedvr2.log 2>&1
echo "$(date +%T) SEEDVR2 mid_1280_30_to1080 $? $(( $(date +%s) - t0 ))s" >> $L; echo "$(date +%T) MID_DONE" >> $L
