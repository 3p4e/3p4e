#!/bin/bash
# rough edit 2: dive (P_2, violet wings turned to dark red) -> turn (M_2 entrance, hang sped up, B_2) -> touchdown (T_1) -> closer view, proud finish (E_2). usage: edit2.sh OUT
cd ${CLIPS:-.}
c() { echo "[$1:v]trim=start_frame=$2:end_frame=$3,setpts=(PTS-STARTPTS)/$4,fps=24,$6crop=1920:1080,setsar=1,format=yuv420p[$5]"; }
RED="huesaturation=hue=28:saturation=0.1:colors=m:strength=3,"
CLOSE="crop=1270:714:650:64,scale=1920:1080:flags=lanczos,unsharp=5:5:0.5,"
G="$(c 0 13 61 1 a "$RED");$(c 1 0 26 1 b);$(c 1 26 41 2.2 d);$(c 2 0 25 3.2 e);$(c 2 25 71 1 f);$(c 3 9 46 1 g);$(c 4 41 73 1 h "$CLOSE");[a][b][d][e][f][g][h]concat=n=7:v=1[v]"
ffmpeg -v error -y -i P_2.mp4 -i M_2.mp4 -i B_2.mp4 -i T_1.mp4 -i E_2.mp4 -filter_complex "$G" -map "[v]" -an -r 24 -c:v libx264 -crf 14 -preset fast -pix_fmt yuv420p -movflags +faststart "$1"
