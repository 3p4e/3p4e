#!/bin/bash
# Hero title clips (owner 6 Dec): every clean title keyframe (the 45 with spelling defects are left out) -> LTX clip.
# Runs right after the logo morph keyframes so both use the loaded LTX model; the BD-background queue (runza) is paused meanwhile.
T=/workspace/tb2; mkdir -p $T/out; cp /workspace/tjobs.json $T/jobs.json
while [ ! -f /workspace/logo/DONE ]; do sleep 20; done
true
python3 /workspace/title_ltx.py $T $T/kf $T/out > $T/ltx.log 2>&1; touch $T/DONE
true
