#!/bin/bash
# Third keyframe fix round (6 Dec 00:25): EV s1 (16:9 + 9:16) clean-up edit - the approved O1 keyframes are the references and
# Qwen-Image-Edit-2511 only makes the charging pillars plain white with a blank green screen (O1 kept drawing lettering on them).
export PATH=/venv/main/bin:/root/.local/bin:/usr/local/bin:/usr/bin:/bin
S=/workspace/showcase; L(){ echo "$(date +%T) $*" >> /workspace/showcase.log; }
mkdir -p $S/refs/sec_evcharge
for a in h v; do [ -f $S/refs/sec_evcharge/ev_s1_$a.png ] || cp $S/kf/sec_evcharge/sec_evcharge_s1_$a.png $S/refs/sec_evcharge/ev_s1_$a.png; rm -f $S/kf/sec_evcharge/sec_evcharge_s1_$a.png; done
L KF_REDO3_START 2
python3 $S/kf_showcase.py $S/films/sec_evcharge $S/kf/sec_evcharge $S/refs/sec_evcharge >> /workspace/showcase_kf.log 2>&1
L KF_REDO3_DONE $(ls $S/kf/sec_*/*.png | wc -l)
