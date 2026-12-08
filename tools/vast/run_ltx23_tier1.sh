#!/bin/bash
set -u
exec > /workspace/logs/tier1_ltx23.log 2>&1
say(){ echo "[T1 $(date -u +%H:%M:%S)] $*"; }
say "BATCH START"

PY=/workspace/LTX-2/.venv/bin/python
MODELS=/workspace/models/ltx23
JOBS=/workspace/tier1_jobs.json
OUT=/workspace/out
STILLS=/workspace/stills
mkdir -p $OUT $STILLS /workspace/logs

NJ=$(python3 -c "import json;print(len(json.load(open('$JOBS'))))")
say "jobs=$NJ"

for i in $(seq 0 $((NJ-1))); do
  JOB=$(python3 -c "import json;print(json.dumps(json.load(open('$JOBS'))[$i]))")
  JID=$(echo "$JOB" | python3 -c "import json,sys;print(json.load(sys.stdin)['id'])")
  PROMPT=$(echo "$JOB" | python3 -c "import json,sys;print(json.load(sys.stdin)['prompt'])")
  VAR=$(echo "$JID" | grep -oE 'day|night')
  KIDX=$(echo "$JID" | awk -F'_' '{print $NF}')
  KF="$STILLS/kf_${VAR}_${KIDX}.png"
  OUTF="$OUT/t1_${JID}.mp4"

  if [ -f "$OUTF" ] && [ $(stat -c%s "$OUTF" 2>/dev/null || echo 0) -gt 100000 ]; then
    say "SKIP $JID (exists $(stat -c%s "$OUTF") bytes)"
    continue
  fi

  say "RENDER $i/$NJ $JID kf=$KF"
  if [ ! -f "$KF" ]; then
    say "FATAL missing kf $KF"
    continue
  fi

  SEED=$((4200 + i))
  ERRLOG="/workspace/logs/clip_err_${JID}.log"

  $PY -m ltx_pipelines.distilled \
    --distilled-checkpoint-path "$MODELS/ltx-2.3-22b-distilled-1.1.safetensors" \
    --gemma-root "$MODELS/gemma-3-12b-it" \
    --prompt "$PROMPT" \
    --output-path "$OUTF" \
    --image "$KF" 0 0.8 \
    --height 704 --width 512 --num-frames 97 --frame-rate 24 --seed $SEED \
    --lora "$MODELS/ltx-2.3-22b-distilled-lora-384-1.1.safetensors" 0.5 \
    --spatial-upsampler-path "$MODELS/ltx-2.3-spatial-upscaler-x2-1.1.safetensors" \
    2> "$ERRLOG"
  rc=$?
  sz=$(stat -c%s "$OUTF" 2>/dev/null || echo 0)
  say "END $JID rc=$rc bytes=$sz"
  if [ "$rc" = "0" ] && [ "$sz" -gt 100000 ]; then
    say "OK $JID"
  else
    say "FAIL $JID rc=$rc bytes=$sz"
    tail -5 "$ERRLOG" 2>/dev/null | while read line; do say "  ERR: $line"; done
  fi
done

say "BATCH COMPLETE"
date -u > /workspace/T1_DONE
