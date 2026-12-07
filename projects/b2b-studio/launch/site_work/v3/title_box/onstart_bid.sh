#!/bin/bash
# Vast onstart: self-destroy watchdog (14 h cost cap, or when /workspace/DRAINED appears); the driver is started over SSH after the upload.
cp /dev/null /workspace/title.log 2>/dev/null
mkdir -p /workspace && cat > /workspace/box_selfstop.sh <<'X'
H=${1:-16}; END=$(( $(date +%s) + H*3600 ))
eval "$(tr '\0' '\n' < /proc/1/environ | grep -E '^(CONTAINER_ID|CONTAINER_API_KEY)=' | sed 's/^/export /')"
while true; do
  if [ -f /workspace/DRAINED ] || [ $(date +%s) -gt $END ]; then
    echo "$(date +%T) self-destroy" >> /workspace/title.log
    curl -s -X DELETE -H "Authorization: Bearer $CONTAINER_API_KEY" "https://console.vast.ai/api/v0/instances/$CONTAINER_ID/" >> /workspace/title.log; exit 0
  fi
  sleep 300
done
X
setsid nohup bash /workspace/box_selfstop.sh 14 < /dev/null > /dev/null 2>&1 &
