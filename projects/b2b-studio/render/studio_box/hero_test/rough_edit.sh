#!/bin/bash
# rough edit: dive (P_2) -> turn (entrance M_2 + flight B_2, the hang sped up) -> landing (L4, nose dip sped up). usage: edit.sh OUT
cd ${CLIPS:-.}
c() { echo "[$1:v]trim=start_frame=$2:end_frame=$3,setpts=(PTS-STARTPTS)/$4,fps=24,crop=1920:1080,setsar=1,format=yuv420p[$5]"; }
G="$(c 0 13 61 1 a);$(c 1 0 26 1 b);$(c 1 26 41 2.2 d);$(c 2 0 25 3.2 e);$(c 2 25 71 1 f);$(c 3 90 122 1.15 g);$(c 3 122 139 3 h);$(c 3 139 161 1 i);[a][b][d][e][f][g][h][i]concat=n=8:v=1[v]"
ffmpeg -v error -y -i P_2.mp4 -i M_2.mp4 -i B_2.mp4 -i L4_404.mp4 -filter_complex "$G" -map "[v]" -an -r 24 -c:v libx264 -crf 14 -preset fast -pix_fmt yuv420p -movflags +faststart "$1"
