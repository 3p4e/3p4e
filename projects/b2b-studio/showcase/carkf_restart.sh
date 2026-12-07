#!/bin/bash
# Restart the full car keyframe run so it reloads the spec (kf_o1ref.py reads it once at start); resume-safe, finished keyframes stay.
# Kept in a file: the ssh command line must not contain the patterns killed here (tools/VAST_SSH.md lesson 9).
for p in $(pgrep -f "run_carkf.sh"); do kill $p; done
for p in $(pgrep -f "kf_o1ref.py"); do kill $p; done
sleep 2; for p in $(pgrep -f "inference.py"); do kill $p; done
sleep 3; echo "$(date +%T) CARKF_RESTART (spec reloaded)" >> /workspace/showcase.log
nohup /workspace/carkf/run_carkf.sh > /dev/null 2>&1 &
sleep 2; pgrep -af "run_carkf|kf_o1ref|fixloop" | cut -c1-100
