#!/bin/bash
# Three-films batch (2 Dec): restart ComfyUI (3 h+ of LTX breaks its host buffer), regenerate the rejected keyframes, then render the 14
# films, the ones whose keyframes all passed first. Outputs are counted per film. Run from a script file (never pkill a pattern on the
# command line that contains it).
export PATH=/venv/main/bin:$PATH; S=/workspace/showcase; cd $S; L(){ echo "$(date +%T) $*" >> /workspace/showcase.log; }
for p in $(pgrep -f "[m]ain.py --listen"); do kill $p; done; sleep 8
(cd /workspace/ComfyUI && nohup python3 main.py --listen 127.0.0.1 --port 8188 > /workspace/comfy3.log 2>&1 &)
for i in $(seq 1 60); do curl -sf -m 5 http://127.0.0.1:8188/system_stats >/dev/null && break; sleep 3; done; L COMFY_RESTARTED
python3 kf_fix3.py films >> /workspace/showcase_kf3.log 2>&1
mkdir -p kf/_rej; for x in eldrive_c/eldrive_c_s3_v quick_b/quick_b_s1_h quick_b/quick_b_s3_h quick_b/quick_b_s3_v quick_c/quick_c_s1_h quick_c/quick_c_s1_v riviera_c/riviera_c_s4_h riviera_c/riviera_c_s4_v swissarabian_b/swissarabian_b_s2_h swissarabian_b/swissarabian_b_s2_v; do mv kf/$x.png kf/_rej/ 2>/dev/null; done
for f in eldrive_c quick_b quick_c riviera_c swissarabian_b; do python3 kf_showcase.py films/$f kf/$f refs/$f >> /workspace/showcase_kf3.log 2>&1; done
tar cf /workspace/kf3fix.tar kf/eldrive_c/eldrive_c_s3_v.png kf/quick_b/quick_b_s1_h.png kf/quick_b/quick_b_s3_h.png kf/quick_b/quick_b_s3_v.png kf/quick_c/quick_c_s1_h.png kf/quick_c/quick_c_s1_v.png kf/riviera_c/riviera_c_s4_h.png kf/riviera_c/riviera_c_s4_v.png kf/swissarabian_b/swissarabian_b_s2_h.png kf/swissarabian_b/swissarabian_b_s2_v.png; L KF3_FIXED
for f in clonakilty_b clonakilty_c dyness_b dyness_c eldrive_b riviera_b smokva_b smokva_c swissarabian_c; do mkdir -p out/$f
  python3 ltx_showcase.py films/$f kf/$f out/$f >> /workspace/showcase_render.log 2>&1; L RENDER3_DONE $f $(ls out/$f/*.mp4 2>/dev/null | wc -l); done
[ -f $S/HOLD3 ] && { L HOLD3_WAIT; while [ -f $S/HOLD3 ]; do sleep 30; done; }      # touch HOLD3 to review the fixed keyframes first
for f in eldrive_c quick_b quick_c riviera_c swissarabian_b; do mkdir -p out/$f
  python3 ltx_showcase.py films/$f kf/$f out/$f >> /workspace/showcase_render.log 2>&1; L RENDER3_DONE $f $(ls out/$f/*.mp4 2>/dev/null | wc -l); done
L RENDER3_ALL_DONE
