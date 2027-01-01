#!/bin/bash
# Voice test on one 48 GB box (LTX for the speaking close-up needs it; VoxCPM2 alone needs about 8 GB). render/ in /workspace/render, then: bash go.sh   (each job once; logs v.log and l.log)
# Pack render/clean_box, render/studio_box/voice_test AND render/ltx_batch.py. Start lips.py only after VOX_DONE: LTX, the voice model and the transcriber together do not fit in 48 GB.
# Node and model are pinned to the versions of the 25 Dec run; the pins were added afterwards.
cd /workspace; mkdir voice.lock 2>/dev/null || { echo "already started"; exit; }; H=/workspace/render/studio_box/voice_test; export PATH=/venv/main/bin:$PATH
cat > v.sh <<A
set -e; while [ ! -x uvtool/bin/uv ] || [ ! -f /workspace/ComfyUI/requirements.txt ]; do sleep 2; done; U=uvtool/bin/uv; X=ComfyVox/custom_nodes/ComfyUI_RH_VoxCPM
\$U venv -q --python 3.12 --managed-python venv_vox; git clone -q ComfyUI ComfyVox; mkdir -p ComfyVox/models/voxcpm
git clone -q https://github.com/HM-RunningHub/ComfyUI_RH_VoxCPM \$X; git -C \$X checkout -q 1cd7b29fb6596588319fc5ad49cd78f5b5375d76; git -C \$X rev-parse HEAD > vox_node_commit.txt
export UV_HTTP_TIMEOUT=300 UV_CONCURRENT_DOWNLOADS=6; ok=; for t in 1 2 3 4; do \$U pip install -q --python venv_vox/bin/python --index https://download.pytorch.org/whl/cu126 --index-strategy unsafe-best-match -r $H/requirements.lock && ok=1 && break; echo "retry \$t"; done; [ -n "\$ok" ]
\$U pip freeze --python venv_vox/bin/python > vox_freeze.txt; echo "INSTALLED \$(date +%T)"
venv_vox/bin/python - <<'P'
from huggingface_hub import snapshot_download as d
from concurrent.futures import ThreadPoolExecutor as E
r = "7936080b41163874f38610f46f438e2c0757f9fd"; open("/workspace/vox_model_rev.txt", "w").write(r); L = [("openbmb/VoxCPM2", r), ("Systran/faster-whisper-large-v3", None), ("speechbrain/spkrec-ecapa-voxceleb", None)]
p = list(E(3).map(lambda x: d(x[0], revision=x[1]), L)); import os; os.symlink(p[0], "/workspace/ComfyVox/models/voxcpm/VoxCPM2")
P
echo "MODELS \$(date +%T)"; export LD_LIBRARY_PATH=\$(venv_vox/bin/python -c 'import nvidia.cudnn.lib as a,nvidia.cublas.lib as b;print(list(a.__path__)[0]+":"+list(b.__path__)[0])' 2>/dev/null)
venv_vox/bin/python $H/vox.py make; venv_vox/bin/python $H/vox.py score; touch VOX_DONE; echo "VOX_DONE \$(date +%T)"
cd ComfyVox; setsid nohup ../venv_vox/bin/python main.py --listen 127.0.0.1 --port 8190 > ../comfyvox.log 2>&1 < /dev/null & cd /workspace
for i in \$(seq 40); do curl -sf -m 3 http://127.0.0.1:8190/system_stats >/dev/null && break; sleep 2; done; venv_vox/bin/python $H/node.py \$(ls vox/design_A*.wav | head -1); echo "NODE_END \$(date +%T)"
A
cat > l.sh <<A
bash render/clean_box/setup_clean_box.sh || exit 1; source render/clean_box/versions.env
aria2c -q -c -x 16 -s 16 --file-allocation=none -d ComfyUI/models/vae -o ltx-2.5-audio-vae-bf16.safetensors https://huggingface.co/\$MODEL_REPO/resolve/\$MODEL_REV/vae/ltx-2.5-audio-vae-bf16.safetensors || { echo "STOP audio vae"; exit 1; }
sha256sum ComfyUI/models/vae/ltx-2.5-audio-vae-bf16.safetensors; touch LTX_READY; echo "LTX_READY \$(date +%T)"
A
for j in v l; do setsid nohup bash $j.sh > $j.log 2>&1 < /dev/null & done; echo started
