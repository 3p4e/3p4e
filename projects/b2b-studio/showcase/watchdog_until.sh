#!/bin/bash
# Replacement watchdog (6 Dec 10:00 UTC): the Foton keyframes were restarted with paint references; credit allows until ~12:20.
# TIMEUP at 12:10 UTC, self-destroy at 12:20 UTC, or at once on /workspace/DRAINED (after every asset is pulled).
UP=1796559000; END=1796559600
while true; do [ $(date +%s) -gt $UP ] && [ ! -f /workspace/TIMEUP ] && date +%T > /workspace/TIMEUP
  if [ -f /workspace/DRAINED ] || [ $(date +%s) -gt $END ]; then read CID CK < /workspace/.vk; echo "$(date +%T) self-destroy" >> /workspace/watchdog.log
    curl -s -X DELETE -H "Authorization: Bearer $CK" "https://console.vast.ai/api/v0/instances/$CID/" >> /workspace/watchdog.log; exit 0; fi
  sleep 60; done
