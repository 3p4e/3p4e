#!/bin/bash
# clean venv pinned to the box toolkit (cu128); every dependency of Wan2.2 preprocessing (found 1 Dec) + diffusers. Gate: ENV_VERIFIED.
L(){ echo "$(date +%T) $*" >> /workspace/venv.log; }
until [ -f /workspace/CLONE_DONE ]; do sleep 5; done
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader >> /workspace/venv.log; nvcc --version | tail -1 >> /workspace/venv.log
python3 -m venv /workspace/wv && . /workspace/wv/bin/activate && pip install -q -U pip wheel setuptools ninja packaging
pip install -q torch==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/cu128 && L TORCH_OK
printf "torch==2.8.0\ntorchvision==0.23.0\n" > /workspace/constraints.txt; C="-c /workspace/constraints.txt"
cd /workspace/Wan2.2 && grep -v -i "flash_attn" requirements.txt > /tmp/r.txt && pip install -q $C -r /tmp/r.txt && L REQ_OK
pip install -q $C decord peft onnxruntime-gpu pandas matplotlib loguru sentencepiece moviepy hydra-core omegaconf einops easydict && L REQA_OK
SAM2_BUILD_CUDA=0 pip install -q --no-build-isolation $C "git+https://github.com/facebookresearch/sam2.git" && L SAM2_OK
pip install -q $C "diffusers>=0.36" "transformers>=4.55,<5" accelerate ftfy imageio imageio-ffmpeg && L DIFF_OK
python - >> /workspace/venv.log 2>&1 <<'P'
import inspect, torch, sam2, decord, moviepy, hydra, diffusers
from diffusers import WanAnimatePipeline, AutoencoderKLWan
print("CHECK torch", torch.__version__, torch.version.cuda, torch.cuda.is_available(), torch.cuda.get_device_name(0), "diffusers", diffusers.__version__)
print("CALL_ARGS", list(inspect.signature(WanAnimatePipeline.__call__).parameters))
print("FROM_PRETRAINED_DTYPE_KW", "torch_dtype" in inspect.signature(WanAnimatePipeline.from_pretrained).parameters or "dtype")
P
python wan/modules/animate/preprocess/preprocess_data.py --help > /dev/null 2>> /workspace/venv.log && L PP_IMPORT_OK || L PP_IMPORT_FAIL
grep -q "CALL_ARGS" /workspace/venv.log && grep -q PP_IMPORT_OK /workspace/venv.log && L ENV_VERIFIED || L ENV_CHECK_FAIL
