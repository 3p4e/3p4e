#!/bin/bash
# Exact-object test on one 48 GB box. Copy render/ to /workspace/render, then: bash go.sh   (starts every job once; progress in /workspace/go.log)
cd /workspace; mkdir go.lock 2>/dev/null || { echo "already started"; exit; }
export PATH=/venv/main/bin:$PATH; R=/workspace/render; X=$R/studio_box/exact_test; F=$R/studio_box/workflow.sh; B=$R/blender; P=/workspace/venv3d/bin/python; G=/workspace/guides; I=/workspace/ComfyUI/input; mkdir -p $G pack
cat > a.sh <<A                                      # Blender guides, keyframes
set -e; bash $F setup blender; cd $B; mkdir -p $G/gear $G/atp $G/kf; $P passes.py $G/kf id 1 1 >/dev/null
for m in id normal depth clay; do $P passes.py $G/gear \$m > $G/gear_\$m.log 2>&1; done
for m in id depth clay; do $P atp_synthase.py \$m /workspace/pdb $G/atp 1 121 > $G/atp_\$m.log 2>&1; done
for f in 1 121; do $P gearbox.py final $G/kf \$f \$f; mv $G/kf/final_\$(printf %04d \$f).png $G/kf/gear_\$f.png; $P atp_synthase.py final /workspace/pdb $G/kf \$f \$f; mv $G/kf/final_\$(printf %04d \$f).png $G/kf/atp_\$f.png; done > $G/kf.log 2>&1
touch /workspace/A_DONE
A
cat > b.sh <<A                                      # models
while [ ! -x uvtool/bin/uv ]; do sleep 2; done; bash $F setup ltx || exit 1
while read -r sha path url; do case "\$sha" in ''|\#*) continue;; esac; f=/workspace/ComfyUI/models/\$path; for t in 1 2 3 4; do aria2c -q -c -x 16 -s 16 -k 20M --file-allocation=none -d "\$(dirname \$f)" -o "\$(basename \$f)" "https://huggingface.co/\$url" && break; sleep 5; done
echo "\$sha  \$f" | sha256sum -c || { echo "STOP: wrong checksum \$path"; exit 1; }; done < $X/models.lock
touch /workspace/B_DONE; bash $F setup keyframes; touch /workspace/C_DONE
A
cat > c.sh <<A                                      # clips, backgrounds, finished films
while [ ! -f A_DONE ] || [ ! -f B_DONE ]; do sleep 3; pgrep -f "a.sh|b.sh" >/dev/null || { [ -f A_DONE ] && [ -f B_DONE ] || { echo "STOP: setup failed"; exit 1; }; }; done
cd $G; for s in gear atp; do for k in "1 first" "121 last"; do set -- \$k; ffmpeg -y -v error -i kf/\${s}_\$1.png -vf crop=1280:704 $I/\${s}_\$2.png; done; ffmpeg -y -v error -framerate 24 -i \$s/clay/%04d.png -c:v libx264 -crf 8 -pix_fmt yuv420p $I/\${s}_clay.mp4; done
/workspace/venv/bin/python - <<'Y'
import sys; sys.path.insert(0, "$B"); import shutil, os
import numpy as np
from PIL import Image
G, I = "$G", "$I"; sys.argv = ["x"]
def edge(d):                                       # same rule as passes.py edges, without OpenCV
    os.makedirs(f"{G}/{d}/edges", exist_ok=True)
    for f in range(1, 122):
        e = np.zeros((704, 1280), bool)
        for m, th in (("normal", .22), ("id", .10), ("depth", .05)):
            a = np.asarray(Image.open(f"{G}/{d}/{m}/{f:04d}.png").convert("RGB")).astype("f") / 255; e |= np.maximum(np.abs(np.diff(a, axis=1, prepend=a[:, :1])).max(2), np.abs(np.diff(a, axis=0, prepend=a[:1])).max(2)) > th
        Image.fromarray((e * 255).astype("uint8")).convert("RGB").save(f"{G}/{d}/edges/{f:04d}.png")
edge("gear")
for s, m in (("gear", "edges"), ("atp", "depth")):
    os.makedirs(f"{G}/{s}/wan", exist_ok=True)
    for k in range(81): shutil.copy(f"{G}/{s}/{m}/{int(k * 1.5 + .5) + 1:04d}.png" if 0 < k < 80 else f"{I}/{s}_{'first' if k == 0 else 'last'}.png", f"{G}/{s}/wan/{k:04d}.png")
os.makedirs(f"{G}/mask", exist_ok=True)
for k in range(81): Image.new("RGB", (1280, 704), (255,) * 3 if 0 < k < 80 else (0,) * 3).save(f"{G}/mask/{k:04d}.png")
Y
for s in gear atp; do ffmpeg -y -v error -framerate 16 -i \$s/wan/%04d.png -vf format=rgb24,format=yuv420p -c:v libx264 -crf 8 $I/\${s}_wan.mp4; done; ffmpeg -y -v error -framerate 16 -i mask/%04d.png -c:v libx264 -crf 8 -pix_fmt yuv420p $I/wan_mask.mp4
cd /workspace; echo "INPUTS READY \$(date +%T)"; python3 $X/run.py check; python3 $X/run.py || { echo "STOP: run.py"; exit 1; }
touch CLIPS_DONE; kill \$(cat comfy.pid); while [ ! -f C_DONE ]; do sleep 3; done; bash $F keyframes $X/plates.json; K=/workspace/v3bundle/kf; cd $B
for w in a b; do $P passes.py $G/gear_\$w "wall=\$K/wall_\$w.png" > $G/wall_\$w.log 2>&1; ffmpeg -y -v error -framerate 24 -i $G/gear_\$w/wall/%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p /workspace/out/gear_T3_\$w.mp4
mkdir -p $G/atp_\$w; $P atp_synthase.py plate /workspace/pdb $G/atp_\$w 1 121 \$K/cell_\$w.png > $G/plate_\$w.log 2>&1; ffmpeg -y -v error -framerate 24 -i $G/atp_\$w/plate_%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p /workspace/out/atp_T3_\$w.mp4; done
cd /workspace; nvidia-smi > pack/gpu.txt; cp BUILD_RECORD.json go.log pack/; cp v3bundle/kf/{wall,cell}_*.png $I/*_first.png $I/*_last.png pack/; tar czf pack.tgz pack; echo "ALL_DONE \$(date +%T)"; touch ALL_DONE
A
for j in a b c; do setsid nohup bash $j.sh > $j.log 2>&1 < /dev/null & done; ln -sf /workspace/c.log go.log; echo started
