#!/bin/bash
# AZ energy staff draft 4 (owner 1 Dec, credit topped up): draft-3 guides and grey passes reused; AZ's face put into every first
# frame by the crop method (head crop -> 1024 px -> Qwen edit with the Soul close-ups -> soft oval paste); finals with LoRA v8.
export PATH=/root/.local/bin:/usr/local/nvidia/bin:/usr/local/cuda/bin:/opt/conda/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
L(){ echo "$(date +%T) $*" >> /workspace/d4.log; }
V=/workspace/LTX-2/.venv/bin/python
until grep -q -E "ASSETS_PACKED|MT_FAIL|EDIT_FAIL" /workspace/d3.log 2>/dev/null; do sleep 30; done; L START
mkdir -p /workspace/mt4/grey /workspace/mt4/kf_in /workspace/mt4/kf && cp /workspace/mt3/grey/* /workspace/mt4/grey/ && cp /workspace/mt3/kf_in/* /workspace/mt4/kf_in/
cd /workspace/ComfyUI && (python3 main.py --listen 127.0.0.1 --port 8188 > /workspace/comfy4.log 2>&1 &)
for i in $(seq 1 120); do curl -s -m 5 http://127.0.0.1:8188/system_stats >/dev/null && break; sleep 5; done
cd /workspace/clay
$V kf_facecrop.py prep /workspace/mt3/kf_orig /workspace/fc4 >> /workspace/fc4.log 2>&1 || { L PREP_FAIL; exit 1; }
REFS=/workspace/soul/front.png,/workspace/soul/three_q.png python3 kf_face.py /workspace/fc4/jobs.json >> /workspace/fc4.log 2>&1
$V kf_facecrop.py paste /workspace/mt3/kf_orig /workspace/fc4 /workspace/mt4/kf >> /workspace/fc4.log 2>&1 || { L PASTE_FAIL; exit 1; }
L KF4_DONE $(grep -h PASTE /workspace/fc4.log | tail -1)
$V /workspace/facesheet4.py >> /workspace/fc4.log 2>&1; L SHEET4_DONE
LV=/workspace/azlora/az_lora_v8_step03000.safetensors
AZ_LORA_WIDE=$LV AZ_LORA_CLOSE=$LV AZ_STR=1.0 EXPR="a gentle warm smile" MT_OUT=/workspace/mt4 CO_DIR=/workspace/clay/out3 KF_ST=0.8 python3 run_mt2.py > /workspace/mt4run.log 2>&1
grep -q MT_DONE /workspace/mt4run.log || { L MT_FAIL; exit 1; }; L RENDER_DONE
cd /workspace/mt4 && mkdir -p lit dbg edit
for f in final/*.mp4; do n=$(basename $f .mp4); i=${n%_*}; a=${n##*_}
  $V /workspace/light_pass.py /workspace/clay/ref/r$i.mp4 $f lit/$n.mp4 --map /workspace/clay/out3/c${i}_map.json --aspect $a --anchor --debug dbg/$n.jpg >> /workspace/lit4.log 2>&1
done; L LIT_DONE $(ls lit/*.mp4 | wc -l)
$V /workspace/edit_mt.py /workspace/clay/shots.json /workspace/mt4/lit /workspace/p1.m4a /workspace/p2.m4a /workspace/mt4/edit >> /workspace/edit4.log 2>&1 && L D4_DONE || L EDIT_FAIL
cd /workspace && tar czf mt4_assets.tmp.tgz --ignore-failed-read mt4/final mt4/lit mt4/edit mt4/kf fc4 facesheet4.jpg 2>/dev/null; mv mt4_assets.tmp.tgz mt4_assets.tgz; L ASSETS_PACKED
