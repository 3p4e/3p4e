#!/bin/bash
# pairs.sh OUT.jpg S22 S36 ... : 3D layout | painted frame, two pairs per row
cd "$(dirname "$0")/.."; o=$1; shift; a=(); for i in "$@"; do f=$(ls work/cand/kf/${i}_*.png 2>/dev/null | tail -1); [ -n "$f" ] && a+=("previz/out/kf_in/$i.png" "$f"); done
montage -label '%f' "${a[@]}" -tile 4x -geometry 480x+3+3 -quality 88 "$o"; echo "$((${#a[@]}/2)) pairs"
