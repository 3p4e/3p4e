#!/bin/bash
# Proven fix (memory-verified): torch 2.6.0 too old for ComfyUI HEAD deps.
# comfy-kitchen 0.2.41 + comfy-aimdo 0.6.0 need torch >= 2.8.
# Driver 570.133.20 = CUDA 12.8 ceiling -> cu128 wheels (NOT cu132).
set -x
exec > /workspace/torch_fix.log 2>&1
cd /workspace/ComfyUI || exit 1

PY=$(command -v python3)
echo "PY=$PY"

# 1. remaining requirements, do not let pip downgrade/upgrade torch
"$PY" -m pip install --no-input --break-system-packages -r requirements.txt 2>&1 | tail -5
"$PY" -m pip install --no-input --break-system-packages -r custom_nodes/ComfyUI-LTXVideo/requirements.txt 2>&1 | tail -5

# 2. upgrade torch to newest cu128 build (2.11.0), not 2.12.1
"$PY" -m pip install --no-input --break-system-packages --progress-bar off --upgrade \
  --index-url https://download.pytorch.org/whl/cu128 torch==2.11.0 torchvision torchaudio 2>&1 | tail -8

# 3. verify CUDA with real matmul
"$PY" - <<'PY
import torch
print("TORCH", torch.__version__, "CUDA_RT", torch.version.cuda, "AVAIL", torch.cuda.is_available(), flush=True)
x = torch.randn(64, 64, device="cuda")
print("MATMUL_OK", (x @ x).sum().item(), flush=True)
PY

# 4. the two failing imports
"$PY" -c 'import comfy_kitchen; print("KITCHEN_OK", getattr(comfy_kitchen, "__version__", "?"))'
"$PY" -c 'import comfy_aimdo.control; print("AIMDO_OK")'

echo "---FIX_DONE---"
