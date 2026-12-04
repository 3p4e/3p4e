#!/bin/bash
# Restore /dev/shm/secf (the studio sector films used by cut/sector_pitch.py) after /dev/shm is wiped:
# MK-voice MP4 from bigdogma.tech, an English-audio copy (<id>_en.mp4) muxed from the live HLS English track, and the LED showreel.
#   tools/stage_secf.sh <page token of a LED pitch page that carries led_showreel.mp4>
set -e; mkdir -p /dev/shm/secf; cd /dev/shm/secf
for f in sector_wine sector_food sector_pharma sector_automotive sector_real_estate sector_product_launch sector_recruitment timelapse_solar timelapse_developer; do
  [ -s $f.mp4 ] || curl -sf -A Mozilla/5.0 -o $f.mp4 "https://bigdogma.tech/films/$f.mp4"
  [ -s ${f}_en.mp4 ] || ffmpeg -v error -y -i $f.mp4 -user_agent Mozilla/5.0 -i "https://bigdogma.tech/films/hls/$f/a_en/index.m3u8" \
      -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart ${f}_en.mp4
  echo "$f $(ffprobe -v error -show_entries format=duration -of csv=p=0 $f.mp4) $(ffprobe -v error -show_entries format=duration -of csv=p=0 ${f}_en.mp4)"
done
[ -s led_showreel.mp4 ] || curl -sf -A Mozilla/5.0 -o led_showreel.mp4 "https://pitch.bigdogma.tech/$1/led_showreel.mp4"
ls | wc -l
