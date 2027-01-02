cd /workspace; export PATH=/venv/main/bin:$PATH PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True; until [ -f LTX_DL ] && [ -f LTX_ENV ]; do sleep 2; done
(cd ComfyUI; setsid nohup python main.py --port 8188 --cache-lru 40 --disable-api-nodes > ../comfy.log 2>&1 < /dev/null &)
for i in $(seq 90); do curl -s -m 2 localhost:8188/object_info/MAGI2Guider > /dev/null && break; sleep 2; done
# makes turn 1 and landing 1. For other takes write two lines here instead: "TAKES= python -u magi.py" and "python -u magi_more.py $(( $(cat T0) + 83*60 )) L3".
# Both belong in this file: shoot.py fetches only clips that stand in its output, q.log
python -u magi.py
