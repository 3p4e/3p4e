#!/bin/bash
# The fix re-rolls run alongside the full car keyframe run (two O1 processes share the GPU: ~87 s per keyframe each pair instead of
# 94 s one at a time) and keep picking up fixes added during the review (kf_o1fix.py reads fixes.json at start, resume-safe),
# until /workspace/carkf/FIXES_STOP exists. One kf_o1fix.py at a time.
L(){ echo "$(date +%T) $*" >> /workspace/showcase.log; }
cd /workspace/carkf; L CARKF_FIXLOOP_START
while [ ! -f /workspace/carkf/FIXES_STOP ]; do
  while pgrep -f "kf_o1fix.py fixes.json" > /dev/null; do sleep 20; done
  /venv/main/bin/python kf_o1fix.py fixes.json /workspace/carkf/kf >> /workspace/carkf_fix.log 2>&1
  sleep 60
done
L CARKF_FIXLOOP_END
