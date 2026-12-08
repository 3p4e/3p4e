#!/bin/bash
# Ming logo keyframes while the title clips are paused, then the 110 logo morph clips (interleaved with the title clips on the same LTX model).
cd /workspace; L=/workspace/logo
until grep -q MING_DL logs/ming.log; do sleep 20; done
T=$(pgrep -f "title_ltx.py /workspace/tb2"); kill -STOP $T
until curl -s 127.0.0.1:8188/queue | grep -q '"queue_running": \[\]'; do sleep 5; done
curl -s -X POST 127.0.0.1:8188/free -H 'Content-Type: application/json' -d '{"unload_models":true,"free_memory":true}'; sleep 5
rm -rf $L/kf; python3 ming_logo.py > $L/ming.log 2>&1
kill -CONT $T
cp logo_jobs.json $L/jobs.json; mkdir -p $L/out; python3 title_ltx.py $L $L/kf $L/out > $L/ltx.log 2>&1; touch $L/DONE
