#!/bin/bash
# Fresh 48 GB box -> tests A, D (and E, F) run by themselves; B and C wait until their start pictures are chosen by eye. render/ in /workspace/render, inputs in /workspace/gt, then: bash go.sh   (each job once; log: /workspace/go.log)
cd /workspace; mkdir guide.lock 2>/dev/null || { echo "already started"; exit; }; export PATH=/venv/main/bin:$PATH; R=/workspace/render/studio_box; X=$R/guide_test
cat > g.sh <<A
while [ ! -f TOOLS_OK ]; do sleep 2; done
# optional gated add-ons first (their links live one hour): gt/addons.txt = "file link" lines made outside the box, so no account key comes here
[ -f gt/addons.txt ] && while read -r f url; do aria2c -q -x 16 -s 16 --file-allocation=none -d addons -o "\$f" "\$url"; (cd addons && grep "loras/\$f " $R/exact_test/models_addons.lock | sed 's, loras/,  ,' | cut -d' ' -f1-3 | sha256sum -c) || rm -f "addons/\$f"; done < gt/addons.txt; rm -f gt/addons.txt
bash $R/workflow.sh setup ltx || { echo "STOP: setup"; exit 1; }
cat $R/exact_test/models.lock $R/exact_test/models_portal.lock | grep -E 'layout-to-render-1|qwen_image_edit_2511_fp8|qwen_2.5_vl|qwen_image_vae|Edit-2511-Lightning' | while read -r sha path url; do f=ComfyUI/models/\$path
for t in 1 2 3 4; do aria2c -q -c -x 16 -s 16 -k 20M --file-allocation=none -d "\$(dirname \$f)" -o "\$(basename \$f)" "https://huggingface.co/\$url" && break; sleep 5; done; echo "\$sha  \$f" | sha256sum -c || exit 1; done || { echo "STOP: model checksum"; exit 1; }
mv addons/*.safetensors ComfyUI/models/loras/ 2>/dev/null; cp gt/*_first.png gt/p0?_*.mp4 ComfyUI/input/; echo "READY \$(date +%T)"; python3 $X/run.py check || { echo "STOP: graphs"; exit 1; }
python3 $X/run.py pictures; echo "PICTURES_DONE \$(date +%T)"; touch PICTURES_DONE; python3 $X/run.py clips A_ D_ S_ E_ F_; while [ ! -f ComfyUI/input/stop_A.png ] || [ ! -f ComfyUI/input/stop_B.png ] || [ ! -f ComfyUI/input/stop_N.png ]; do sleep 5; done
python3 $X/run.py clips B_ C_; python3 $X/run.py sheets; nvidia-smi > gt/gpu.txt; cp BUILD_RECORD.json go.log gt/; tar czf gt_pack.tgz gt; echo "ALL_DONE \$(date +%T)"; touch ALL_DONE
A
setsid nohup bash g.sh > go.log 2>&1 < /dev/null & echo started
