#!/bin/bash
# Showcase rerolls after the render review (1 Dec 21:10/22:15). Waits for the main queue, then re-renders only the rejected clips.
S=/workspace/showcase; cd $S; L(){ echo "$(date +%T) $*" >> /workspace/showcase.log; }
until grep -q "RENDER_DONE swissarabian" /workspace/showcase.log; do sleep 30; done; L REROLL_START
cp kf/shipbottle/shipbottle_s1_h.png refs/shipbottle/ship_h.png; cp kf/shipbottle/shipbottle_s1_v.png refs/shipbottle/ship_v.png
/venv/main/bin/python kf_fix.py films >/dev/null
mkdir -p kf/_rej out/_rej
mv kf/shipbottle/shipbottle_s2_h_e.png kf/shipbottle/shipbottle_s2_v_e.png kf/_rej/
/venv/main/bin/python kf_showcase.py films/shipbottle kf/shipbottle refs/shipbottle >> /workspace/showcase_kf.log 2>&1; L REROLL_KF $(ls kf/shipbottle/shipbottle_s2_*_e.png | wc -l)
/venv/main/bin/python - <<'P'
import json
for f, ids, add in (("smokva", ["smokva_s1_v", "smokva_s4_h", "smokva_s4_v"], 700), ("riviera", ["riviera_s2_h_c1"], 700)):
    fn = f"films/{f}/jobs.json"; J = json.load(open(fn))
    for j in J["jobs"]:
        if j["id"] in ids: j["seed"] += add
    json.dump(J, open(fn, "w"), indent=1)
P
for x in shipbottle/shipbottle_s2_h_c1 shipbottle/shipbottle_s2_h_c2 shipbottle/shipbottle_s2_v shipbottle/shipbottle_s3_h_c1 shipbottle/shipbottle_s3_h_c2 shipbottle/shipbottle_s3_v smokva/smokva_s1_v smokva/smokva_s4_h smokva/smokva_s4_v riviera/riviera_s2_h_c1; do
  mv out/$x.mp4 out/_rej/$(basename $x)_r0.mp4 2>/dev/null; done
for f in shipbottle smokva riviera; do /venv/main/bin/python ltx_showcase.py films/$f kf/$f out/$f >> /workspace/showcase_render.log 2>&1; L REROLL_DONE $f; done
L REROLL_ALL_DONE
