#!/bin/bash
# rough edit 3: turn away (MAGI T2 0-2.24 s) -> return at camera (T2 7.36-9.92 s) -> one impact (MAGI L3 0.16-2.56 s) -> closer, head up (LTX E_2, slowed: right neck, 1080p).
# in-between pictures (12.5 -> 25 a second) only in the turn; in the landing they tear the wings. usage: CLIPS=dir CLOSE=E_2.mp4 rough_edit_3.sh OUT
cd "${CLIPS:-.}"
S="setpts=PTS-STARTPTS"; M="minterpolate=fps=25:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none"
END="fps=25,setsar=1,format=yuv420p"; SH="unsharp=5:5:0.4"
TURN="scale=1340:-2:flags=lanczos,crop=1280:720,$SH"; RED="huesaturation=hue=22:colors=m:strength=3"
G="[0:v]trim=0:2.24,$S,$M,$TURN,$END[a];[0:v]trim=7.36:9.92,$S,$M,$TURN,$END[b];
[1:v]trim=0.16:2.56,$S,$RED,scale=1280:-2:flags=lanczos,crop=1280:720,$SH,$END[c];
[2:v]trim=start_frame=43:end_frame=73,setpts=(PTS-STARTPTS)*1.7,$RED,crop=1270:714:650:64,$M,scale=1280:720:flags=lanczos,$END[d];[a][b][c][d]concat=n=4:v=1[v]"
ffmpeg -v error -y -i T2_540.mp4 -i L3_540.mp4 -i "$CLOSE" -filter_complex "$G" -map "[v]" -an -c:v libx264 -crf 15 -preset fast -movflags +faststart "$1"
