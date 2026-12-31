#!/bin/bash
# MAGI-2 preview (NVFP4, Apache 2.0) in ComfyUI 0.46.0 on a 96 GB card with driver 580+. Versions as measured by magi2free-labs. No sound decoder (own licence, not needed).
# Needs pack.tgz (Colnb83/comfyui-magi2-native at dc3b745, read on 31 Dec 2026), files.txt. Flags LTX_DL / LTX_ENV are the names shoot.py waits for.
cd /workspace; mkdir setup.lock 2>/dev/null || { echo "already started"; exit; }; export PATH=/venv/main/bin:$PATH; mkdir -p clips ltx
cat > dl.sh <<'D'
while [ ! -f TOOLS_OK ]; do sleep 1; done
one() { mkdir -p "$(dirname "$2")"; for t in 1 2 3 4 5; do aria2c -q -c -x 16 -s 16 -k 20M --file-allocation=none -d "$(dirname "$2")" -o "$(basename "$2")" "$3" && break; sleep 4; done
 [ "$1" = - ] && { [ -s "$2" ] || echo "BAD $2"; return; }; echo "$1  $2" | sha256sum -c --quiet && echo "OK $(date +%T) $2" || echo "BAD $2"; }; export -f one
xargs -P 4 -L 1 bash -c 'one "$0" "$1" "$2"' < files.txt; touch LTX_DL
D
cat > env.sh <<'D'
set -e; mkdir -p ComfyUI; for t in 1 2 3 4 5; do curl -sfL https://codeload.github.com/Comfy-Org/ComfyUI/tar.gz/77a66bf383752e8de414fded865bbe72d27e7e7f -o c.tgz && gzip -t c.tgz && break; sleep 4; done
tar xzf c.tgz -C ComfyUI --strip-components=1; mkdir -p ComfyUI/custom_nodes/comfyui-magi2-native; tar xzf pack.tgz -C ComfyUI/custom_nodes/comfyui-magi2-native --strip-components=1
pip install -q uv; uv pip install -q --python "$(which python)" torch==2.14.1+cu130 torchvision torchaudio --index-url https://download.pytorch.org/whl/cu130
pip freeze | grep -E '^(torch|torchvision|torchaudio)==' > pin.txt; uv pip install -q --python "$(which python)" -r ComfyUI/requirements.txt "transformers>=5" triton accelerate -c pin.txt
command -v gcc > /dev/null || apt-get install -y -qq gcc g++; cp k/*.jpg ComfyUI/input/; rm -rf ComfyUI/models; ln -s /workspace/ltx ComfyUI/models
python -c "import torch,triton,transformers;assert torch.cuda.is_available();print('ENV', torch.__version__, triton.__version__, transformers.__version__, torch.cuda.get_device_name())"; touch LTX_ENV
D
for j in dl env; do setsid nohup bash $j.sh >> setup.log 2>&1 < /dev/null & done; echo started
