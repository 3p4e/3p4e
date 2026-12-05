#!/bin/bash
# video bake-off chain: LTX-2.5 dev bf16 (ComfyUI) -> free VRAM -> Kandinsky 6.0 Pro (+SR) -> SeedVR2 7B on the LTX new-keyframe clips
export PATH=/venv/main/bin:$PATH; cd /workspace/bake; L=/workspace/logs/vid.log
python3 mkjobs.py /workspace/bake/picks.json >> $L 2>&1
python3 ltx_bake.py /workspace/bake/jobs_ltx.json >> $L 2>&1
curl -s -X POST -H "Content-Type: application/json" -d '{"unload_models": true, "free_memory": true}' http://127.0.0.1:8188/free >> $L; sleep 10
/workspace/venv_kand/bin/python kand_bake.py /workspace/bake/jobs_kand.json --h 720 --w 1280 --sr >> $L 2>&1
cd /workspace/ComfyUI/custom_nodes/seedvr2_videoupscaler
for s in sec_yacht_s1_h sec_perfume_s1_h sec_evcharge_s2_h; do
  i=/workspace/bake/vid/ltxmax_newkf_$s.mp4; o=/workspace/bake/vid/ltxmax_newkf_${s}_seedvr2.mp4
  [ -f $i ] && [ ! -f $o ] && { t0=$(date +%s); python3 inference_cli.py $i --output $o --model_dir /workspace/hf/seedvr2 --dit_model seedvr2_ema_7b_fp16.safetensors \
     --resolution 1440 --batch_size 21 --temporal_overlap 3 --video_backend ffmpeg --vae_decode_tiled >> /workspace/logs/seedvr2.log 2>&1;
     echo "$(date +%T) SEEDVR2 $s $? $(( $(date +%s) - t0 ))s $(stat -c %s $o 2>/dev/null)" >> $L; }
done
echo "$(date +%T) VID_ALL_DONE" >> $L
