#!/bin/bash
# One 1920x1088 shot with the full LTX-2.5 (dev, bf16), two stages, extra generated keyframes for fast motion.
# clip.sh NAME SEED FRAMES PROMPTFILE [IMAGE FRAME STRENGTH]...   -> /workspace/clips/NAME_SEED.mp4, skips finished
cd /workspace; mkdir -p clips; N=$1; S=$2; F=$3; P=$4; shift 4; O=clips/${N}_$S.mp4; [ -s $O ] && exit; I=(); while [ $# -ge 3 ]; do I+=(--image "$PWD/$1" $2 $3); shift 3; done; M=$PWD/ltx; T=$(date +%s)
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
LTX2/.venv/bin/python -m ltx_pipelines.ti2vid_two_stages --transformer-path $M/dev.safetensors --text-encoder-path $M/te.safetensors --video-vae-path $M/vvae.safetensors --audio-vae-path $M/avae.safetensors \
 --distilled-lora $M/dlora.safetensors 0.8 --spatial-upsampler-path $M/up2.safetensors --width ${W:-1920} --height ${H:-1088} --num-frames $F --num-inference-steps ${STEPS:-30} --num-generated-keyframes ${KEYS:-8} --decode-with-keyframes \
 --seed $S --prompt "$(cat $P)" "${I[@]}" ${EXTRA} --output-path $O > clips/${N}_$S.log 2>&1 && echo "OK $O $(( $(date +%s) - T )) s" || echo "FAIL $O: $(tail -c 400 clips/${N}_$S.log)"
