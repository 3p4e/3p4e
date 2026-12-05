#!/bin/bash
cd /workspace/bake
/workspace/venv_img/bin/python /workspace/bake/patch_hidream.py >> /workspace/logs/kf.log 2>&1
/workspace/venv_img/bin/python kf_hm.py hidream >> /workspace/logs/kf.log 2>&1
/workspace/venv_img/bin/python kf_hm.py ming >> /workspace/logs/kf.log 2>&1
