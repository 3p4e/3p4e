#!/bin/bash
# AZ Wan2.2 test on the box (owner 1 Dec): (A) Wan2.2-Animate-14B "replace": AZ replaces the performer in two Kling clips
# (keeps Kling's motion + blades, AZ's identity from a Seedream still); (B) Wan2.2-I2V-A14B first+last keyframe clips from
# AZ lit-blade keyframes. Inputs are fetched from private Higgsfield result URLs (CDN below), never from a public server.
# Log: /workspace/wt.log ; outputs: /workspace/wt/out/*.mp4 ; bundle /workspace/wt.tar when done.
set -u; L(){ echo "$(date +%T) $*" >> /workspace/wt.log; }
B=https://d8j0ntlcm91z4.cloudfront.net/user_3ICRWrtvpPxtZ4ZVzLAhLo7LK8T
W=/workspace/wt; mkdir -p $W/in $W/out; cd $W/in
get(){ [ -s $1 ] || curl -sf -o $1 "$B/$2" || L "GET_FAIL $1"; }
get k24.mp4  hf_20261201_133557_f62d4962-647d-4f96-8c30-5e862a01add7.mp4      # Kling pro shot 24 (close-up, 4 s)
get k13.mp4  hf_20261201_133557_8d470747-fe80-444f-af19-60dc4c0ac86b.mp4      # Kling pro shot 13 (acrobatic, slowed x1.95)
get az24.png hf_20261201_093215_28b45d6f-e35e-41b0-90a0-e34f480f0886.png      # AZ waist-up still (Seedream face)
get az10.png hf_20261201_092802_04274fb2-592a-4c8f-986c-faf70d93e15c.png      # AZ full-body still (Seedream face)
get f10.png  hf_20261201_131106_ebd8d99f-e5bb-4019-8ede-c46838adefd8.png      # AZ standing, double blade lit
get m13.png  hf_20261201_133501_a268d3c6-9a99-4968-8d74-0c518663b4a3.png      # AZ mid-move, blades lit
get f24.png  hf_20261201_131100_dd58c2dc-c2a1-476a-96f4-4896e04e371b.png      # AZ looking down, staff lit at the hands
get m24.png  hf_20261201_133459_0af00804-7533-4a89-a303-36eef102b49a.png      # AZ close-up, blade behind
L INPUTS $(ls | tr '\n' ' ')
# second download in parallel: Wan2.2-I2V-A14B (diffusers layout) + diffusers for the first+last keyframe test
[ -f /workspace/I2V_DONE ] || pgrep -f "hf download Wan-AI/Wan2.2-I2V" >/dev/null || nohup bash -c 'export HF_HUB_ENABLE_HF_TRANSFER=1; until [ -f /workspace/DL_DONE ]; do sleep 15; done; pip install -q -U diffusers transformers accelerate ftfy imageio imageio-ffmpeg;
  hf download Wan-AI/Wan2.2-I2V-A14B-Diffusers --local-dir /workspace/Wan2.2-I2V-A14B-Diffusers && touch /workspace/I2V_DONE' > /workspace/i2v_dl.log 2>&1 &
until [ -f /workspace/DL_DONE ] && [ -f /workspace/ENV_DONE ]; do sleep 20; done
# SAM-2 (replace-mode masks): Python code only. Its CUDA extension fails to build when pip's torch CUDA (13.2) differs from the
# box toolkit (12.8) and is not needed here (lesson 1 Dec).
python3 -c "import sam2" 2>/dev/null || SAM2_BUILD_CUDA=0 pip install -q --no-build-isolation "git+https://github.com/facebookresearch/sam2.git" >> /workspace/env.log 2>&1
python3 -c "import sam2" && L SAM2_OK || L SAM2_MISSING; L ANIMATE_READY
cd /workspace/Wan2.2; M=/workspace/Wan2.2-Animate-14B
# (A) replace: preprocess (pose + face + mask of the Kling performer), then generate with the relighting LoRA
for s in 24:az24 13:az10; do n=${s%%:*}; r=${s##*:}
  python3 wan/modules/animate/preprocess/preprocess_data.py --ckpt_path $M/process_checkpoint --video_path $W/in/k$n.mp4 \
    --refer_path $W/in/$r.png --save_path $W/pp$n --resolution_area 1280 720 --iterations 3 --k 7 --w_len 1 --h_len 1 --replace_flag >> $W/pp$n.log 2>&1 \
    && L PP_OK $n || { L PP_FAIL $n; tail -5 $W/pp$n.log >> /workspace/wt.log; continue; }
  python3 generate.py --task animate-14B --ckpt_dir $M/ --src_root_path $W/pp$n/ --refert_num 1 --replace_flag --use_relighting_lora \
    --offload_model True --convert_model_dtype --t5_cpu --save_file $W/out/replace_$n.mp4 >> $W/gen$n.log 2>&1 \
    && L GEN_OK $n || { L GEN_FAIL $n; tail -8 $W/gen$n.log >> /workspace/wt.log; }   # 48 GB card: offload mode
done
# shot 13 was rendered from a reference slowed x1.95: put it back to real speed
[ -f $W/out/replace_13.mp4 ] && ffmpeg -v error -y -i $W/out/replace_13.mp4 -an -vf "setpts=PTS/1.95,fps=24" -c:v libx264 -crf 16 -pix_fmt yuv420p $W/out/replace_13_realspeed.mp4
cd /workspace && tar cf wt_a.tar wt/out wt/*.log 2>/dev/null; L A_DONE
# (B) first + last keyframe (diffusers WanImageToVideoPipeline, last_image)
until [ -f /workspace/I2V_DONE ]; do sleep 20; done; L I2V_READY
python3 /workspace/flf.py >> $W/flf.log 2>&1 && L FLF_OK || { L FLF_FAIL; tail -8 $W/flf.log >> /workspace/wt.log; }
cd /workspace && tar cf wt.tar wt/out wt/*.log 2>/dev/null; L ALL_DONE
