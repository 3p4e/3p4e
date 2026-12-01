#!/bin/bash
# After draft 2 (owner 1 Dec): pack every draft-2 asset for the relay pull, then train AZ LoRA v8 (real photos + approved Soul images).
export PATH=/root/.local/bin:/usr/local/nvidia/bin:/usr/local/cuda/bin:/opt/conda/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
L(){ echo "$(date +%T) $*" >> /workspace/d2.log; }
until grep -q -E "D2_DONE|FAIL" /workspace/d2.log; do sleep 30; done
# hold the GPU for redo renders of failed shots: start on /workspace/GO8, or at 04:40 UTC at the latest
until [ -f /workspace/GO8 ] || [ "$(date -u +%H%M)" -ge 0440 ]; do sleep 30; done
cd /workspace && tar czf mt2_assets.tmp.tgz --ignore-failed-read mt2/final mt2/lit mt2/edit mt2/kf* mt2/dbg clay/out2 2>/dev/null; mv mt2_assets.tmp.tgz mt2_assets.tgz; L ASSETS_PACKED
cd /workspace/LTX-2/packages/ltx-trainer
uv run python scripts/preprocess.py /workspace/ds8/az_lora_v8.yaml > /workspace/pre8.log 2>&1 || { L PRE8_FAIL; exit 1; }
uv run python scripts/train.py /workspace/ds8/az_lora_v8.yaml > /workspace/train8.log 2>&1 || { L TRAIN8_FAIL; exit 1; }
for s in 02000 02500 03000; do cp /workspace/out_az8/checkpoints/step_$s/weights.safetensors /workspace/azlora/az_lora_v8_step$s.safetensors; done
L TRAIN8_DONE
