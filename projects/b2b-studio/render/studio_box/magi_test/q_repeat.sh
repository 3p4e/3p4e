# Test 3 of docs/KNOWLEDGE_CONSOLIDATION_2027-01-01.md (section 10): does a take repeat, and what do the new text and fewer steps change? Landing 3, seed 1303.
# Tried with stand-ins on 2 Jan 2027, never on a rented box. A rental needs the owner's yes. Before renting:
#  - raise the limit in onstart.sh from 84 to 120 min (UP 116, END 120); start shoot.py with READY_MIN=25 CLIP_MIN=30;
#  - from the repository root: git archive --format=tar.gz -o old.tgz 9a4988b projects/b2b-studio/render/studio_box/magi_test
#  - take the line magi2_refiner out of files.txt (13.5 GB; the small clips do not load it); send this file as q.sh, with old.tgz, setup.sh, files.txt, pack.tgz (the node pack, see setup.sh), today's magi.py, magi_l2.py and magi_more.py,
#    and the start picture as k/f_flare2.jpg (not in the repository, sha256 starts with 291119849303f1ba; without a picture in k/ the box never gets ready). Clips for shoot.py: OLD_1 OLD_2 NEW_50 NEW_40 NEW_30
# Compare OLD_1 with OLD_2 picture by picture (ffmpeg -i X.mp4 -map 0:v -f framemd5 -). The scripts call every one of them L3_540, so each is renamed here.
cd /workspace; export PATH=/venv/main/bin:$PATH PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True; until [ -f LTX_DL ] && [ -f LTX_ENV ]; do sleep 2; done
mkdir -p old; tar xzf old.tgz -C old --strip-components=5
comfy() { [ -n "$C" ] && { kill "$C"; wait "$C"; }; (cd ComfyUI; exec python main.py --port 8188 --cache-lru 40 --disable-api-nodes >> ../comfy.log 2>&1 < /dev/null) & C=$!
 for i in $(seq 90); do curl -s -m 2 localhost:8188/object_info/MAGI2Guider > /dev/null && break; sleep 2; done; }
take() { rm -f clips/L3_540.mp4; STEPS=$3 python -u "$2/magi_more.py" $(( $(cat T0) + 119*60 )) L3   # name, folder of the scripts, steps
 if [ -s clips/L3_540.mp4 ]; then mv clips/L3_540.mp4 "clips/$1.mp4"; echo "OK clips/$1.mp4"; else echo "FAIL clips/$1.mp4"; fi; }
echo "ALLDONE clips/T_1080.mp4"   # the words that today's and the old magi_more.py wait for in q.log
comfy; take OLD_1 old 50
comfy; take OLD_2 old 50          # started fresh: the same job would otherwise come back from ComfyUI's cache
take NEW_50 . 50; take NEW_40 . 40; take NEW_30 . 30
