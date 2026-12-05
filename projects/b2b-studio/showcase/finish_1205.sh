#!/bin/bash
# 5 Dec finish on the showcase box: re-roll sec_whisky_s1_v (seed +7919), then ACE-Step music (2 takes) for the 6 sector films.
L(){ echo "$(date +%T) $*" >> /workspace/showcase.log; }
export PATH=/venv/main/bin:$HOME/.local/bin:$PATH; cd /workspace/showcase
python3 - <<'P'
import json; fn = "films/sec_whisky/jobs.json"; J = json.load(open(fn))
for j in J["jobs"]:
    if j["id"] == "sec_whisky_s1_v": j["seed"] += 7919
json.dump(J, open(fn, "w"), indent=1)
P
mkdir -p out/_rej; mv out/sec_whisky/sec_whisky_s1_v.mp4 out/_rej/sec_whisky_s1_v_r0.mp4 2>/dev/null
python3 ltx_showcase.py films/sec_whisky kf/sec_whisky out/sec_whisky --only sec_whisky_s1_v >> /workspace/showcase_render.log 2>&1; L REROLL_DONE $(ls out/sec_whisky | wc -l)
for p in $(pgrep -f "[m]ain.py --listen"); do kill $p; done; sleep 8; L COMFY_STOPPED
cd /workspace
command -v uv >/dev/null || (curl -LsSf https://astral.sh/uv/install.sh | sh) >/dev/null 2>&1; export PATH=$HOME/.local/bin:$PATH
[ -d ACE-Step-1.5 ] || git clone -q https://github.com/ace-step/ACE-Step-1.5.git
cd ACE-Step-1.5 && uv sync > /workspace/ace_sync.log 2>&1; L ACE_SYNCED $?
uv run hf download ACE-Step/acestep-5Hz-lm-4B --local-dir checkpoints/acestep-5Hz-lm-4B > /workspace/ace_dl4b.log 2>&1; L LM4B $?
nohup uv run acestep-api > /workspace/ace_api.log 2>&1 &
for i in $(seq 1 120); do curl -sf -m 5 http://127.0.0.1:8001/v1/models >/dev/null && break; sleep 10; done; L ACE_API_UP
cp /workspace/showcase/moods_showcase.py /workspace/showcase/ace_showcase.py /workspace/
python3 /workspace/ace_showcase.py sec_yacht sec_whisky sec_evcharge sec_hotel sec_perfume sec_insurance > /workspace/ace_sc.log 2>&1
L ACE_DONE $(ls /workspace/ace_sc/sec_*.wav 2>/dev/null | wc -l)
