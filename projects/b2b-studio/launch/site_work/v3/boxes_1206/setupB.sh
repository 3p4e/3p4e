#!/bin/bash
cd /workspace; export PATH=/venv/main/bin:$PATH; mkdir -p logs
pip install -q -U "huggingface_hub[hf_transfer]" >/dev/null 2>&1
python3 -c "import torch;print(torch.__version__)" | sed 's/^/torch==/' > torch_pin.txt
( HF_HUB_ENABLE_HF_TRANSFER=1 hf download Skywork/SkyReels-V2-DF-14B-540P --local-dir /workspace/hf/sky > logs/hf_sky.log 2>&1 && echo SKY_DL_OK >> logs/s.log || echo SKY_DL_FAIL >> logs/s.log ) &
git clone -q --depth 1 https://github.com/SkyworkAI/SkyReels-V2; python3 -m venv --system-site-packages /workspace/venv_sky
grep -viE "^(torch|torchvision|flash_attn|flash-attn|xfuser)" SkyReels-V2/requirements.txt > sky_req.txt
/workspace/venv_sky/bin/pip install -q -c torch_pin.txt -r sky_req.txt einops decord "moviepy==1.0.3" opencv-python-headless > logs/pip_sky.log 2>&1
/workspace/venv_sky/bin/python -c "import decord" 2>/dev/null || /workspace/venv_sky/bin/pip install -q eva-decord >> logs/pip_sky.log 2>&1
/venv/main/bin/python patch_attn.py >> logs/s.log 2>&1
(cd SkyReels-V2 && /workspace/venv_sky/bin/python -c "import generate_video_df" >> /workspace/logs/s.log 2>&1 && echo IMPORT_OK >> /workspace/logs/s.log)
wait; echo SETUP_END >> logs/s.log
