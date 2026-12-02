#!/bin/bash
# Animate generation only (preprocessing already done in /workspace/wt/pp24, pp13); clean venv, 48 GB offload mode
export PATH=/workspace/wv/bin:$PATH; L(){ echo "$(date +%T) $*" >> /workspace/wt.log; }; W=/workspace/wt; M=/workspace/Wan2.2-Animate-14B
cd /workspace/Wan2.2
for n in 24 13; do
  python generate.py --task animate-14B --ckpt_dir $M/ --src_root_path $W/pp$n/ --refert_num 1 --replace_flag --use_relighting_lora \
    --offload_model True --convert_model_dtype --t5_cpu --save_file $W/out/replace_$n.mp4 > $W/gen$n.log 2>&1 \
    && L GEN_OK $n || { L GEN_FAIL $n; tail -8 $W/gen$n.log >> /workspace/wt.log; }
  cd /workspace && tar cf wt_r$n.tar wt/out wt/gen$n.log wt/pp$n 2>/dev/null; cd /workspace/Wan2.2
done
[ -f $W/out/replace_13.mp4 ] && ffmpeg -v error -y -i $W/out/replace_13.mp4 -an -vf "setpts=PTS/1.95,fps=24" -c:v libx264 -crf 16 -pix_fmt yuv420p $W/out/replace_13_realspeed.mp4
cd /workspace && tar cf wt_a3.tar wt/out wt/*.log 2>/dev/null; L A3_DONE
