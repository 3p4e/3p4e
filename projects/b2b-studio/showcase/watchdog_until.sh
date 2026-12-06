#!/bin/bash
# Replacement watchdog (6 Dec 01:55 UTC): the car-maker O1 keyframes follow the sector renders on this box. TIMEUP at 09:30 UTC,
# self-destroy at 10:00 UTC, or at once on /workspace/DRAINED (after every asset is pulled).
UP=1796549400; END=1796551200
while true; do [ $(date +%s) -gt $UP ] && [ ! -f /workspace/TIMEUP ] && date +%T > /workspace/TIMEUP
  if [ -f /workspace/DRAINED ] || [ $(date +%s) -gt $END ]; then read CID CK < /workspace/.vk; echo "$(date +%T) self-destroy" >> /workspace/watchdog.log
    curl -s -X DELETE -H "Authorization: Bearer $CK" "https://console.vast.ai/api/v0/instances/$CID/" >> /workspace/watchdog.log; exit 0; fi
  sleep 60; done
