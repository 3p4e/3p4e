#!/bin/bash
# ppush.sh <fv-wrapper> <local file> <remote file> [streams]: parallel chunked copy relay -> box. Each chunk's size is checked on the
# box and resent until it matches (sshd refuses some of >10 simultaneous connections); then a whole-file sha256 check.
FV=$1; SRC=$2; DST=$3; N=${4:-8}; SZ=$(stat -c %s "$SRC"); CH=$(( (SZ + N - 1) / N / 1048576 + 1 )); PD=$(dirname $DST)/.parts_$(basename $DST)
$FV "mkdir -p $PD" 2>/dev/null
for i in $(seq 0 $((N-1))); do
  ( want=$(( SZ - i*CH*1048576 )); [ $want -gt $((CH*1048576)) ] && want=$((CH*1048576)); [ $want -le 0 ] && exit 0
    for t in 1 2 3 4 5 6; do
      dd if="$SRC" bs=1M skip=$((i*CH)) count=$CH status=none | $FV "cat > $PD/p$(printf %03d $i)" 2>/dev/null
      got=$($FV "stat -c %s $PD/p$(printf %03d $i)" 2>/dev/null | tail -1); [ "$got" = "$want" ] && break; sleep $((t*3))
    done ) &
  sleep 1
done; wait
$FV "cat $PD/p* > $DST && rm -rf $PD && sha256sum $DST" 2>/dev/null | tail -1 | cut -c1-64 > /tmp/ppush_$(basename $DST).remote
sha256sum "$SRC" | cut -c1-64 > /tmp/ppush_$(basename $DST).local
cmp -s /tmp/ppush_$(basename $DST).remote /tmp/ppush_$(basename $DST).local && echo "$(date +%T) PUSH_OK $DST" || echo "$(date +%T) PUSH_FAIL $DST"
