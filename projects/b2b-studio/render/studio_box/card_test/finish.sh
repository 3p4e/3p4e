#!/bin/bash
# finish.sh prep PICTURE OUT.jpg                    cut the middle of a picture to 4:7 (1024x1792) so MAGI-2 adds no bars
# finish.sh card CLIP TEXT.png OUT.mp4 [from] [at] [length]   card from second `from`, lettering from `at` (7.8), last picture held to `length` (12). TEXT.png: transparent, 9:16 or 4:7
# Sharpen first (../sharpen/seedvr2.sh). Silent: music comes after approval.
set -euo pipefail
case "${1:-}" in
prep) ffmpeg -y -loglevel error -i "$2" -vf "crop='min(iw,ih*4/7)':'min(ih,iw*7/4)',scale=1024:1792:flags=lanczos" -frames:v 1 -q:v 2 "$3";;
card) A=${5:-0}; T=${6:-7.8}; L=${7:-12}
 ffmpeg -y -loglevel error -i "$2" -loop 1 -framerate 25 -i "$3" -filter_complex "[0:v]trim=start=$A,setpts=PTS-STARTPTS,fps=25,crop='min(iw,ih*9/16)':ih,scale=1080:1920:flags=lanczos,setsar=1,tpad=stop_mode=clone:stop_duration=$L[v];[1:v]scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,format=rgba,fade=in:st=$T:d=0.7:alpha=1[t];[v][t]overlay=format=gbrp,scale=720:1280:flags=lanczos,format=yuv420p[o]" -map "[o]" -an -t "$L" -c:v libx264 -crf 18 -movflags +faststart "$4";;
*) sed -n 2,4p "$0"; exit 2;; esac
