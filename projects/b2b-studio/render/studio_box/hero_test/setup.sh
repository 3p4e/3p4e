#!/bin/bash
# Fresh box with 96 GB card -> full LTX-2.5 (dev, bf16) through the maker's own two-stage pipeline, and Qwen-Image-Edit-2511 in ComfyUI for the pictures.
# Needs /workspace/te.url (short-lived link to the official text encoder; no account key on the box). bash setup.sh   log: /workspace/setup.log
cd /workspace; mkdir setup.lock 2>/dev/null || { echo "already started"; exit; }; export PATH=/venv/main/bin:$PATH
cat > dl.sh <<'D'
# whl.natten.org showed a page of someone else on 27 Dec 2026: nothing is installed from there, the decoder uses Triton
dl() { mkdir -p "$(dirname "$2")"; for t in 1 2 3 4 5; do aria2c -q -c -x 16 -s 16 -k 20M --file-allocation=none -d "$(dirname "$2")" -o "$(basename "$2")" "$3" && break; sleep 5; done; echo "$1  $2" | sha256sum -c && echo "OK $(date +%T) $2" || echo "BAD $2"; }
while [ ! -f TOOLS_OK ]; do sleep 2; done
Q=https://huggingface.co; L=$Q/comfyicu/LTX-2.5/resolve/1026e00f808dbd9601911479b22d65b760737dc8; M=ltx
case $1 in
pic) dl cb5636d852a0ea6a9075ab1bef496c0db7aef13c02350571e388aea959c5c0b4 cm/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors $Q/Comfy-Org/Qwen-Image_ComfyUI/resolve/1f12b17be14c89b026c51a91d67c32f84bb047bc/split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors
 dl a70580f0213e67967ee9c95f05bb400e8fb08307e017a924bf3441223e023d1f cm/vae/qwen_image_vae.safetensors $Q/Comfy-Org/Qwen-Image_ComfyUI/resolve/1f12b17be14c89b026c51a91d67c32f84bb047bc/split_files/vae/qwen_image_vae.safetensors
 dl c9fdc158e46d3b61ef75f21ae866ca2fe808bf4a53643120d1c1e87c19280a4e cm/diffusion_models/qwen_image_edit_2511_fp8mixed.safetensors $Q/Comfy-Org/Qwen-Image-Edit_ComfyUI/resolve/f68ace85e60b4a02a323e394253731947657b7d2/split_files/diffusion_models/qwen_image_edit_2511_fp8mixed.safetensors; touch PIC_DL;;
wan) dl c21c21efa368d529a982a7d89dd11d86608b5937cae9a125d0ffe5491918a100 cm/diffusion_models/wan2.2_i2v_high_noise_14B_fp16.safetensors $Q/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/5df3a4a3ed0628002308022198249dbbbd045d09/split_files/diffusion_models/wan2.2_i2v_high_noise_14B_fp16.safetensors
 dl edb89340c8a6fbf1a70e76a839ae01eaf7d289f05ea1ebd6b1a3fc6f533826e9 cm/diffusion_models/wan2.2_i2v_low_noise_14B_fp16.safetensors $Q/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/5df3a4a3ed0628002308022198249dbbbd045d09/split_files/diffusion_models/wan2.2_i2v_low_noise_14B_fp16.safetensors
 dl 2fc39d31359a4b0a64f55876d8ff7fa8d780956ae2cb13463b0223e15148976b cm/vae/wan_2.1_vae.safetensors $Q/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/5df3a4a3ed0628002308022198249dbbbd045d09/split_files/vae/wan_2.1_vae.safetensors
 dl 7b8850f1961e1cf8a77cca4c964a358d303f490833c6c087d0cff4b2f99db2af cm/text_encoders/umt5_xxl_fp16.safetensors $Q/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/5df3a4a3ed0628002308022198249dbbbd045d09/split_files/text_encoders/umt5_xxl_fp16.safetensors; touch WAN_DL;;
ltx) dl ef7243612fdae7a75cb4d5cee9433e81380675fb6c213bd98ae74a9cd16561d1 $M/te.safetensors "$(cat te.url)"; rm -f te.url
 dl 847e14ca7f3355debca0cea4eaa24ac0fbcdf0061da054ac89ca638a869ddba3 $M/vvae.safetensors $L/vae/ltx-2.5-video-vae-bf16.safetensors
 dl c52733d37f6a7fb7949c3dc0fb468c6cb2169e4d836983a73babb9f0d54837a5 $M/avae.safetensors $L/vae/ltx-2.5-audio-vae-bf16.safetensors
 dl eb5a71fe4068ee87ccdb1c3aa635e547ca76bd2d30ae20ae889f2c325c0677e8 $M/up2.safetensors $L/latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors
 dl 86370bbf79a9eb4edaa158907e2b48a5188fe4c5dc8ce30c7eb8f2f131a9bbf5 $M/dlora.safetensors $L/loras/ltx-2.5-22b-distilled-lora-450-bf16.safetensors
 dl 792a2bad501ca03262c0bc2ce7a2949e85b142ce18e30894aad5bc849c8e7584 $M/dev.safetensors $L/diffusion_models/ltx-2.5-22b-dev-transformer-bf16.safetensors; touch LTX_DL;;
esac
D
cat > env_pic.sh <<'D'
set -e; git init -q ComfyUI 2>/dev/null; cd ComfyUI; git remote add origin https://github.com/comfyanonymous/ComfyUI; git fetch -q --depth 1 origin a277b5bf213e8a44fa34817b7770b54f86ef4cea; git checkout -q --detach FETCH_HEAD
pip freeze | grep -E '^(torch|torchvision|torchaudio)==' > ../pin.txt; pip install -q -r requirements.txt -c ../pin.txt; rm -rf models_old; mv models models_old; ln -s /workspace/cm models; mkdir -p ../cm
python -c "import torch;assert torch.cuda.is_available();print('PIC_ENV', torch.__version__, torch.cuda.get_device_name())"; touch ../PIC_ENV
D
cat > env_ltx.sh <<'D'
# LTX-2 code as ltx2.txz (git archive of c3a7efb18256cba2d76cc32f5b47811d7c9ad642, sent from outside: GitHub was cut off again and again while the models downloaded)
export UV_HTTP_TIMEOUT=300 UV_CONCURRENT_DOWNLOADS=4; mkdir -p LTX2; tar xJf ltx2.txz -C LTX2; cd LTX2; for t in 1 2 3; do pip install -q uv && break; done
python - <<'P'
import re; f="packages/ltx-core/pyproject.toml"; t=open(f).read()
t=re.sub(r"natten = \[.*?\n\]\n","",t,flags=re.S); t=t.replace('natten = { index = "natten" }\n',""); t=re.sub(r'\[\[tool.uv.index\]\]\nname = "natten"\n.*?\n\n',"",t,flags=re.S); open(f,"w").write(t); assert "whl.natten" not in t
P
for t in 1 2 3 4 5; do uv sync -q --python 3.12 --package ltx-pipelines && break; sleep 3; done
.venv/bin/python -c "import torch,triton,ltx_pipelines.ti2vid_two_stages;assert torch.cuda.is_available();print('LTX_ENV', torch.__version__)" && touch ../LTX_ENV
D
# SETS="wan ltx" (default) or "pic ltx"
for j in $(for s in ${SETS:-wan ltx}; do echo "dl.sh:$s"; done) env_pic.sh env_ltx.sh; do setsid nohup bash ${j/:/ } >> setup.log 2>&1 < /dev/null & done; echo started
