#!/bin/bash
# 6 Dec: QC of the title clips: SSIM of first/last frame vs the language's title keyframe, motion level, mid-frame sheets per language.
cd /opt/bd_work; O=/opt/bd_work/tqc; mkdir -p $O/mid; : > $O/qc.txt
declare -A SRC; for d in pull/fza/workspace/tb2/out pull/fc/workspace/tb2/out pull/fa/workspace/tb2/out; do for f in $d/*.mp4; do SRC[$(basename $f .mp4)]=$f; done; done
for id in $(printf "%s\n" "${!SRC[@]}" | sort); do f=${SRC[$id]}; l=${id%%_*}; k=tb2_keep/kf/${l}_title.png
  s0=$(ffmpeg -i $f -i $k -filter_complex "[0:v]select=eq(n\,0),scale=752:320[a];[1:v]scale=752:320[b];[a][b]ssim" -frames:v 1 -f null - 2>&1 | grep -o "All:[0-9.]*" | cut -d: -f2)
  s1=$(ffmpeg -sseof -0.06 -i $f -i $k -filter_complex "[0:v]scale=752:320[a];[1:v]scale=752:320[b];[a][b]ssim" -frames:v 1 -f null - 2>&1 | grep -o "All:[0-9.]*" | cut -d: -f2)
  mo=$(ffmpeg -i $f -vf "scale=160:-2,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-" -f null - 2>/dev/null | grep -o "YAVG=[0-9.]*" | cut -d= -f2 | awk '{s+=$1} END{printf "%.2f", s/NR}')
  echo "$id $s0 $s1 $mo" >> $O/qc.txt
  ffmpeg -loglevel error -ss 2.5 -i $f -frames:v 1 -vf "scale=300:-2,drawtext=text=${id#*_}:x=4:y=4:fontsize=16:fontcolor=yellow:box=1:boxcolor=black" -y $O/mid/${id}.png 2>/dev/null || ffmpeg -loglevel error -ss 2.5 -i $f -frames:v 1 -vf scale=300:-2 -y $O/mid/${id}.png
done
for l in bg en hr mk sl sq sr zh; do ffmpeg -loglevel error -pattern_type glob -i "$O/mid/${l}_*.png" -vf tile=5x5:color=0x202020 -frames:v 1 -y $O/sheet_$l.jpg; done
echo TQC_DONE >> $O/qc.txt
