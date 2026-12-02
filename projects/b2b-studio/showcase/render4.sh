#!/bin/bash
# flexible-LED films 4 and 5 (owner 2 Dec): keyframes now (ComfyUI queues them between the running renders), renders after the
# three-films batch and the keyframe review (HOLD4).
export PATH=/venv/main/bin:$PATH; S=/workspace/showcase; cd $S; L(){ echo "$(date +%T) $*" >> /workspace/showcase.log; }
for f in flexled_d flexled_e; do mkdir -p kf/$f refs/$f; python3 kf_showcase.py films/$f kf/$f refs/$f >> /workspace/showcase_kf4.log 2>&1; L KF4_DONE $f $(ls kf/$f/*.png | wc -l); done
python3 kf_sheet.py $S/kf flexled_d flexled_e >> /workspace/showcase_kf4.log 2>&1; L KF4_SHEET
until grep -q RENDER3_ALL_DONE /workspace/showcase.log; do sleep 30; done
while [ -f $S/HOLD4 ]; do sleep 30; done
for f in flexled_d flexled_e; do mkdir -p out/$f; python3 ltx_showcase.py films/$f kf/$f out/$f >> /workspace/showcase_render.log 2>&1; L RENDER4_DONE $f $(ls out/$f/*.mp4 | wc -l); done
L RENDER4_ALL_DONE
