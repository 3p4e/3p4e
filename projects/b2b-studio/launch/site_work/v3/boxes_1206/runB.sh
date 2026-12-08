#!/bin/bash
cd /workspace; export PATH=/venv/main/bin:$PATH
eval "$(tr '\0' '\n' < /proc/1/environ | grep -E '^(CONTAINER_ID|CONTAINER_API_KEY)=' | sed 's/^/export /')"
( END=$(( $(date +%s) + 4*3600 )); while [ ! -f /workspace/DRAINED ] && [ $(date +%s) -lt $END ]; do sleep 120; done; sleep 900
  curl -s -X DELETE -H "Authorization: Bearer $CONTAINER_API_KEY" "https://console.vast.ai/api/v0/instances/$CONTAINER_ID/" >> /workspace/selfstop.log ) &
bash setupB.sh > setupB.out 2>&1
until grep -q SKY_DL_ logs/s.log; do sleep 20; done
/venv/main/bin/python sky_run2.py > sky/run2.log 2>&1
touch /workspace/DRAINED
