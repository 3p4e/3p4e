#!/usr/bin/env bash
# cut_portal.sh CLIPS_DIR MUSIC OUTRO.mp4 OUT.mp4 : ten shots of 3 s + 6 s outro, one music bed over the whole film (owner rule 3), 1280x720 delivery
set -euo pipefail; D=$1; M=$2; E=$3; O=$4; I=(); F=""; k=0
for i in 01 02 03 04 05 06 07 08 09 10; do I+=(-i "$D/p$i.mp4"); F+="[$k:v]trim=end_frame=72,setpts=PTS-STARTPTS,fps=24,scale=1310:720:flags=lanczos,crop=1280:720,setsar=1,format=yuv420p[v$k];"; k=$((k+1)); done
V=""; for ((j=0;j<k;j++)); do V+="[v$j]"; done
ffmpeg -nostdin -y -v error "${I[@]}" -i "$E" -i "$M" -filter_complex "$F[$k:v]fps=24,scale=1280:720:flags=lanczos,setsar=1,format=yuv420p[vo];$V[vo]concat=n=$((k+1)):v=1:a=0[v];[$((k+1)):a]atrim=0:36,aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=9,afade=t=in:d=0.4,afade=t=out:st=33.8:d=2.2,aresample=48000[a]" \
  -map "[v]" -map "[a]" -t 36 -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$O"
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv "$O"
