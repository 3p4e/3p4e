#!/bin/bash
# Second keyframe fix round (6 Dec 00:15): perfume s5 as a Qwen-Image-Edit of the approved s1 keyframe (same bottle), EV s1_h new seed.
export PATH=/venv/main/bin:/root/.local/bin:/usr/local/bin:/usr/bin:/bin
S=/workspace/showcase; L(){ echo "$(date +%T) $*" >> /workspace/showcase.log; }
mkdir -p $S/refs/sec_perfume; cp $S/kf/sec_perfume/sec_perfume_s1_h.png $S/refs/sec_perfume/bottle_h.png; cp $S/kf/sec_perfume/sec_perfume_s1_v.png $S/refs/sec_perfume/bottle_v.png
rm -f $S/kf/sec_perfume/sec_perfume_s5_h.png $S/kf/sec_perfume/sec_perfume_s5_v.png $S/kf/sec_evcharge/sec_evcharge_s1_h.png; rm -rf /workspace/kf_tmp/sec_evcharge_s1_h /workspace/kf_tmp/sec_perfume_s5_h /workspace/kf_tmp/sec_perfume_s5_v
L KF_REDO2_START 3
for f in sec_perfume sec_evcharge; do python3 $S/kf_showcase.py $S/films/$f $S/kf/$f $S/refs/$f >> /workspace/showcase_kf.log 2>&1; done
python3 $S/refit_kf.py sec_evcharge >> /workspace/showcase_kf.log 2>&1
L KF_REDO2_DONE $(ls $S/kf/sec_*/*.png | wc -l)
