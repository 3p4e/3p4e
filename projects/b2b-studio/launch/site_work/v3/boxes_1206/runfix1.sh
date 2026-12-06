#!/bin/bash
# 6 Dec: re-roll the two background worlds whose keyframe lost the BD mark (gold, origami), 2 seeds each, queued into the running ComfyUI.
cd /workspace; export PATH=/venv/main/bin:$PATH
python3 tec_seed.py ori_fix.json ice > ice/fix1.log 2>&1; touch ice/FIX1_DONE
