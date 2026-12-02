#!/bin/bash
# AZ Wan2.2-Animate test box (owner 1 Dec: Kling clip -> Wan-Animate "replace" puts AZ into it). Watchdog: TIMEUP at 120 min,
# self-destroy at 150 min (or at once on /workspace/DRAINED). Every output is pulled to the relay before that.
pgrep -x sshd >/dev/null || (command -v sshd >/dev/null && /usr/sbin/sshd)
mkdir -p /workspace; cd /workspace
eval "$(tr '\0' '\n' < /proc/1/environ | grep -E '^(CONTAINER_ID|CONTAINER_API_KEY)=' | sed 's/^/export /')"
echo "$CONTAINER_ID $CONTAINER_API_KEY" > /workspace/.vk; chmod 600 /workspace/.vk
cat > /workspace/watchdog.sh <<'W'
#!/bin/bash
T0=$(date +%s); UP=$(( T0 + ${WD_UP:-120}*60 )); END=$(( T0 + ${WD_END:-150}*60 ))
while true; do [ $(date +%s) -gt $UP ] && [ ! -f /workspace/TIMEUP ] && date +%T > /workspace/TIMEUP; if [ -f /workspace/DRAINED ] || [ $(date +%s) -gt $END ]; then read CID CK < /workspace/.vk; echo "$(date +%T) self-destroy" >> /workspace/stop.log; curl -s -X DELETE -H "Authorization: Bearer $CK" "https://console.vast.ai/api/v0/instances/$CID/" >> /workspace/stop.log; exit 0; fi; sleep 60; done
W
chmod +x /workspace/watchdog.sh; nohup /workspace/watchdog.sh > /dev/null 2>&1 &
# no apt here (lesson 1 Dec: apt competing with Vast's own sshd install, or a hanging Ubuntu mirror, left boxes unreachable)
command -v ffmpeg >/dev/null || (cd /tmp && curl -sL https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz | tar xJ && cp ffmpeg-*-static/ffmpeg ffmpeg-*-static/ffprobe /usr/local/bin/)
nohup bash -c 'pip install -q -U "huggingface_hub[hf_transfer]"; export HF_HUB_ENABLE_HF_TRANSFER=1
hf download Wan-AI/Wan2.2-Animate-14B --local-dir /workspace/Wan2.2-Animate-14B && touch /workspace/DL_DONE' > /workspace/dl.log 2>&1 &
nohup bash -c 'sleep 15
git clone --depth 1 https://github.com/Wan-Video/Wan2.2.git /workspace/Wan2.2 && cd /workspace/Wan2.2 &&
grep -v -i "flash_attn\|^torch" requirements.txt > /tmp/req.txt && pip install -q -r /tmp/req.txt &&
( [ -f requirements_animate.txt ] && grep -v -i "flash_attn\|^torch" requirements_animate.txt > /tmp/reqa.txt && pip install -q -r /tmp/reqa.txt || true ) &&
touch /workspace/ENV_DONE' > /workspace/env.log 2>&1 &
