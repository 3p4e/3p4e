#!/bin/bash
# Studio generation workflow on one GPU box (48 GB, driver 560+, 180 GB disk). Copy projects/b2b-studio/render to /workspace/render, then:
#   workflow.sh setup blender|keyframes|ltx|all     install a stage (safe to repeat)
#   workflow.sh blender atp|gearbox                 exact 3D film -> /workspace/out3d/<film>.mp4 + first and last frame as keyframes
#   workflow.sh keyframes FILE.json                 photoreal keyframes with HiDream-O1 -> /workspace/v3bundle/kf
#   workflow.sh ltx FILE.json                       5 s clips from keyframes with LTX-2.5 -> /workspace/out
set -euo pipefail
export PATH=/venv/main/bin:$PATH; W=/workspace; R=$W/render; HERE=$(cd "$(dirname "$0")" && pwd); say() { echo "$(date +%T) $*" | tee -a $W/workflow.log; }
UV=$W/uvtool/bin/uv; HD_CODE=2c2d29ff729e48f33e41f49edfdbd81d5ac103b4; HD_REV=0b0901d99f200389e138c61946af1185f5f49a13; FILMS=$W/out3d; KF=$W/v3bundle/kf; mkdir -p $FILMS $KF
uvtool() { [ -x $UV ] || { source $R/clean_box/versions.env; python3 -m venv $W/uvtool; $W/uvtool/bin/pip install -q "uv==$UV_VERSION"; }; }

setup_blender() {
  uvtool; [ -x $W/venv3d/bin/python ] || $UV venv -q --python 3.13 --managed-python $W/venv3d
  $UV pip install -q --python $W/venv3d/bin/python bpy==5.3.1 biotite scipy shapely
  { command -v ffmpeg && $W/venv3d/bin/python -c "import bpy"; } >/dev/null 2>&1 || { apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg libsm6 libice6 libxi6 libxkbcommon0 libgl1 libegl1 libxrender1 libxfixes3 libxxf86vm1; }
  $W/venv3d/bin/python -c "import bpy"
  [ -s $W/pdb/6n2y_opm.pdb ] || bash $R/blender/fetch_data.sh $W/pdb
  (cd $R/blender && $W/venv3d/bin/python check_mesh.py && $W/venv3d/bin/python atp_synthase.py check $W/pdb | tail -2); say BLENDER_READY
}
setup_keyframes() {
  uvtool; [ -d $W/HiDream-O1-Image ] || { git init -q $W/HiDream-O1-Image; git -C $W/HiDream-O1-Image fetch -q --depth 1 https://github.com/HiDream-ai/HiDream-O1-Image $HD_CODE; git -C $W/HiDream-O1-Image checkout -q --detach FETCH_HEAD; }
  git -C $W/HiDream-O1-Image rev-parse HEAD > $W/hidream_commit.txt
  [ -d $W/venv_img ] || python3 -m venv --system-site-packages $W/venv_img
  python3 -m pip freeze | grep -iE '^(torch|torchvision|torchaudio)==' > $W/torch_pin.txt
  $W/venv_img/bin/pip install -q -c $W/torch_pin.txt "transformers==4.57.1" "diffusers==0.36.0" accelerate einops scipy safetensors sentencepiece "huggingface_hub[hf_transfer]"
  HF_HUB_ENABLE_HF_TRANSFER=1 $W/venv_img/bin/hf download HiDream-ai/HiDream-O1-Image --revision $HD_REV --local-dir $W/hf/hidream > $W/hidream_dl.log 2>&1
  $W/venv_img/bin/python $HERE/patch_hidream.py; say KEYFRAMES_READY
}
setup_ltx() { bash $R/clean_box/setup_clean_box.sh; say LTX_READY; }

blender() {
  case $1 in atp) N=192; set -- atp atp_synthase.py $W/pdb;; gearbox) N=120; set -- gearbox gearbox.py;; *) say "unknown film $1"; exit 1;; esac
  F=$1; P=$2; shift 2; D=$FILMS/$F; mkdir -p $D; cd $R/blender
  for m in preview final; do $W/venv3d/bin/python $P $m "$@" $D > $D/$m.log 2>&1; [ $(ls $D/${m}_*.png | wc -l) = $N ] || { say "STOP: $F $m is missing frames"; exit 1; }; done
  grep -h "^device" $D/final.log || true
  ffmpeg -y -v error -framerate 24 -i $D/final_%04d.png -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -movflags +faststart $FILMS/$F.mp4
  cp $D/final_0001.png $KF/${F}_first.png; cp $D/final_$(printf %04d $N).png $KF/${F}_last.png; say "FILM $F"
}
keyframes() {
  $W/venv_img/bin/python - "$1" <<'P'
import json, subprocess, sys, os
for k in json.load(open(sys.argv[1])):
    out = f"/workspace/v3bundle/kf/{k['file']}"
    if os.path.exists(out): continue
    subprocess.run(["/workspace/venv_img/bin/python", "inference.py", "--model_path", "/workspace/hf/hidream", "--prompt", k["prompt"], "--output_image", out, "--height", str(k.get("h", 1152)), "--width", str(k.get("w", 2048)),
                    "--model_type", "full", "--seed", str(k["seed"])], cwd="/workspace/HiDream-O1-Image", check=True); assert os.path.exists(out)
P
  say "KEYFRAMES $1"
}
ltx() { cp "$1" $W/v3bundle/jobs.json; mkdir -p $W/out; $W/venv/bin/python $R/ltx_batch.py; say "LTX $1"; }

C=$1; shift
case $C in
  setup) for s in $([ "$1" = all ] && echo blender keyframes ltx || echo "$1"); do setup_$s; done;;
  blender|keyframes|ltx) $C "$@";;
  *) sed -n 2,7p "$0"; exit 1;;
esac
