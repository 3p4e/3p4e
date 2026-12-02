#!/bin/bash
# Music beds for the showcase films on the render box after the last render (1 Dec). Extends the self-destroy by 70 min from now.
L(){ echo "$(date +%T) $*" >> /workspace/showcase.log; }
until grep -q REROLL4_DONE /workspace/showcase.log; do sleep 20; done
# replace the watchdog: same destroy call, new deadline (now + 70 min); DRAINED still destroys at once
for p in $(pgrep -f "[w]atchdog.sh"); do kill $p; done   # the onstart watchdog runs as /workspace/watchdog.sh
END=$(( $(date +%s) + 70*60 ))
nohup bash -c "while true; do if [ -f /workspace/DRAINED ] || [ \$(date +%s) -gt $END ]; then read CID CK < /workspace/.vk; echo \"\$(date +%T) self-destroy\" >> /workspace/stop.log; curl -s -X DELETE -H \"Authorization: Bearer \$CK\" \"https://console.vast.ai/api/v0/instances/\$CID/\" >> /workspace/stop.log; exit 0; fi; sleep 60; done" > /dev/null 2>&1 &
L WATCHDOG_EXTENDED $(date -d @$END +%T)
for p in $(pgrep -f "[m]ain.py --listen"); do kill $p; done; sleep 5; L COMFY_STOPPED
cd /workspace; export PATH=$HOME/.local/bin:$PATH
command -v uv >/dev/null || (curl -LsSf https://astral.sh/uv/install.sh | sh) >/dev/null 2>&1
[ -d ACE-Step-1.5 ] || git clone -q https://github.com/ace-step/ACE-Step-1.5.git
cd ACE-Step-1.5 && uv sync > /workspace/ace_sync.log 2>&1; L ACE_SYNCED $?
nohup uv run acestep-api > /workspace/ace_api.log 2>&1 &
cp /workspace/showcase/moods_showcase.py /workspace/showcase/ace_showcase.py /workspace/
python3 /workspace/ace_showcase.py > /workspace/ace_sc.log 2>&1
cd /workspace && tar cf ace_sc.tar ace_sc ace_sc.log; L ACE_DONE $(ls ace_sc/*.wav 2>/dev/null | wc -l)
