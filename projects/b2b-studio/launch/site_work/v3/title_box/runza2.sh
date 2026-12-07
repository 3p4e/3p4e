#!/bin/bash
# Logo morphs v2 (owner 6 Dec): bigger left triangles + hand-drawn strokes kept; then the rest of the queue.
cd /workspace; L=/workspace/logo; rm -rf $L/kf $L/out $L/DONE; mkdir -p $L/kf $L/out; cp logo_src.png $L/kf/; cp logo_jobs.json $L/jobs.json
python3 title_edit_cine.py logo_kf.json $L/kf > $L/kf.log 2>&1
python3 title_ltx.py $L $L/kf $L/out > $L/ltx.log 2>&1; touch $L/DONE
while [ ! -f /workspace/tb2/DONE ]; do sleep 30; done
mkdir -p ice fl vout; python3 title_edit_cine.py ori.json ice > ice/ori.log 2>&1
cp fl.json fl/jobs.json; python3 title_ltx.py fl ice vout > fl/log 2>&1; touch fl/DONE
python3 title_edit_cine.py titlefix.json tb/kfq > tb/fix.log 2>&1; touch tb/FIXDONE
