#!/bin/bash
# 6 Dec: web encodes of the 137 title clips that passed QC (start+end SSIM >= 0.97 vs the title keyframe; neon bg/en/mk rejected for doubled text).
cd /opt/bd_work; O=/opt/bd_work/title_new; mkdir -p $O
declare -A SRC; for d in pull/fza/workspace/tb2/out pull/fc/workspace/tb2/out pull/fa/workspace/tb2/out; do for f in $d/*.mp4; do SRC[$(basename $f .mp4)]=$f; done; done
awk 'NF==4 && $2>=0.97 && $3>=0.97 {print $1}' tqc/qc.txt | grep -vxE 'bg_neon|en_neon|mk_neon' | sort -u > $O/pass.txt
for id in $(cat $O/pass.txt); do [ -s $O/$id.mp4 ] && continue
  ffmpeg -loglevel error -y -i ${SRC[$id]} -an -vf scale=1280:546:flags=lanczos -r 24 -c:v libx264 -profile:v high -pix_fmt yuv420p -preset slow -crf 23 -maxrate 2500k -bufsize 5000k -movflags +faststart $O/$id.mp4
done
for l in bg hr sl sq sr zh; do ffmpeg -loglevel error -y -i tb2_keep/kf/${l}_title.png -vf scale=1280:546:flags=lanczos -q:v 3 $O/${l}_poster.jpg; done
echo PASS $(wc -l < $O/pass.txt) MP4 $(ls $O/*.mp4 | wc -l) SIZE $(du -sh $O | cut -f1); echo TENC_DONE
