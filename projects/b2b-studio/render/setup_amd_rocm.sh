#!/bin/bash
# BIG DOGMA AMD Developer Cloud LTX-2.5 one-shot test setup.
# Run only on the dedicated, user-approved MI300X VM. No VM creation or teardown is performed here.
set -Eeuo pipefail
export DEBIAN_FRONTEND=noninteractive
mkdir -p /workspace
cd /workspace
exec > >(tee -a /workspace/amd_setup.log) 2>&1

PY="${PYTHON_BIN:-python3}"
echo "[1/6] Verifying ROCm PyTorch with $PY"
"$PY" - <<'PYCHECK'
import json
import torch
assert torch.version.hip, f"ROCm PyTorch required; got torch={torch.__version__}, hip={torch.version.hip}, cuda={torch.version.cuda}"
assert torch.cuda.is_available(), "ROCm PyTorch is installed but no AMD GPU is available"
name = torch.cuda.get_device_name(0)
x = torch.ones((1024, 1024), device="cuda", dtype=torch.float32)
y = (x @ x).mean().item()
assert y == 1.0, y
print(json.dumps({"torch": torch.__version__, "hip": torch.version.hip, "gpu": name, "device_count": torch.cuda.device_count(), "smoke_test": "ok"}))
PYCHECK

command -v ffmpeg >/dev/null || { apt-get update -qq; apt-get install -y -qq ffmpeg; }
command -v git >/dev/null || apt-get install -y -qq git
command -v aria2c >/dev/null || apt-get install -y -qq aria2
command -v curl >/dev/null || apt-get install -y -qq curl

echo "[2/6] Installing ComfyUI and LTX nodes"
[ -d /workspace/ComfyUI ] || git clone --depth 1 https://github.com/comfyanonymous/ComfyUI /workspace/ComfyUI
cd /workspace/ComfyUI
[ -d custom_nodes/ComfyUI-LTXVideo ] || git clone --depth 1 https://github.com/Lightricks/ComfyUI-LTXVideo custom_nodes/ComfyUI-LTXVideo
"$PY" -m pip freeze 2>/dev/null | grep -iE '^(torch|torchvision|torchaudio)==' > /workspace/torch_pin.txt
"$PY" -m pip install -q -c /workspace/torch_pin.txt -r requirements.txt
"$PY" -m pip install -q -c /workspace/torch_pin.txt -r custom_nodes/ComfyUI-LTXVideo/requirements.txt
"$PY" -m pip install -q -U "huggingface_hub[hf_transfer]"

echo "[3/6] Downloading the existing LTX-2.5 model set"
R=https://huggingface.co/comfyicu/LTX-2.5/resolve/main
for f in diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors vae/ltx-2.5-video-vae-bf16.safetensors; do
  mkdir -p "/workspace/hf/$(dirname "$f")"
  for attempt in 1 2 3 4 5 6; do
    [ -s "/workspace/hf/$f" ] && [ ! -f "/workspace/hf/$f.aria2" ] && break
    aria2c -q -x 16 -s 16 -k 20M --file-allocation=none -c \
      -d "/workspace/hf/$(dirname "$f")" -o "$(basename "$f")" "$R/$f"
  done
  [ -s "/workspace/hf/$f" ] || { echo "Model download failed: $f"; exit 1; }
  echo "GOT $f $(stat -c %s "/workspace/hf/$f")"
done
ln -sfn /workspace/hf/diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors models/diffusion_models/
ln -sfn /workspace/hf/text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors models/text_encoders/
ln -sfn /workspace/hf/vae/ltx-2.5-video-vae-bf16.safetensors models/vae/

echo "[4/6] Checking uploaded test bundle"
[ -s /workspace/ltx_batch.py ] || { echo "Missing /workspace/ltx_batch.py"; exit 1; }
[ -s /workspace/v3bundle/jobs.json ] || { echo "Missing /workspace/v3bundle/jobs.json"; exit 1; }
[ -s /workspace/v3bundle/kf/a01.png ] || { echo "Missing /workspace/v3bundle/kf/a01.png"; exit 1; }
mkdir -p /workspace/ComfyUI/input /workspace/out

echo "[5/6] Starting ComfyUI"
if ! pgrep -f "main.py --listen 127.0.0.1 --port 8188" >/dev/null; then
  nohup "$PY" main.py --listen 127.0.0.1 --port 8188 > /workspace/comfy.log 2>&1 &
fi
ready=0
for _ in $(seq 1 120); do
  if curl -sf http://127.0.0.1:8188/system_stats >/workspace/system_stats.json; then ready=1; break; fi
  sleep 5
done
[ "$ready" = 1 ] || { tail -100 /workspace/comfy.log; exit 1; }
"$PY" - <<'PYCHECK'
import json
s=json.load(open('/workspace/system_stats.json'))
print(json.dumps(s.get('system',{}),indent=2))
PYCHECK

echo "[6/6] SETUP_DONE — run: cd /workspace/ComfyUI && $PY /workspace/ltx_batch.py --only amd_a01"
