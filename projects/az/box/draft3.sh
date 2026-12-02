#!/bin/bash
# AZ energy staff draft 3 (owner 1 Dec): blades erased in the depth guide, cut freeze, sharper guide, AZ face put into every
# first frame from the approved Soul close-ups (first-frame strength 0.8), LoRA v8, blades anchored to the rendered hands.
export PATH=/root/.local/bin:/usr/local/nvidia/bin:/usr/local/cuda/bin:/opt/conda/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
L(){ echo "$(date +%T) $*" >> /workspace/d3.log; }
for f in DL_DONE ENV_DONE INPUTS_OK; do while [ ! -f /workspace/$f ]; do sleep 15; done; done; L SETUP_DONE
cd /workspace/clay; mkdir -p out3 kf_in
for f in ref/r*.mp4; do i=$(basename $f .mp4); i=${i#r}
  [ -f out3/c${i}_h.mp4 ] || /workspace/LTX-2/.venv/bin/python make_clay2.py $f out3/c${i}_v.mp4 out3/c${i}_h.mp4 >> /workspace/clay3.log 2>&1
done; L CLAY_DONE $(ls out3/*_h.mp4 | wc -l)
for f in COMFY_DONE LORA_OK; do while [ ! -f /workspace/$f ]; do sleep 15; done; done
LV=/workspace/azlora/az_lora_v8_step03000.safetensors
AZ_LORA_WIDE=$LV AZ_LORA_CLOSE=$LV AZ_STR=1.0 EXPR="a gentle warm smile" MT_OUT=/workspace/mt3 CO_DIR=/workspace/clay/out3 KF_ST=0.8 \
  FACE_REFS=/workspace/soul/front.png,/workspace/soul/three_q.png python3 run_mt2.py > /workspace/mt3run.log 2>&1
grep -q MT_DONE /workspace/mt3run.log || { L MT_FAIL; exit 1; }; L RENDER_DONE
cd /workspace/mt3 && mkdir -p lit dbg edit
for f in final/*.mp4; do n=$(basename $f .mp4); i=${n%_*}; a=${n##*_}
  /workspace/LTX-2/.venv/bin/python /workspace/light_pass.py /workspace/clay/ref/r$i.mp4 $f lit/$n.mp4 --map /workspace/clay/out3/c${i}_map.json --aspect $a --anchor --debug dbg/$n.jpg >> /workspace/lit3.log 2>&1
done; L LIT_DONE $(ls lit/*.mp4 | wc -l)
/workspace/LTX-2/.venv/bin/python /workspace/edit_mt.py /workspace/clay/shots.json /workspace/mt3/lit /workspace/p1.m4a /workspace/p2.m4a /workspace/mt3/edit >> /workspace/edit3.log 2>&1 && L D3_DONE || L EDIT_FAIL
cd /workspace && tar czf mt3_assets.tmp.tgz --ignore-failed-read mt3/final mt3/lit mt3/edit mt3/kf mt3/kf_orig mt3/kf_face mt3/dbg clay/out3 2>/dev/null; mv mt3_assets.tmp.tgz mt3_assets.tgz; L ASSETS_PACKED
