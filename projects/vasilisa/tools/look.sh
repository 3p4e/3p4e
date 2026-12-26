#!/bin/bash
# look.sh N OUT.jpg [cols] : wait (about a minute at most) until N first frames exist on the box, pull them, lay 3D layout | painted frame side by side for the newest ones
cd "$(dirname "$0")/.."; [ -f work/box.env ] && . work/box.env; n=$1; out=$2; mkdir -p work/cand/kf
python3 tools/boxio.py run "for i in \$(seq 58); do [ \$(ls /workspace/vas/cand/kf/*.png 2>/dev/null | wc -l) -ge $n ] && break; sleep 1; done; tail -2 /workspace/go_kf.log" 75
touch work/.mark; python3 tools/boxio.py pull /workspace/vas/cand/kf work/cand/kf | tail -1
a=(); for f in $(find work/cand/kf -name 'S??_*.png' -newer work/.mark | sort); do i=$(basename "$f" | cut -c1-3); a+=("previz/out/kf_in/$i.png" "$f"); done
[ ${#a[@]} -gt 0 ] && montage -label '%f' "${a[@]}" -tile "${3:-2}x" -geometry 860x+4+4 -quality 86 "$out" && echo "NEW $((${#a[@]}/2))"
