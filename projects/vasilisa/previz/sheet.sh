#!/bin/bash
# contact sheets: ./sheet.sh <folder in out/> <out.jpg> <ids...>
d=$(cd "$(dirname "$0")"; pwd)/out/$1; o=$2; shift 2; a=(); for i in "$@"; do f=$(ls $d/$i.png $d/$i.jpg 2>/dev/null | head -1); [ -n "$f" ] && a+=(-label "$i" "$f"); done; montage "${a[@]}" -tile 4x -geometry 480x264+2+2 -quality 88 "$o"
