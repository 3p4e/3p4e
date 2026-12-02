#!/bin/bash
# Wan-Animate replace at 960x540 area (720p OOMs on a 48 GB card even with offload: 45 GB at 1280x720); clean venv
export PATH=/workspace/wv/bin:$PATH PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True; L(){ echo "$(date +%T) $*" >> /workspace/wt.log; }
W=/workspace/wt; M=/workspace/Wan2.2-Animate-14B; cd /workspace/Wan2.2
for s in 24:az24 13:az10; do n=${s%%:*}; r=${s##*:}
  [ -f $W/lo$n/src_pose.mp4 ] || python wan/modules/animate/preprocess/preprocess_data.py --ckpt_path $M/process_checkpoint --video_path $W/in/k$n.mp4 \
    --refer_path $W/in/$r.png --save_path $W/lo$n --resolution_area 960 540 --iterations 3 --k 7 --w_len 1 --h_len 1 --replace_flag > $W/lo_pp$n.log 2>&1 \
    && L LO_PP_OK $n || { L LO_PP_FAIL $n; tail -4 $W/lo_pp$n.log >> /workspace/wt.log; continue; }
  python generate.py --task animate-14B --ckpt_dir $M/ --src_root_path $W/lo$n/ --refert_num 1 --replace_flag --use_relighting_lora \
    --offload_model True --convert_model_dtype --t5_cpu --save_file $W/out/replace_${n}_960.mp4 > $W/lo_gen$n.log 2>&1 \
    && L LO_GEN_OK $n || { L LO_GEN_FAIL $n; grep -a "Error\|error" $W/lo_gen$n.log | tail -3 >> /workspace/wt.log; }
  cd /workspace && tar cf wt_r$n.tar wt/out wt/lo_gen$n.log 2>/dev/null; cd /workspace/Wan2.2
done
[ -f $W/out/replace_13_960.mp4 ] && ffmpeg -v error -y -i $W/out/replace_13_960.mp4 -an -vf "setpts=PTS/1.95,fps=24" -c:v libx264 -crf 16 -pix_fmt yuv420p $W/out/replace_13_960_realspeed.mp4
cd /workspace && tar cf wt_a3.tar wt/out wt/*.log 2>/dev/null; L LO_DONE
