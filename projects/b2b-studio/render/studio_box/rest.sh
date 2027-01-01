#!/bin/bash
# After first_run.sh: remaining stages in order, then one small package with checksums. Runs once.
cd /workspace; mkdir rest.lock 2>/dev/null || { echo "already queued"; exit; }
cat > rest_run.sh <<'R'
F=render/studio_box/workflow.sh
while pgrep -f "workflow.sh (setup|blender)" >/dev/null; do sleep 5; done
$F blender gearbox
$F keyframes render/studio_box/jobs/test_keyframes.json
$F ltx render/studio_box/jobs/ab_blender_vs_ltx.json
sed -i 's/"ab_atp"/"ab_repeat"/' v3bundle/jobs.json; bash render/clean_box/repeat_test.sh ab_repeat || true
mkdir -p pack; cp out3d/*.mp4 out/*.mp4 v3bundle/kf/*.png workflow.log hidream_commit.txt BUILD_RECORD.json repeat_*/*.json pack/ 2>/dev/null
nvidia-smi > pack/gpu.txt; venv_img/bin/pip freeze > pack/venv_img.txt; venv3d/bin/python -m pip freeze > pack/venv3d.txt 2>/dev/null || uvtool/bin/uv pip freeze --python venv3d/bin/python > pack/venv3d.txt
tar czf pack.tgz pack; sha256sum pack.tgz > pack.sha; date +%T > ALL_DONE
R
setsid nohup bash rest_run.sh > job3.log 2>&1 < /dev/null &
echo queued
