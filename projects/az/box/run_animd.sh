#!/bin/bash
# AZ run: inputs from private Higgsfield result URLs -> official Wan2.2 preprocessing (replace) -> diffusers WanAnimatePipeline.
# Starts only after ENV_VERIFIED and both downloads. Shot 24 first (close-up face test), then 13. Bundles each result for the relay.
export PATH=/workspace/wv/bin:$PATH; L(){ echo "$(date +%T) $*" >> /workspace/wt.log; }
B=https://d8j0ntlcm91z4.cloudfront.net/user_3ICRWrtvpPxtZ4ZVzLAhLo7LK8T; W=/workspace/wt; mkdir -p $W/in $W/out; cd $W/in
get(){ [ -s $1 ] || curl -sf -o $1 "$B/$2" || L "GET_FAIL $1"; }
get k24.mp4  hf_20261201_133557_f62d4962-647d-4f96-8c30-5e862a01add7.mp4
get k13.mp4  hf_20261201_133557_8d470747-fe80-444f-af19-60dc4c0ac86b.mp4
get az24.png hf_20261201_093215_28b45d6f-e35e-41b0-90a0-e34f480f0886.png
get az10.png hf_20261201_092802_04274fb2-592a-4c8f-986c-faf70d93e15c.png
L INPUTS $(ls | tr '\n' ' ')
until grep -q "ENV_VERIFIED\|ENV_CHECK_FAIL" /workspace/venv.log 2>/dev/null && [ -f /workspace/PP_DL_DONE ]; do sleep 20; done
grep -q ENV_VERIFIED /workspace/venv.log || { L ENV_NOT_VERIFIED; exit 1; }
cd /workspace/Wan2.2; M=/workspace/Wan2.2-Animate-14B
for s in 24:az24 13:az10; do n=${s%%:*}; r=${s##*:}
  python wan/modules/animate/preprocess/preprocess_data.py --ckpt_path $M/process_checkpoint --video_path $W/in/k$n.mp4 \
    --refer_path $W/in/$r.png --save_path $W/pp$n --resolution_area 1280 720 --iterations 3 --k 7 --w_len 1 --h_len 1 --replace_flag > $W/pp$n.log 2>&1 \
    && L PP_OK $n || { L PP_FAIL $n; tail -4 $W/pp$n.log >> /workspace/wt.log; }
done
until [ -f /workspace/DL_DONE ]; do sleep 20; done; L MODEL_READY
for n in 24 13; do
  [ -f $W/pp$n/src_pose.mp4 ] || continue
  python /workspace/animd.py $n > $W/gen$n.log 2>&1 && L GEN_OK $n || { L GEN_FAIL $n; grep -a "Error" $W/gen$n.log | tail -3 >> /workspace/wt.log; }
  cd /workspace && tar cf wt_r$n.tar wt/out wt/gen$n.log 2>/dev/null; cd /workspace/Wan2.2
done
[ -f $W/out/replace_13.mp4 ] && ffmpeg -v error -y -i $W/out/replace_13.mp4 -an -vf "setpts=PTS/1.95" -c:v libx264 -crf 16 -pix_fmt yuv420p $W/out/replace_13_realspeed.mp4
cd /workspace && tar cf wt_all.tar wt/out wt/*.log 2>/dev/null; L ALL_DONE
