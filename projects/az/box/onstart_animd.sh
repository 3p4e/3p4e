#!/bin/bash
# AZ: Wan2.2-Animate replace via the documented diffusers WanAnimatePipeline (+ official Wan2.2 preprocessing).
# Image vastai/pytorch:cuda-12.8.1-auto (sshd built in). No apt. Watchdog: TIMEUP 150 min, destroy at 180 min or on /workspace/DRAINED.
mkdir -p /workspace; cd /workspace
eval "$(tr '\0' '\n' < /proc/1/environ | grep -E '^(CONTAINER_ID|CONTAINER_API_KEY)=' | sed 's/^/export /')"
echo "$CONTAINER_ID $CONTAINER_API_KEY" > /workspace/.vk; chmod 600 /workspace/.vk
cat > /workspace/watchdog.sh <<'W'
#!/bin/bash
T0=$(date +%s); UP=$(( T0 + 150*60 )); END=$(( T0 + 180*60 ))
while true; do [ $(date +%s) -gt $UP ] && [ ! -f /workspace/TIMEUP ] && date +%T > /workspace/TIMEUP; if [ -f /workspace/DRAINED ] || [ $(date +%s) -gt $END ]; then read CID CK < /workspace/.vk; echo "$(date +%T) self-destroy" >> /workspace/stop.log; curl -s -X DELETE -H "Authorization: Bearer $CK" "https://console.vast.ai/api/v0/instances/$CID/" >> /workspace/stop.log; exit 0; fi; sleep 60; done
W
chmod +x /workspace/watchdog.sh; nohup /workspace/watchdog.sh > /dev/null 2>&1 &
command -v ffmpeg >/dev/null || (cd /tmp && curl -sL https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz | tar xJ && cp ffmpeg-*-static/ffmpeg ffmpeg-*-static/ffprobe /usr/local/bin/)
nohup bash -c 'pip install -q -U "huggingface_hub[hf_transfer]"; export HF_HUB_ENABLE_HF_TRANSFER=1
hf download Wan-AI/Wan2.2-Animate-14B --include "process_checkpoint/*" --local-dir /workspace/Wan2.2-Animate-14B && touch /workspace/PP_DL_DONE
hf download Wan-AI/Wan2.2-Animate-14B-Diffusers --local-dir /workspace/Wan2.2-Animate-14B-Diffusers && touch /workspace/DL_DONE' > /workspace/dl.log 2>&1 &
nohup bash -c 'git clone --depth 1 https://github.com/Wan-Video/Wan2.2.git /workspace/Wan2.2 && touch /workspace/CLONE_DONE' > /workspace/clone.log 2>&1 &
