#!/bin/bash
# rerun part A (Animate replace) after the FLF test frees the GPU; same steps as wan_test.sh part A, clean venv
export PATH=/workspace/wv/bin:$PATH; L(){ echo "$(date +%T) $*" >> /workspace/wt.log; }
pip install -q -c /tmp/c.txt moviepy hydra-core omegaconf onnxruntime-gpu pandas >> /workspace/venv.log 2>&1
cd /workspace/Wan2.2 && python wan/modules/animate/preprocess/preprocess_data.py --help > /dev/null 2>> /workspace/wt/pp_help.err && L PP_IMPORT_OK || { L PP_IMPORT_FAIL; tail -3 /workspace/wt/pp_help.err >> /workspace/wt.log; exit 1; }
until grep -q "FLF_OK\|FLF_FAIL" /workspace/wt.log; do sleep 20; done
W=/workspace/wt; M=/workspace/Wan2.2-Animate-14B
for s in 24:az24 13:az10; do n=${s%%:*}; r=${s##*:}
  python wan/modules/animate/preprocess/preprocess_data.py --ckpt_path $M/process_checkpoint --video_path $W/in/k$n.mp4 \
    --refer_path $W/in/$r.png --save_path $W/pp$n --resolution_area 1280 720 --iterations 3 --k 7 --w_len 1 --h_len 1 --replace_flag > $W/pp$n.log 2>&1 \
    && L PP_OK $n || { L PP_FAIL $n; tail -5 $W/pp$n.log >> /workspace/wt.log; continue; }
  python generate.py --task animate-14B --ckpt_dir $M/ --src_root_path $W/pp$n/ --refert_num 1 --replace_flag --use_relighting_lora \
    --offload_model True --convert_model_dtype --t5_cpu --save_file $W/out/replace_$n.mp4 > $W/gen$n.log 2>&1 \
    && L GEN_OK $n || { L GEN_FAIL $n; tail -8 $W/gen$n.log >> /workspace/wt.log; }
done
[ -f $W/out/replace_13.mp4 ] && ffmpeg -v error -y -i $W/out/replace_13.mp4 -an -vf "setpts=PTS/1.95,fps=24" -c:v libx264 -crf 16 -pix_fmt yuv420p $W/out/replace_13_realspeed.mp4
cd /workspace && tar cf wt_a2.tar wt/out wt/*.log 2>/dev/null; L A2_DONE
