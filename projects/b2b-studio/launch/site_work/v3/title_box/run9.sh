#!/bin/bash
# Header logo morphs (owner 6 Dec): 10 style keyframes, then 90 first->last clips (every style to every other style).
while [ ! -f /workspace/fl/DONE ]; do sleep 30; done
L=/workspace/logo; mkdir -p $L/kf $L/out; cp /workspace/logo_src.png $L/kf/; cp /workspace/logo_jobs.json $L/jobs.json
python3 /workspace/title_edit_cine.py /workspace/logo_kf.json $L/kf >> $L/kf.log 2>&1
python3 /workspace/title_ltx.py $L $L/kf $L/out >> $L/ltx.log 2>&1
touch $L/DONE
