#!/bin/bash
# Replaces the waiting fix loop with the concurrent one (launcher in a file: see tools/VAST_SSH.md lesson 9)
for p in $(pgrep -f "carkf_fixloop.sh"); do kill $p; done
nohup /workspace/carkf/carkf_fixloop.sh > /dev/null 2>&1 &
sleep 1; pgrep -af "fixloop|kf_o1fix" | cut -c1-90
