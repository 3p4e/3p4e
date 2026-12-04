#!/bin/bash
# Music for the 68 films of 4 Dec (11 Dongfeng + 40 branded + 17 sector) on box A: install ACE-Step 1.5 now (CPU/network only,
# renders keep running), wait until box A's last render (CHAIN_NEXT_DONE), stop ComfyUI, download the 4B planning model explicitly,
# start the API, 2 takes per film (Dongfeng first, so the films the owner is waiting for get music first), pack ace_sc.tar.
L(){ echo "$(date +%T) $*" >> /workspace/showcase.log; }
cd /workspace; export PATH=$HOME/.local/bin:$PATH
command -v uv >/dev/null || (curl -LsSf https://astral.sh/uv/install.sh | sh) >/dev/null 2>&1; export PATH=$HOME/.local/bin:$PATH
[ -d ACE-Step-1.5 ] || git clone -q https://github.com/ace-step/ACE-Step-1.5.git
cd ACE-Step-1.5 && uv sync > /workspace/ace_sync.log 2>&1; L ACE_SYNCED $?
until grep -q CHAIN_NEXT_DONE /workspace/showcase.log; do sleep 30; done
for p in $(pgrep -f "[m]ain.py --listen"); do kill $p; done; sleep 8; L COMFY_STOPPED
uv run hf download ACE-Step/acestep-5Hz-lm-4B --local-dir checkpoints/acestep-5Hz-lm-4B > /workspace/ace_dl4b.log 2>&1; L LM4B $?
nohup uv run acestep-api > /workspace/ace_api.log 2>&1 &
for i in $(seq 1 120); do curl -sf -m 5 http://127.0.0.1:8001/v1/models >/dev/null && break; sleep 10; done; L ACE_API_UP
cp /workspace/showcase/moods_showcase.py /workspace/showcase/ace_showcase.py /workspace/
python3 /workspace/ace_showcase.py $(cat /workspace/music_films.txt) > /workspace/ace_sc.log 2>&1
cd /workspace && tar cf ace_sc.tar ace_sc ace_sc.log; L ACE_DONE $(ls ace_sc/*.wav | wc -l)
