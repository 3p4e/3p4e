#!/bin/bash
# starts the picture jobs as soon as their models are complete: character sheets, dashboard pictures
export PATH=/venv/main/bin:$PATH; cd /workspace/vas; M=/workspace/ComfyUI/models
have() { [ -f /workspace/.base ] && for f in "$@"; do [ -f $M/$f ] && [ ! -f $M/$f.aria2 ] || return 1; done; }
E1="vae/qwen_image_vae.safetensors text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors loras/Qwen-Image-Edit-2511-Lightning-8steps-V1.0-bf16.safetensors diffusion_models/qwen_image_edit_2511_fp8mixed.safetensors"
until have $E1; do sleep 3; grep -q SETUP_FAILED /workspace/setup.log && exit 1; done
python3 run_kf.py sheets
until [ -f /workspace/READY ]; do sleep 3; grep -q SETUP_FAILED /workspace/setup.log && exit 1; done
python3 run_kf.py base && python3 run_kf.py settings; python3 run_kf.py drawing_styles; echo GO_KF_DONE
