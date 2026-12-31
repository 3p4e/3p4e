cd /workspace; export PATH=/venv/main/bin:$PATH PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True; until [ -f LTX_DL ] && [ -f LTX_ENV ]; do sleep 2; done
(cd ComfyUI; setsid nohup python main.py --port 8188 --cache-lru 40 --disable-api-nodes > ../comfy.log 2>&1 < /dev/null &)
for i in $(seq 90); do curl -s -m 2 localhost:8188/object_info/MAGI2Guider > /dev/null && break; sleep 2; done
python -u magi.py
