#!/bin/bash
# HiDream-O1-Image keyframes: own venv (needs torch>=2.10; ComfyUI/LTX stay on 2.8). Log /workspace/hd.log, frames /workspace/tb/kfh
exec >> /workspace/hd.log 2>&1
cd /workspace
command -v uv >/dev/null || pip install -q uv
[ -d hdenv ] || uv venv -q -p 3.12 hdenv
. hdenv/bin/activate
uv pip install -q "torch>=2.10,<2.11" torchvision --index-url https://download.pytorch.org/whl/cu128
uv pip install -q "transformers==4.57.1" diffusers accelerate einops numpy pillow tqdm scipy huggingface_hub hf_transfer
sed -i 's/"use_flash_attn": True/"use_flash_attn": False/' hdo1/models/pipeline.py
python -c "import torch;print('HD torch',torch.__version__,torch.cuda.get_arch_list()[-1])"
HF_HUB_ENABLE_HF_TRANSFER=1 python -c "from huggingface_hub import snapshot_download;snapshot_download('HiDream-ai/HiDream-O1-Image',local_dir='/workspace/hd_model',allow_patterns=['*.json','*.safetensors','*.txt'])"
echo "$(date +%T) HD_MODEL_OK $(du -sh /workspace/hd_model | cut -f1)"
mkdir -p tb/kfh && cp tb/kf/*_title.png tb/kfh/
while [ ! -f /workspace/PILOT_DONE ]; do sleep 20; done
curl -s -X POST http://127.0.0.1:8188/free -H 'Content-Type: application/json' -d '{"unload_models":true,"free_memory":true}' >/dev/null
python /workspace/tb/hd_edit.py /workspace/tb/edits_cine.json /workspace/tb/kfh /workspace/hd_model
touch /workspace/HD_DONE
