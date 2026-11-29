#!/bin/bash
# Runs on the Vast box: destroys THIS instance with its own instance-scoped key (CONTAINER_API_KEY, set by Vast) when the relay has
# copied every clip (/workspace/DRAINED) or when the cost deadline passes (hours in $1, default 16).
H=${1:-16}; END=$(( $(date +%s) + H*3600 ))
eval "$(tr '\0' '\n' < /proc/1/environ | grep -E '^(CONTAINER_ID|CONTAINER_API_KEY)=' | sed 's/^/export /')"
while true; do
  if [ -f /workspace/DRAINED ] || [ $(date +%s) -gt $END ]; then
    echo "$(date +%T) self-destroy (drained=$([ -f /workspace/DRAINED ] && echo 1 || echo 0))" >> /workspace/regen.log
    curl -s -X DELETE -H "Authorization: Bearer $CONTAINER_API_KEY" "https://console.vast.ai/api/v0/instances/$CONTAINER_ID/" >> /workspace/regen.log; exit 0
  fi
  sleep 300
done
