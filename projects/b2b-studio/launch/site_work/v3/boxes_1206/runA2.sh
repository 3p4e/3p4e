#!/bin/bash
# 6 Dec 20:35: re-run the 7 titles whose render failed on box C (input decode error), then self-destroy once box A's own queue
# (DRAINED) and this batch (tb3/DONE) are both finished, or after 3 h (cost cap). Replaces runA.sh's watchdog.
cd /workspace; export PATH=/venv/main/bin:$PATH
eval "$(tr '\0' '\n' < /proc/1/environ | grep -E '^(CONTAINER_ID|CONTAINER_API_KEY)=' | sed 's/^/export /')"
( END=$(( $(date +%s) + 3*3600 )); while { [ ! -f /workspace/DRAINED ] || [ ! -f /workspace/tb3/DONE ]; } && [ $(date +%s) -lt $END ]; do sleep 60; done; sleep 600
  curl -s -X DELETE -H "Authorization: Bearer $CONTAINER_API_KEY" "https://console.vast.ai/api/v0/instances/$CONTAINER_ID/" >> /workspace/selfstop.log ) &
python3 title_ltx.py tb3 tb2/kf tb2/out > tb3/log 2>&1; touch tb3/DONE
