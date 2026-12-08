#!/bin/bash
# Box A (6 Dec, owner: all four): logo 7 re-renders -> BD background keyframes (Qwen) + 22 clips -> remaining 104 title clips.
cd /workspace; export PATH=/venv/main/bin:$PATH
# self-destroy when the queue is drained or after 7 h (cost cap)
eval "$(tr '\0' '\n' < /proc/1/environ | grep -E '^(CONTAINER_ID|CONTAINER_API_KEY)=' | sed 's/^/export /')"
( END=$(( $(date +%s) + 7*3600 )); while [ ! -f /workspace/DRAINED ] && [ $(date +%s) -lt $END ]; do sleep 120; done; sleep 600
  curl -s -X DELETE -H "Authorization: Bearer $CONTAINER_API_KEY" "https://console.vast.ai/api/v0/instances/$CONTAINER_ID/" >> /workspace/selfstop.log ) &
bash setup_bid.sh > setup.log 2>&1
mkdir -p logo/out; cp logo7.json logo/jobs.json; python3 title_ltx.py logo logo/kf logo/out > logo/ltx.log 2>&1; touch logo/DONE
mkdir -p ice fl vout; python3 title_edit_cine.py ori.json ice > ice/ori.log 2>&1
cp fl.json fl/jobs.json; python3 title_ltx.py fl ice vout > fl/log 2>&1; touch fl/DONE
mkdir -p tb2/out; cp tjobs_rest.json tb2/jobs.json; python3 title_ltx.py tb2 tb2/kf tb2/out > tb2/ltx.log 2>&1; touch tb2/DONE
touch /workspace/DRAINED
