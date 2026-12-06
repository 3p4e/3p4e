#!/bin/bash
# Full O1 car-maker keyframe run (owner 6 Dec: "regenerate the car manufacturers keyframes with O1", keyframes first, owner decides on
# video). Dongfeng single-photo shots use REFMODE=dup (subject personalization, chosen from the 06:31 A/B test); Foton has two photos.
# Started by carkf_launch.sh, which also swaps in the extended watchdog. Resume-safe (kf_o1ref.py skips finished keyframes).
L(){ echo "$(date +%T) $*" >> /workspace/showcase.log; }
cd /workspace/carkf; L CARKF_RUN_START
REFMODE=dup /venv/main/bin/python kf_o1ref.py spec_dongfeng.json /workspace/carkf/kf >> /workspace/carkf.log 2>&1; L CARKF_DONGFENG_DONE
/venv/main/bin/python kf_o1ref.py spec_foton.json /workspace/carkf/kf >> /workspace/carkf.log 2>&1
L CARKF_ALL_DONE $(ls /workspace/carkf/kf/*/*.png | wc -l)
