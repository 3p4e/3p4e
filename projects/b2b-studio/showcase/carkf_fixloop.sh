#!/bin/bash
# After the full car keyframe run (CARKF_ALL_DONE) the GPU works through carkf_fixes.json (kf_o1fix.py, resume-safe), and keeps
# picking up fixes added during the review until /workspace/carkf/FIXES_STOP exists.
L(){ echo "$(date +%T) $*" >> /workspace/showcase.log; }
until grep -q CARKF_ALL_DONE /workspace/showcase.log; do sleep 30; done
cd /workspace/carkf; L CARKF_FIXLOOP_START
while [ ! -f /workspace/carkf/FIXES_STOP ]; do
  /venv/main/bin/python kf_o1fix.py fixes.json /workspace/carkf/kf >> /workspace/carkf_fix.log 2>&1
  sleep 60
done
L CARKF_FIXLOOP_END
