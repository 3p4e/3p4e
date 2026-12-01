#!/bin/bash
# ppush.sh <fv-wrapper> <local file> <remote file> [streams]: parallel chunked copy relay -> box, sha256 checked
FV=$1; SRC=$2; DST=$3; N=${4:-12}; SZ=$(stat -c %s "$SRC"); CH=$(( (SZ + N - 1) / N / 1048576 + 1 ))
$FV "mkdir -p $(dirname $DST)/.parts_$(basename $DST)" 2>/dev/null
for i in $(seq 0 $((N-1))); do
  ( for t in 1 2 3; do dd if="$SRC" bs=1M skip=$((i*CH)) count=$CH status=none | $FV "cat > $(dirname $DST)/.parts_$(basename $DST)/p$(printf %03d $i)" 2>/dev/null && break; done ) &
done; wait
$FV "cat $(dirname $DST)/.parts_$(basename $DST)/p* > $DST && rm -rf $(dirname $DST)/.parts_$(basename $DST) && sha256sum $DST" 2>/dev/null | cut -c1-64 > /tmp/ppush_$(basename $DST).remote
sha256sum "$SRC" | cut -c1-64 > /tmp/ppush_$(basename $DST).local
cmp -s /tmp/ppush_$(basename $DST).remote /tmp/ppush_$(basename $DST).local && echo "$(date +%T) PUSH_OK $DST" || echo "$(date +%T) PUSH_FAIL $DST"
