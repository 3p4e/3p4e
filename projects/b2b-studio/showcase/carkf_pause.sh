#!/bin/bash
# Pause the full car keyframe run (kill it; it is resume-safe) and make the V9 paint references, two at a time.
for p in $(pgrep -f "run_carkf.sh"); do kill $p; done
for p in $(pgrep -f "kf_o1ref.py"); do kill $p; done
echo "$(date +%T) CARKF_PAUSED for paint refs" >> /workspace/showcase.log
cd /workspace/carkf
( /venv/main/bin/python paint_refs.py refs/foton black green grey > /workspace/paint1.log 2>&1 & /venv/main/bin/python paint_refs.py refs/foton blue purple silver > /workspace/paint2.log 2>&1; wait; echo "$(date +%T) PAINT_REFS_DONE" >> /workspace/showcase.log ) > /dev/null 2>&1 &
sleep 1; pgrep -af "paint_refs|kf_o1|run_carkf" | cut -c1-100
