#!/bin/bash
# Builds /workspace/qt for the queue: inputs.sh OUT PREVIZ_OUT STILLS(folder with k_00..k_03.png = frames 0, 96, 192, 288 without motion blur) STOP_B.png
set -euo pipefail; H=$(cd "$(dirname "$0")" && pwd); O=$1; C=$2/kale_drone_clay; mkdir -p "$O/in"
[ "$(ls "$C"/frame_*.png | wc -l)" = 289 ] || { echo "guide frames missing"; exit 1; }
E="-c:v libx264 -crf 10 -preset medium -pix_fmt yuv420p"
for a in 0 96 192; do ffmpeg -y -v error -framerate 24 -start_number $a -i "$C/frame_%04d.png" -frames:v 97 $E "$O/in/kale_clay_$a.mp4"; done
ffmpeg -y -v error -framerate 24 -i "$C/frame_%04d.png" $E "$O/in/kale_clay_all.mp4"
i=0; for f in 0 96 192 288; do cp "$3/k_0$i.png" "$O/kale_${f}_layout.png"; i=$((i+1)); done
cp "$4" "$O/in/stop_B.png"; cp "$H/../guide_test/start/p04_first.png" "$O/in/"
for f in "$O"/in/*.mp4; do echo "$(basename $f) $(ffprobe -v error -count_packets -select_streams v -show_entries stream=width,height,nb_read_packets -of csv=p=0 $f)"; done; for f in "$O"/*.png "$O"/in/*.png; do ffprobe -v error -show_entries stream=width,height -of csv=p=0 "$f"; done | sort | uniq -c
