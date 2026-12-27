# The same start picture and text for Wan 2.2 and LTX-2.5, start picture only, two seeds each
cd /workspace; export PATH=/venv/main/bin:$PATH
free() { curl -s -X POST http://127.0.0.1:8188/free -H 'Content-Type: application/json' -d '{"unload_models":true,"free_memory":true}'; sleep 4; }
wan() { cp k/swoop.jpg ComfyUI/input/; curl -s -o /dev/null http://127.0.0.1:8188/ || { (cd ComfyUI; setsid nohup python main.py --port 8188 > ../comfy.log 2>&1 < /dev/null &); until curl -s -o /dev/null http://127.0.0.1:8188/; do sleep 2; done; }; python wan.py wan$1.json; free; }
ltx() { bash clip.sh LTX $1 121 swoop.txt k/swoop.jpg 0 1.0; }
wready() { [ -f WAN_DL ] && [ -f PIC_ENV ]; }; lready() { [ -f LTX_DL ] && [ -f LTX_ENV ]; }
until wready || lready; do sleep 2; done
if wready; then wan 1; until lready; do sleep 2; done; ltx 1; else ltx 1; until wready; do sleep 2; done; wan 1; fi
wan 2; ltx 2; echo ALLDONE
