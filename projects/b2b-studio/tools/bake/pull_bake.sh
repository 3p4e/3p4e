#!/bin/bash
cd /opt/abra-v3; D=/opt/bd_masters/bakeoff_20261205
M="ssh -i /opt/abra-v3/bd_deploy_key -o BatchMode=yes -o StrictHostKeyChecking=accept-new -o ConnectTimeout=20 -o ServerAliveInterval=15 root@189.72.149.20"
./fvBD.sh 'cd /workspace && tar cf - bake/kf bake/vid bake/tests.json bake/picks.json bake/jobs_ltx.json bake/jobs_kand.json bake/jobs_mid.json logs' 2>/dev/null | $M "mkdir -p $D && tar xf - -C $D && echo EXTRACTED"
$M "cd $D && find . -name '*.mp4' | wc -l; find . -name '*.png' | wc -l; du -sh ."
./fvBD.sh 'cd /workspace && find bake/vid -name "*.mp4" | wc -l; find bake/kf -name "*.png" | wc -l' 2>/dev/null
./fvBD.sh 'cd /workspace/bake/vid && tar cf - mid_1280_30.mp4 mid_1536_30.mp4 mid_1920_20.mp4 mid_1280_30_seedvr2_1080.mp4' 2>/dev/null > /tmp/bk_mid.tar; ls -la /tmp/bk_mid.tar | awk '{print $5}'
