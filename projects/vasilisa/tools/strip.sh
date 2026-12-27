#!/bin/bash
# strip.sh OUT.jpg S20 S22_free ...   one row per clip: six frames from first to last
cd "$(dirname "$0")/.."; o=$1; shift; t=$(mktemp -d)
for s in "$@"; do f=work/cand/clips/$s.mp4; n=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$f"); st=$(( (n-1)/5 ))
ffmpeg -v error -y -i "$f" -vf "select='not(mod(n,$st))',scale=400:-1,tile=6x1" -frames:v 1 "$t/$s.png"; convert "$t/$s.png" -gravity northwest -fill yellow -pointsize 20 -annotate +6+4 "$s" "$t/$s.png"; done
convert $(for s in "$@"; do echo "$t/$s.png"; done) -append -quality 86 "$o"; rm -r "$t"
