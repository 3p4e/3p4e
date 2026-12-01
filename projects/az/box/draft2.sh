#!/bin/bash
# AZ energy staff draft 2 on one box (owner 1 Dec): v6 LoRA, blade-free guides, subject-following crops, positive prompts,
# blades from the reference, reference-timed edit. Stage marks go to /workspace/d2.log; the relay pulls assets as they appear.
export PATH=/root/.local/bin:/usr/local/nvidia/bin:/usr/local/cuda/bin:/opt/conda/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
L(){ echo "$(date +%T) $*" >> /workspace/d2.log; }
for f in DL_DONE ENV_DONE COMFY_DONE; do while [ ! -f /workspace/$f ]; do sleep 15; done; done; L SETUP_DONE
cd /workspace/LTX-2/packages/ltx-trainer
uv run python scripts/preprocess.py /workspace/ds6/az_lora_v6.yaml > /workspace/pre6.log 2>&1 || { L PRE6_FAIL; exit 1; }
uv run python scripts/train.py /workspace/ds6/az_lora_v6.yaml > /workspace/train6.log 2>&1 || { L TRAIN6_FAIL; exit 1; }
mkdir -p /workspace/azlora
for s in 02000 02500 03000; do cp /workspace/out_az6/checkpoints/step_$s/weights.safetensors /workspace/azlora/az_lora_v6_step$s.safetensors; done
L TRAIN6_DONE
cd /workspace/clay; mkdir -p out2 kf_in
for f in ref/r*.mp4; do i=$(basename $f .mp4); i=${i#r}
  [ -f out2/c${i}_h.mp4 ] || /workspace/LTX-2/.venv/bin/python make_clay2.py $f out2/c${i}_v.mp4 out2/c${i}_h.mp4 >> /workspace/clay2.log 2>&1
done; L CLAY_DONE
LV=/workspace/azlora/az_lora_v6_step03000.safetensors
AZ_LORA_WIDE=$LV AZ_LORA_CLOSE=$LV AZ_STR=1.3 EXPR="a gentle warm smile" MT_OUT=/workspace/mt2 KF_ST=0.5 python3 run_mt2.py > /workspace/mt2run.log 2>&1
grep -q MT_DONE /workspace/mt2run.log || { L MT_FAIL; exit 1; }; L RENDER_DONE
cd /workspace/mt2 && mkdir -p lit dbg edit
for f in final/*.mp4; do n=$(basename $f .mp4); i=${n%_*}; a=${n##*_}
  /workspace/LTX-2/.venv/bin/python /workspace/light_pass.py /workspace/clay/ref/r$i.mp4 $f lit/$n.mp4 --map /workspace/clay/out2/c${i}_map.json --aspect $a --debug dbg/$n.jpg >> /workspace/lit.log 2>&1
done; L LIT_DONE
/workspace/LTX-2/.venv/bin/python /workspace/edit_mt.py /workspace/clay/shots.json /workspace/mt2/lit /workspace/p1.m4a /workspace/p2.m4a /workspace/mt2/edit >> /workspace/edit.log 2>&1 && L D2_DONE || L EDIT_FAIL
