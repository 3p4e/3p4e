#!/bin/bash
# Renders one job twice, restarting ComfyUI before each run, and compares every frame. Usage: bash repeat_test.sh <job id>
# Needs: setup_clean_box.sh finished; /workspace/v3bundle/jobs.json and kf/ in place. Existing clips are not touched.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); W=${WORK:-/workspace}; ID=${1:?give a job id from jobs.json}; PY=$W/venv/bin/python; D=$W/repeat_$ID
[ ! -e "$D" ] || { echo "STOP: $D already exists; move it away first"; exit 1; }
[ ! -e "$W/out/$ID.mp4" ] || { echo "STOP: $W/out/$ID.mp4 exists, so the job would be skipped; move it away first"; exit 1; }
mkdir -p "$D" "$W/out"
start() {
  PID=$(cat "$W/comfy.pid" 2>/dev/null || true)
  if [ -n "$PID" ] && grep -qa main.py "/proc/$PID/cmdline" 2>/dev/null; then kill "$PID"; for i in $(seq 30); do kill -0 "$PID" 2>/dev/null || break; sleep 1; done; fi
  if curl -sf -m 5 http://127.0.0.1:8188/system_stats >/dev/null; then echo "STOP: another ComfyUI is still running on port 8188"; exit 1; fi
  cd "$W/ComfyUI"; HF_HUB_OFFLINE=1 nohup "$PY" main.py --listen 127.0.0.1 --port 8188 ${COMFY_ARGS:-} > "$W/comfy.log" 2>&1 &
  echo $! > "$W/comfy.pid"
  for i in $(seq 90); do curl -sf -m 5 http://127.0.0.1:8188/system_stats >/dev/null && return; sleep 2; done
  echo "STOP: ComfyUI did not start, see $W/comfy.log"; exit 1
}
for n in 1 2; do
  start; "$PY" "$HERE/../ltx_batch.py" --only "$ID"
  [ -s "$W/out/$ID.mp4" ] || { echo "STOP: run $n made no clip"; exit 1; }
  mv "$W/out/$ID.mp4" "$D/run$n.mp4"
  ffmpeg -v error -i "$D/run$n.mp4" -map 0:v -f framemd5 - | grep -v '^#' > "$D/run$n.md5"
done
cp "$W/BUILD_RECORD.json" "$D/"
if cmp -s "$D/run1.md5" "$D/run2.md5"; then echo "REPEAT_OK: all $(wc -l < "$D/run1.md5") frames are identical"
else echo "REPEAT_DIFFERENT: $(diff "$D/run1.md5" "$D/run2.md5" | grep -c '^<' || true) frames differ. Similarity (1.0 = same):"
  ffmpeg -hide_banner -i "$D/run1.mp4" -i "$D/run2.mp4" -lavfi "[0:v][1:v]ssim" -f null - 2>&1 | grep 'SSIM' ; exit 2; fi
