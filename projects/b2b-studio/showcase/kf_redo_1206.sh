#!/bin/bash
# Keyframe review of the O1 re-render (6 Dec): regenerate the flagged keyframes with the corrected prompts, then re-crop every
# keyframe to the 1536x864 / 864x1536 job size. Runs while the pipeline is held (HOLD); does not touch HOLD itself.
export PATH=/venv/main/bin:/root/.local/bin:/usr/local/bin:/usr/bin:/bin
S=/workspace/showcase; L(){ echo "$(date +%T) $*" >> /workspace/showcase.log; }
REDO="sec_whisky_s3_h sec_whisky_s3_v sec_evcharge_s1_h sec_evcharge_s1_v sec_evcharge_s2_v sec_hotel_s1_h sec_hotel_s4_h sec_hotel_s4_v sec_perfume_s5_h sec_perfume_s5_v sec_insurance_s2_h sec_insurance_s2_v sec_insurance_s5_h sec_insurance_s5_v "
for k in $REDO; do f=$(echo $k | cut -d_ -f1-2); rm -f $S/kf/$f/$k.png; rm -rf /workspace/kf_tmp/$k; done
L KF_REDO_START $(echo $REDO | wc -w)
for f in sec_whisky sec_evcharge sec_hotel sec_perfume sec_insurance; do python3 $S/kf_showcase.py $S/films/$f $S/kf/$f $S/refs/$f >> /workspace/showcase_kf.log 2>&1; done
python3 $S/refit_kf.py sec_yacht sec_whisky sec_evcharge sec_hotel sec_perfume sec_insurance >> /workspace/showcase_kf.log 2>&1
L KF_REDO_DONE $(ls $S/kf/sec_*/*.png | wc -l) $(python3 -c "import glob;from PIL import Image;print(sorted({Image.open(p).size for p in glob.glob('$S/kf/sec_*/*.png')}))" | tr -d ' ')
