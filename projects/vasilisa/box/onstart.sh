#!/bin/bash
# Onstart for both boxes; tools/make_onstart.sh fills in the role and the time caps.
# kf  (48 GB): ComfyUI + Qwen-Image-Edit, painted sheets and first frames.   ltx (96 GB): LTX-2.5 + the Layout-To-Render adapter.
# The ltx role waits for /workspace/.hf (the owner's Hugging Face token, uploaded after boot, never written here): the adapter is gated.
ROLE=__ROLE__
pgrep -x sshd >/dev/null || (command -v sshd >/dev/null && /usr/sbin/sshd)
mkdir -p /workspace/vas; cd /workspace
eval "$(tr '\0' '\n' < /proc/1/environ | grep -E '^(CONTAINER_ID|CONTAINER_API_KEY)=' | sed 's/^/export /')"
echo "$CONTAINER_ID $CONTAINER_API_KEY" > /workspace/.vk; chmod 600 /workspace/.vk
cat > /workspace/watchdog.sh <<'W'
#!/bin/bash
# writes TIMEUP at the warning time; destroys this box at the hard cap, or on DRAINED (everything pulled and checked)
T0=$(date +%s); UP=$((T0 + __UP__*60)); END=$((T0 + __END__*60))
while true; do
  [ $(date +%s) -gt $UP ] && [ ! -f /workspace/TIMEUP ] && date +%T > /workspace/TIMEUP
  if [ -f /workspace/DRAINED ] || [ $(date +%s) -gt $END ]; then read CID CK < /workspace/.vk; curl -s -X DELETE -H "Authorization: Bearer $CK" "https://console.vast.ai/api/v0/instances/$CID/" >> /workspace/stop.log 2>&1; fi
  sleep 60
done
W
chmod +x /workspace/watchdog.sh; setsid nohup /workspace/watchdog.sh > /dev/null 2>&1 < /dev/null &
cat > /workspace/setup.sh <<'X'
#!/bin/bash
ROLE=$1; R=https://huggingface.co; export PATH=$HOME/.local/bin:$PATH; ok=1; M=""
for p in aria2c:aria2 ffmpeg:ffmpeg git:git curl:curl; do command -v ${p%%:*} >/dev/null || M="$M ${p##*:}"; done
[ -n "$M" ] && { apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq $M >/dev/null; }
get() { mkdir -p "$2"; for t in 1 2 3 4 5; do aria2c -q -x 16 -s 16 -k 20M --file-allocation=none -c -d "$2" -o "$(basename "$1")" ${3:+--header="$3"} "$R/$1" && { echo "$(date +%T) GOT $(basename "$1")"; return 0; }; sleep 5; done; echo "$(date +%T) DOWNLOAD_FAILED $1"; return 1; }
if [ "$ROLE" = kf ]; then
  cd /workspace; [ -d ComfyUI ] || git clone -q --depth 1 https://github.com/comfyanonymous/ComfyUI; cd ComfyUI
  python3 -c 'import torch; print("torch==" + torch.__version__)' > /workspace/constraints.txt
  python3 -m pip install -q -c /workspace/constraints.txt -r requirements.txt pillow
  get Comfy-Org/Qwen-Image-Edit/resolve/main/split_files/diffusion_models/qwen_image_edit_2509_fp8_e4m3fn.safetensors models/diffusion_models || ok=0
  get Comfy-Org/Qwen-Image/resolve/main/split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors models/text_encoders || ok=0
  get Comfy-Org/Qwen-Image/resolve/main/split_files/vae/qwen_image_vae.safetensors models/vae || ok=0
  get lightx2v/Qwen-Image-Lightning/resolve/main/Qwen-Image-Edit-2509/Qwen-Image-Edit-2509-Lightning-8steps-V1.0-bf16.safetensors models/loras || ok=0
  python3 -c 'import torch, PIL; assert torch.cuda.is_available(); print(torch.__version__, torch.cuda.get_device_name(0))' || ok=0
else
  cd /workspace; [ -d LTX-2 ] || git clone -q https://github.com/Lightricks/LTX-2.git
  (cd LTX-2 && git checkout -q c3a7efb18256cba2d76cc32f5b47811d7c9ad642) || ok=0   # the version whose options tools/preflight.py checks
  command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
  (cd LTX-2 && uv sync -q) & B=comfyicu/LTX-2.5/resolve/main
  for f in vae/ltx-2.5-video-vae-bf16 vae/ltx-2.5-audio-vae-bf16 latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0 text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16 diffusion_models/ltx-2.5-22b-distilled-transformer-bf16; do get $B/$f.safetensors hf/$(dirname $f) || ok=0; done
  for i in $(seq 120); do [ -s /workspace/.hf ] && break; sleep 10; done
  A=ltx-2.5-22b-ic-lora-layout-to-render-1.0.safetensors
  get Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render/resolve/main/$A hf/ic "Authorization: Bearer $(cat /workspace/.hf 2>/dev/null)" || ok=0; rm -f /workspace/.hf
  [ $(stat -c %s hf/ic/$A 2>/dev/null || echo 0) -gt 1000000000 ] || { ok=0; echo "ADAPTER_MISSING: token refused or licence not accepted"; }
  wait; (cd LTX-2 && uv run python -c 'import torch, ltx_pipelines.ic_lora; assert torch.cuda.is_available(); print(torch.__version__, torch.cuda.get_device_name(0))') || ok=0
fi
[ $ok = 1 ] && touch /workspace/READY && echo READY || echo SETUP_FAILED
X
chmod +x /workspace/setup.sh; setsid nohup /workspace/setup.sh $ROLE > /workspace/setup.log 2>&1 < /dev/null &
