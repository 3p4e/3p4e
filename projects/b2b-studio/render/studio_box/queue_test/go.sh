#!/bin/bash
# Fresh 48 GB box -> the queue in queue_test/run.py. render/ in /workspace/render, inputs in /workspace/qt, then: bash go.sh   (each job once; log: /workspace/go.log)
# The dragon starts when its four layout pictures are in qt/ (send kale_288_layout.png last) and waits for two looks by eye (run.py choose 0=SEED, then 96=, 192=, 288=); everything else runs in the meantime. Wan 2.2 only if the file qt/wan exists (about 45 GB more to download).
cd ${WORK:=/workspace}; export WORK; mkdir queue.lock 2>/dev/null || { echo "already started"; exit; }; export PATH=/venv/main/bin:$PATH; R=$WORK/render/studio_box; X=$R/queue_test
for f in render/ltx_batch.py render/clean_box/setup_clean_box.sh render/clean_box/models.lock render/studio_box/workflow.sh render/studio_box/exact_test/models.lock render/studio_box/exact_test/models_portal.lock render/studio_box/exact_test/models_addons.lock render/studio_box/queue_test/run.py; do [ -f $f ] || { echo "STOP: $f is missing in the kit"; rmdir queue.lock; exit 1; }; done
cat > q.sh <<A
IN=ComfyUI/input; Q="python3 $X/run.py"
while [ ! -f TOOLS_OK ]; do sleep 2; done
[ -f qt/addons.txt ] && while read -r f url; do aria2c -q -x 16 -s 16 --file-allocation=none -d addons -o "\$f" "\$url"; (cd addons && grep "loras/\$f " $R/exact_test/models_addons.lock | sed 's, loras/,  ,' | cut -d' ' -f1-3 | sha256sum -c) || rm -f "addons/\$f"; done < qt/addons.txt; rm -f qt/addons.txt
[ -n "\$REHEARSE" ] || bash $R/workflow.sh setup ltx || { echo "STOP: setup"; exit 1; }
PAT='layout-to-render-1|qwen_image_edit_2511_fp8|qwen_2.5_vl|qwen_image_vae'; [ -f qt/wan ] && PAT="\$PAT|wan|umt5"
[ -n "\$REHEARSE" ] || grep -hv '^#' $R/exact_test/models.lock $R/exact_test/models_portal.lock | grep -E "\$PAT" | while read -r sha path url; do f=ComfyUI/models/\$path
for t in 1 2 3 4; do aria2c -q -c -x 16 -s 16 -k 20M --file-allocation=none -d "\$(dirname \$f)" -o "\$(basename \$f)" "https://huggingface.co/\$url" && break; sleep 5; done; echo "\$sha  \$f" | sha256sum -c || exit 1; done || { echo "STOP: model checksum"; exit 1; }
mv addons/*.safetensors ComfyUI/models/loras/ 2>/dev/null; cp qt/in/* \$IN/; echo "READY \$(date +%T)"; \$Q check || { echo "STOP: graphs"; exit 1; }
four() { for f in 0 96 192 288; do [ -f \$IN/kale_\$f.png ] || return 1; done; }
dragon() { # does the next dragon step if its pictures are chosen
  if [ ! -f P1 ] && [ -f qt/kale_288_layout.png ]; then \$Q pictures; touch P1; echo "PICTURES1_DONE \$(date +%T)"; fi
  if [ ! -f P2 ] && [ -f \$IN/kale_0.png ]; then \$Q pictures; touch P2; echo "PICTURES2_DONE \$(date +%T)"; fi
  if [ ! -f K1 ] && four; then \$Q clips K_ KA_ KL_; touch K1; echo "DRAGON_DONE \$(date +%T)"; fi; }
for g in "S_ T_" X_ F_ P_ Z_ L_ O_ XW_; do dragon; \$Q clips \$g; done
while [ ! -f K1 ] && [ ! -f TIMEUP ] && [ ! -f SKIP_DRAGON ]; do dragon; sleep 5; done
\$Q sheets; nvidia-smi > qt/gpu.txt 2>&1; cp BUILD_RECORD.json go.log qt/ 2>/dev/null; tar czf qt_pack.tgz qt; echo "ALL_DONE \$(date +%T)"; touch ALL_DONE
A
setsid nohup bash q.sh > go.log 2>&1 < /dev/null & echo started
