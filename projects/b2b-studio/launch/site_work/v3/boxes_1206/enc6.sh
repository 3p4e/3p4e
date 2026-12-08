#!/bin/bash
# 6 Dec: web encodes of the 25 QC'd BD background clips (owner: "go with all of them"), matching the live BD6 spec.
S=/opt/bd_work/pull/fa/workspace/vout; O=/opt/bd_work/bd6new; mkdir -p $O/720 $O/480
for id in apprentice3 arcane3 aurora3 circuit3 crop3 domino3 emerald3 fleetjungle3 fleetsea3 forge3 hedge3 holo3 holo5 iceage3 iceage5 mud4 nazca3 neon3 origami4 roots3 sand3 sand5 thorns3 vitraj3 vitraj5; do
  i=$S/bd_$id.mp4; [ -f "$i" ] || { echo MISSING $id; continue; }
  [ -s $O/720/bd_$id.mp4 ] || ffmpeg -loglevel error -y -i $i -an -vf scale=1280:720:flags=lanczos -r 24 -c:v libx264 -profile:v high -pix_fmt yuv420p -preset slow -crf 26 -maxrate 1800k -bufsize 3600k -movflags +faststart $O/720/bd_$id.mp4
  [ -s $O/480/bd_$id.mp4 ] || ffmpeg -loglevel error -y -i $i -an -vf scale=854:480:flags=lanczos -r 24 -c:v libx264 -profile:v high -pix_fmt yuv420p -preset slow -crf 27 -maxrate 800k -bufsize 1600k -movflags +faststart $O/480/bd_$id.mp4
  echo OK $id $(stat -c%s $O/720/bd_$id.mp4) $(stat -c%s $O/480/bd_$id.mp4)
done; echo ENC_DONE
