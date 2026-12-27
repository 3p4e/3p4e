#!/bin/bash
# English voices on one 16-24 GB card, image of vast_box.py (PyTorch 2.8). Put go.sh, vox_en.py, en.json in /workspace/voice, then: setsid nohup bash go.sh > ../v.log 2>&1 < /dev/null &
cd /workspace; mkdir v.lock 2>/dev/null || exit; set -e; P=/venv/main/bin/python; [ -x $P ] || P=$(command -v python3)
export PIP_DEFAULT_TIMEOUT=120
$P -m pip install -q --retries 8 voxcpm==2.0.3 transformers==5.27.1 faster-whisper==1.2.1 ctranslate2==4.9.5 speechbrain==1.1.2 librosa==1.0.1 soundfile==0.14.0 "torch==2.8.0" "torchaudio==2.8.0"
$P -c "import torch;print(torch.__version__,torch.cuda.get_device_name(0));torch.zeros(9).cuda()"; $P -m pip freeze > vox_freeze.txt; echo "INSTALLED $(date +%T)"
export LD_LIBRARY_PATH=$($P -c 'import nvidia.cudnn.lib as a,nvidia.cublas.lib as b;print(list(a.__path__)[0]+":"+list(b.__path__)[0])' 2>/dev/null || true):$LD_LIBRARY_PATH
$P voice/vox_en.py make; $P voice/vox_en.py score; echo "ALL_DONE $(date +%T)"
