#!/bin/bash
# Replacement watchdog (6 Dec 06:40 UTC): the full O1 car-maker keyframe run (189, ~4.3 h) follows the sector cut on this box.
# TIMEUP at 11:30 UTC, self-destroy at 12:00 UTC, or at once on /workspace/DRAINED (after every asset is pulled).
UP=1796556600; END=1796558400
while true; do [ $(date +%s) -gt $UP ] && [ ! -f /workspace/TIMEUP ] && date +%T > /workspace/TIMEUP
  if [ -f /workspace/DRAINED ] || [ $(date +%s) -gt $END ]; then read CID CK < /workspace/.vk; echo "$(date +%T) self-destroy" >> /workspace/watchdog.log
    curl -s -X DELETE -H "Authorization: Bearer $CK" "https://console.vast.ai/api/v0/instances/$CID/" >> /workspace/watchdog.log; exit 0; fi
  sleep 60; done
