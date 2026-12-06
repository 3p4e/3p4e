#!/bin/bash
# Waits for the sector renders (ASSETS_PACKED), then tests O1 with official references on 4 car keyframes:
# REFMODE=edit (one photo = instruction edit) vs REFMODE=dup (one photo sent twice = subject personalization), plus Foton (2 photos).
L(){ echo "$(date +%T) $*" >> /workspace/showcase.log; }
until grep -q ASSETS_PACKED /workspace/showcase.log; do sleep 30; done
pkill -f "main.py --listen" ; sleep 10   # free the GPU from ComfyUI (LTX weights) before O1
cd /workspace/carkf; L CARKF_TEST_START
T="dongfeng_a_s2_h.png dongfeng_g_s3_h.png dongfeng_k_s2_v.png"
REFMODE=edit /venv/main/bin/python kf_o1ref.py spec_dongfeng.json /workspace/carkf/test_edit $T >> /workspace/carkf.log 2>&1
REFMODE=dup  /venv/main/bin/python kf_o1ref.py spec_dongfeng.json /workspace/carkf/test_dup $T >> /workspace/carkf.log 2>&1
/venv/main/bin/python kf_o1ref.py spec_foton.json /workspace/carkf/test_foton fv01_probij_s1.png fv09_raboten_den_s1.png fv11_pelisterski_oci_s1.png >> /workspace/carkf.log 2>&1
L CARKF_TEST_DONE
