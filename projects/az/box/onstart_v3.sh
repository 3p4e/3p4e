#!/bin/bash
# AZ box v3 (owner 1 Dec): every asset is copied to the relay as soon as it exists. Watchdog: at 150 min (WD_UP) it writes
# /workspace/TIMEUP (the relay pulls everything), then destroys the box at 180 min (WD_END; sized to the credit) or at once on /workspace/DRAINED.
pgrep -x sshd >/dev/null || (command -v sshd >/dev/null && /usr/sbin/sshd)
mkdir -p /workspace; cd /workspace
eval "$(tr '\0' '\n' < /proc/1/environ | grep -E '^(CONTAINER_ID|CONTAINER_API_KEY)=' | sed 's/^/export /')"
echo "$CONTAINER_ID $CONTAINER_API_KEY" > /workspace/.vk; chmod 600 /workspace/.vk
cat > /workspace/watchdog.sh <<'W'
#!/bin/bash
T0=$(date +%s); UP=$(( T0 + ${WD_UP:-150}*60 )); END=$(( T0 + ${WD_END:-180}*60 ))
while true; do [ $(date +%s) -gt $UP ] && [ ! -f /workspace/TIMEUP ] && date +%T > /workspace/TIMEUP; if [ -f /workspace/DRAINED ] || [ $(date +%s) -gt $END ]; then read CID CK < /workspace/.vk; echo "$(date +%T) self-destroy" >> /workspace/stop.log; curl -s -X DELETE -H "Authorization: Bearer $CK" "https://console.vast.ai/api/v0/instances/$CID/" >> /workspace/stop.log; exit 0; fi; sleep 60; done
W
chmod +x /workspace/watchdog.sh; nohup /workspace/watchdog.sh > /dev/null 2>&1 &
nohup bash -c 'apt-get update -qq; apt-get install -y -qq aria2 ffmpeg git curl >/dev/null; R=https://huggingface.co/comfyicu/LTX-2.5/resolve/main
for f in vae/ltx-2.5-video-vae-bf16.safetensors vae/ltx-2.5-audio-vae-bf16.safetensors latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors diffusion_models/ltx-2.5-22b-distilled-transformer-bf16.safetensors; do mkdir -p /workspace/hf/$(dirname $f); for t in 1 2 3 4 5; do aria2c -q -x 16 -s 16 -k 20M --file-allocation=none -c -d /workspace/hf/$(dirname $f) -o $(basename $f) "$R/$f" && break; sleep 5; done; echo "$(date +%T) GOT $f"; done
touch /workspace/DL_DONE' > /workspace/dl.log 2>&1 &
nohup bash -c 'sleep 20; command -v git >/dev/null || (apt-get update -qq && apt-get install -y -qq git); curl -LsSf https://astral.sh/uv/install.sh | sh; export PATH=$HOME/.local/bin:$PATH
git clone --depth 1 https://github.com/Lightricks/LTX-2.git /workspace/LTX-2 && cd /workspace/LTX-2 && uv sync && touch /workspace/ENV_DONE
cd /workspace && git clone --depth 1 https://github.com/comfyanonymous/ComfyUI && cd ComfyUI && pip install -q -r requirements.txt
R=https://huggingface.co; get() { mkdir -p models/$2; for t in 1 2 3 4 5; do aria2c -q -x 16 -s 16 -k 20M --file-allocation=none -c -d models/$2 -o $(basename $1) "$R/$1" && break; done; echo "GOT $1"; }
get Comfy-Org/Qwen-Image-Edit/resolve/main/split_files/diffusion_models/qwen_image_edit_2509_fp8_e4m3fn.safetensors diffusion_models
get Comfy-Org/Qwen-Image/resolve/main/split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors text_encoders
get Comfy-Org/Qwen-Image/resolve/main/split_files/vae/qwen_image_vae.safetensors vae
get lightx2v/Qwen-Image-Lightning/resolve/main/Qwen-Image-Edit-2509/Qwen-Image-Edit-2509-Lightning-8steps-V1.0-bf16.safetensors loras
touch /workspace/COMFY_DONE' > /workspace/env.log 2>&1 &
