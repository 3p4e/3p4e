#!/bin/bash
# First run on a new box: every stage once. Starts each job a single time, however often it is called.
cd /workspace; mkdir first_run.lock 2>/dev/null || { echo "already started"; exit; }
F=render/studio_box/workflow.sh
setsid nohup bash -c "$F setup blender && $F blender atp && touch ATP_DONE" > job1.log 2>&1 < /dev/null &
setsid nohup bash -c "while [ ! -x uvtool/bin/uv ]; do sleep 3; done; $F setup keyframes; $F setup ltx" > job2.log 2>&1 < /dev/null &
echo started
