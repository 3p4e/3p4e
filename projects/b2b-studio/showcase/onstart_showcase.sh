#!/bin/bash
# BIG DOGMA showcase box (image vastai/pytorch:2.8.0-cuda-12.8.1-py312: sshd + torch 2.8 cu128 in /venv/main).
# Watchdog: TIMEUP at 420 min, self-destroy at 450 min (v2 full quality: 66 clips x 3.6 min + setup ~ 5 h) or at once on /workspace/DRAINED. sshd is in the image; apt only for
# aria2/ffmpeg, in the background (does not block access).
mkdir -p /workspace; cd /workspace
eval "$(tr '\0' '\n' < /proc/1/environ | grep -E '^(CONTAINER_ID|CONTAINER_API_KEY)=' | sed 's/^/export /')"
echo "$CONTAINER_ID $CONTAINER_API_KEY" > /workspace/.vk; chmod 600 /workspace/.vk
cat > /workspace/watchdog.sh <<'W'
#!/bin/bash
T0=$(date +%s); UP=$(( T0 + 420*60 )); END=$(( T0 + 450*60 ))
while true; do [ $(date +%s) -gt $UP ] && [ ! -f /workspace/TIMEUP ] && date +%T > /workspace/TIMEUP; if [ -f /workspace/DRAINED ] || [ $(date +%s) -gt $END ]; then read CID CK < /workspace/.vk; echo "$(date +%T) self-destroy" >> /workspace/stop.log; curl -s -X DELETE -H "Authorization: Bearer $CK" "https://console.vast.ai/api/v0/instances/$CID/" >> /workspace/stop.log; exit 0; fi; sleep 60; done
W
chmod +x /workspace/watchdog.sh; nohup /workspace/watchdog.sh > /dev/null 2>&1 &
nohup bash -c '(command -v aria2c && command -v ffmpeg) >/dev/null || (apt-get update -qq && apt-get install -y -qq aria2 ffmpeg); command -v aria2c >/dev/null && touch /workspace/TOOLS_OK' > /workspace/tools.log 2>&1 &
