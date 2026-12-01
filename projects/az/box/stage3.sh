#!/bin/bash
# relay: stage draft 3 on box fvA once the copies land
cd /opt/abra-v3; F=./fvA.sh
./ppush.sh $F az_assets/d2_inputs.tgz /workspace/d2_inputs.tgz 8 >> ppush.log
grep -q "PUSH_OK /workspace/d2_inputs.tgz" ppush.log || { echo "$(date +%T) INPUTS_FAIL"; exit 1; }
./ppush.sh $F d3b.tgz /workspace/d3b.tgz 2 | tee -a ppush.log | grep -q PUSH_OK || { echo "$(date +%T) D3B_FAIL"; exit 1; }
$F 'cd /workspace && tar xzf d2_inputs.tgz && mkdir -p d3b && tar xzf d3b.tgz -C d3b && cp d3b/clay/* clay/ && cp d3b/light_pass.py d3b/draft3.sh /workspace/ && mkdir -p soul && cp d3b/soul/*.png soul/ && chmod +x draft3.sh && ls clay/ref | wc -l && ls clay/shots.json p1.m4a p2.m4a edit_mt.py kf_edit.py clay/kf_edit.py 2>&1; touch INPUTS_OK; (setsid nohup /workspace/draft3.sh > /workspace/draft3_run.log 2>&1 < /dev/null &); echo D3_STARTED' 2>/dev/null
./ppush.sh $F az_lora/az_lora_v8_step03000.safetensors /workspace/azlora/az_lora_v8_step03000.safetensors 8 >> ppush.log
grep -q "PUSH_OK /workspace/azlora/az_lora_v8_step03000" ppush.log && $F 'touch /workspace/LORA_OK; echo LORA_OK' 2>/dev/null || echo "$(date +%T) LORA_FAIL"
