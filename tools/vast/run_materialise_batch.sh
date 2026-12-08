#!/bin/bash
# Sequential materialise runner with skip of finished clips
JOBFILE="/workspace/abra_k6_materialise_batch.json"
OUT="/workspace/out_k6"
LOG="/workspace/materialise_batch.log"
mkdir -p "$OUT"
: > "$LOG"
export K6_STEPS=12
export K6_W=832 K6_H=480 K6_CFG=1.0
export K6_MODELS=/workspace/models/k6lite
for n in $(seq 0 69); do
  if [ -f "$OUT/abra_k6_$(printf '%02d' $n).mp4" ]; then
    echo "[SKIP] $n already done" >> "$LOG"
    continue
  fi
  echo "[START] $n $(date +%H:%M:%S)" >> "$LOG"
  /opt/conda/bin/python /workspace/render_abra_k6.py "$JOBFILE" $n >> "$LOG" 2>&1
  rc=$?
  echo "[END] $n rc=$rc $(date +%H:%M:%S)" >> "$LOG"
  if [ $rc -ne 0 ]; then break; fi
done
echo "[BATCH] done $(date +%H:%M:%S)" >> "$LOG"
