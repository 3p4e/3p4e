#!/bin/bash
# one venv for HiDream-O1-Image and Ming-Image (their requirement files pin old torch / numpy; the code runs on the image's torch 2.8)
cd /workspace; export PATH=/venv/main/bin:$PATH
[ -d HiDream-O1-Image ] || git clone -q --depth 1 https://github.com/HiDream-ai/HiDream-O1-Image
[ -d Ming-Image ] || git clone -q --depth 1 https://github.com/inclusionAI/Ming-Image
python3 -m venv --system-site-packages /workspace/venv_img
/workspace/venv_img/bin/pip install -q -c torch_pin.txt "transformers==4.57.1" "diffusers==0.36.0" accelerate einops peft scipy tokenizers safetensors sentencepiece > /workspace/logs/pip_img.log 2>&1
echo "$(date +%T) VENV_IMG $?" >> /workspace/logs/setup.log
