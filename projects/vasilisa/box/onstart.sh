#!/bin/bash
# Start script of the 48 GB box: SSH and the watchdog only (Vast refuses long start scripts); the generators come from setup.sh.
pgrep -x sshd >/dev/null || (command -v sshd >/dev/null && /usr/sbin/sshd)
mkdir -p /workspace/vas; cd /workspace
eval "$(tr '\0' '\n' < /proc/1/environ | grep -E '^(CONTAINER_ID|CONTAINER_API_KEY)=' | sed 's/^/export /')"
echo "$CONTAINER_ID $CONTAINER_API_KEY" > /workspace/.vk; chmod 600 /workspace/.vk
cat > /workspace/watchdog.sh <<'W'
#!/bin/bash
# writes TIMEUP at the warning time; destroys this box at the hard cap, or on DRAINED (everything pulled and checked)
T0=$(date +%s); UP=$((T0 + __UP__*60)); END=$((T0 + __END__*60))
while true; do
  [ $(date +%s) -gt $UP ] && [ ! -f /workspace/TIMEUP ] && date +%T > /workspace/TIMEUP
  if [ -f /workspace/DRAINED ] || [ $(date +%s) -gt $END ]; then read CID CK < /workspace/.vk; curl -s -X DELETE -H "Authorization: Bearer $CK" "https://console.vast.ai/api/v0/instances/$CID/" >> /workspace/stop.log 2>&1; fi
  sleep 60
done
W
chmod +x /workspace/watchdog.sh; setsid nohup /workspace/watchdog.sh > /dev/null 2>&1 < /dev/null &
