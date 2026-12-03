#!/bin/bash
# KB-compliant autonomous run: template ComfyUI (§20), proof clip first (§18), per-clip upload (§17), beacons, cap watchdog.
cd /workspace/bundle; LOG=/workspace/run.log; exec >>$LOG 2>&1
eval "$(tr '\0' '\n' < /proc/1/environ | grep -E '^(CONTAINER_ID|CONTAINER_API_KEY)=' | sed 's/^/export /')"
die(){ beacon "DESTROY $1"; curl -s -X DELETE -H "Authorization: Bearer $CONTAINER_API_KEY" "https://console.vast.ai/api/v0/instances/$CONTAINER_ID/"; exit; }
SLOT=1
beacon(){ u=$(sed -n "${SLOT}p" st_urls.txt); [ -n "$u" ] && { echo "== $(date -u +%T) $*"; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader; df -h /workspace|tail -1; tail -25 $LOG; } > /tmp/b.txt && curl -s -o /dev/null -X PUT -H "Content-Type: application/octet-stream" -H "If-None-Match: *" --data-binary @/tmp/b.txt "$u"; SLOT=$((SLOT+1)); }
up(){ n=$2; u=$(sed -n "${n}p" urls.txt); curl -s -o /dev/null -w "UP $1 %{http_code}\n" -X PUT -H "Content-Type: video/mp4" -H "If-None-Match: *" --data-binary @/workspace/out/$1.mp4 "$u"; }
( sleep 5400; echo HARDSTOP; die hardstop-90min ) &
beacon BOOT
# §20: find the template's ComfyUI + python
for d in /workspace/ComfyUI /opt/workspace-internal/ComfyUI /opt/ComfyUI /ComfyUI; do [ -f $d/main.py ] && COMFY=$d && break; done
for p in /venv/main/bin/python /opt/venv/bin/python $(which python3); do [ -x $p ] && $p -c 'import torch,sys;assert torch.cuda.is_available()' && PY=$p && break; done
export COMFY PY; echo "COMFY=$COMFY PY=$PY"; $PY -c 'import torch;print(torch.__version__)'
[ -z "$COMFY" -o -z "$PY" ] && die no-template-comfy
$PY -m pip freeze | grep -iE '^(torch|torchvision|torchaudio)==' > /workspace/pin.txt
[ -d $COMFY/custom_nodes/ComfyUI-LTXVideo ] || git clone --depth 1 https://github.com/Lightricks/ComfyUI-LTXVideo $COMFY/custom_nodes/ComfyUI-LTXVideo
timeout 900 $PY -m pip install -q -c /workspace/pin.txt -r $COMFY/custom_nodes/ComfyUI-LTXVideo/requirements.txt
beacon NODE_READY
command -v aria2c || (apt-get update -qq && apt-get install -y -qq aria2)
R=https://huggingface.co/comfyicu/LTX-2.5/resolve/main
for f in diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors vae/ltx-2.5-video-vae-bf16.safetensors vae/ltx-2.5-audio-vae-bf16.safetensors; do
  for t in 1 2 3 4; do [ -f /workspace/hf/$f ] && [ ! -f /workspace/hf/$f.aria2 ] && break; aria2c -q -x 16 -s 16 -k 20M --file-allocation=none -c -d /workspace/hf/$(dirname $f) -o $(basename $f) "$R/$f"; done
  mkdir -p $COMFY/models/$(dirname $f); ln -sf /workspace/hf/$f $COMFY/models/$f; ls -l /workspace/hf/$f
done
beacon WEIGHTS_DONE
mkdir -p /workspace/park/kf /workspace/out; cp kf/*.png kf/*.wav /workspace/park/kf/; cp jobs.json /workspace/park/
cd $COMFY; export PORT=8199; nohup $PY main.py --listen 127.0.0.1 --port 8199 > /workspace/comfy.log 2>&1 &
for i in $(seq 1 120); do curl -sf http://127.0.0.1:8199/system_stats >/dev/null && break; sleep 5; done
curl -sf http://127.0.0.1:8199/system_stats >/dev/null || { tail -40 /workspace/comfy.log; die comfy-not-up; }
beacon COMFY_UP
cd /workspace/bundle
cp jobs.json /tmp/all.json
motion(){ $PY - "$1" <<'Q'
import subprocess,sys,numpy as np
r=subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-vf","scale=320:176,format=gray","-f","rawvideo","-"],capture_output=True).stdout
f=np.frombuffer(r,np.uint8).reshape(-1,176,320).astype(float);print(round(float(np.abs(np.diff(f,axis=0)).mean()),2))
Q
}
n=0
for id in mk_god2 mk_az; do
  n=$((n+1)); $PY -c "import json;c=json.load(open('/tmp/all.json'));c['jobs']=[j for j in c['jobs'] if j['id']=='$id'];json.dump(c,open('/workspace/park/jobs.json','w'))"
  $PY batch_a2v.py
  if [ -f /workspace/out/$id.mp4 ]; then up $id $n; beacon "DONE $id motion=$(motion /workspace/out/$id.mp4)"
  else [ $n = 1 ] && { tail -40 /workspace/comfy.log; die proof-failed; }; beacon "FAIL $id"; fi
done
die all-done
