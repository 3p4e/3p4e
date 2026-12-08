#!/bin/bash
# UAE A100-80GB box: Ming logo keyframes (fits in 80 GB), then SkyReels-V2 DF-14B-540P one-shot pilot.
cd /workspace; export PATH=/venv/main/bin:$PATH; mkdir -p logs logo/kf sky
pip install -q -U "huggingface_hub[hf_transfer]" >/dev/null 2>&1
python3 -c "import torch;print(torch.__version__)" > torch_pin.txt; sed -i 's/^/torch==/' torch_pin.txt
( HF_HUB_ENABLE_HF_TRANSFER=1 hf download inclusionAI/Ming-Image-0.2-Design --local-dir /workspace/hf/ming --exclude "assets/*" > logs/hf_ming.log 2>&1 && echo MING_DL_OK >> logs/s.log || echo MING_DL_FAIL >> logs/s.log
  HF_HUB_ENABLE_HF_TRANSFER=1 hf download Skywork/SkyReels-V2-DF-14B-540P --local-dir /workspace/hf/sky > logs/hf_sky.log 2>&1 && echo SKY_DL_OK >> logs/s.log || echo SKY_DL_FAIL >> logs/s.log ) &
( git clone -q --depth 1 https://github.com/inclusionAI/Ming-Image; python3 -m venv --system-site-packages /workspace/venv_img
  /workspace/venv_img/bin/pip install -q -c torch_pin.txt "transformers==4.57.1" "diffusers==0.36.0" accelerate einops peft scipy tokenizers safetensors sentencepiece > logs/pip_img.log 2>&1; echo VENV_IMG $? >> logs/s.log ) &
( git clone -q --depth 1 https://github.com/SkyworkAI/SkyReels-V2; python3 -m venv --system-site-packages /workspace/venv_sky
  grep -viE "^(torch|torchvision|flash_attn|flash-attn|xfuser)" SkyReels-V2/requirements.txt > sky_req.txt
  /workspace/venv_sky/bin/pip install -q -c torch_pin.txt -r sky_req.txt > logs/pip_sky.log 2>&1; echo VENV_SKY $? >> logs/s.log ) &
wait; echo SETUP_END >> logs/s.log
