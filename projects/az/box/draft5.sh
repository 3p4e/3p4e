#!/bin/bash
# AZ energy staff draft 5 (owner 1 Dec): v5 guides (blade erased with a smooth depth fill over its whole bloom; flat background
# behind the performer) + draft 4's face-fixed first frames (head crop with the Soul refs) + LoRA v8. Draft 4 is stopped after its
# face sheet (its finals would use the old, twig-producing guides).
export PATH=/root/.local/bin:/usr/local/nvidia/bin:/usr/local/cuda/bin:/opt/conda/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
L(){ echo "$(date +%T) $*" >> /workspace/d5.log; }
V=/workspace/LTX-2/.venv/bin/python
until grep -q -E "SHEET4_DONE|PREP_FAIL|PASTE_FAIL" /workspace/d4.log 2>/dev/null; do sleep 15; done
P4=$(ps -eo pid,args | awk '$2=="/bin/bash" && $3=="/workspace/draft4.sh"{print $1}'); for p in $P4; do kill -TERM -- -$p 2>/dev/null || kill $p; done
sleep 5
for p in $(ps -eo pid,args | awk '/run_mt2.py/ && !/awk/{print $1}'); do tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q '^MT_OUT=/workspace/mt4$' && kill $p; done
ps -eo pid,args | awk '/\/workspace\/mt4\// && !/awk/{print $1}' | xargs -r kill
sleep 3; ps -eo pid,args | awk '/main.py --listen/ && !/awk/{print $1}' | xargs -r kill; sleep 3; L START stopped_d4=$P4
cd /workspace/clay; mkdir -p out5
for f in ref/r*.mp4; do i=$(basename $f .mp4); i=${i#r}
  [ -f out5/c${i}_h.mp4 ] || CLAY_V5=1 $V make_clay2.py $f out5/c${i}_v.mp4 out5/c${i}_h.mp4 >> /workspace/clay5.log 2>&1
done; L CLAY_DONE $(ls out5/*_h.mp4 | wc -l)
mkdir -p /workspace/mt5/grey /workspace/mt5/kf_in /workspace/mt5/kf
cp /workspace/mt3/grey/* /workspace/mt5/grey/; cp /workspace/mt3/kf_in/* /workspace/mt5/kf_in/; cp /workspace/mt4/kf/* /workspace/mt5/kf/
LV=/workspace/azlora/az_lora_v8_step03000.safetensors
AZ_LORA_WIDE=$LV AZ_LORA_CLOSE=$LV AZ_STR=1.0 EXPR="a gentle warm smile" MT_OUT=/workspace/mt5 CO_DIR=/workspace/clay/out5 KF_ST=0.8 python3 run_mt2.py > /workspace/mt5run.log 2>&1
grep -q MT_DONE /workspace/mt5run.log || { L MT_FAIL; exit 1; }; L RENDER_DONE
cd /workspace/mt5 && mkdir -p lit dbg edit
for f in final/*.mp4; do n=$(basename $f .mp4); i=${n%_*}; a=${n##*_}
  $V /workspace/light_pass.py /workspace/clay/ref/r$i.mp4 $f lit/$n.mp4 --map /workspace/clay/out5/c${i}_map.json --aspect $a --anchor --debug dbg/$n.jpg >> /workspace/lit5.log 2>&1
done; L LIT_DONE $(ls lit/*.mp4 | wc -l)
$V /workspace/edit_mt.py /workspace/clay/shots.json /workspace/mt5/lit /workspace/p1.m4a /workspace/p2.m4a /workspace/mt5/edit >> /workspace/edit5.log 2>&1 && L D5_DONE || L EDIT_FAIL
cd /workspace && tar czf mt5_assets.tmp.tgz --ignore-failed-read mt5/final mt5/lit mt5/edit mt5/kf clay/out5 2>/dev/null; mv mt5_assets.tmp.tgz mt5_assets.tgz; L ASSETS_PACKED
