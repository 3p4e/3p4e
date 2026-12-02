#!/bin/bash
# relay: copy every new draft-3 file off box fvA as soon as it exists (size-checked), until DRAINED/gone or 09:05 UTC
cd /opt/abra-v3; F=./fvA.sh; D=/opt/abra-v3/az_assets/d4; mkdir -p $D
while [ "$(date -u +%H%M)" -lt 1235 ]; do
  L=$($F 'cd /workspace/mt4 2>/dev/null && find final lit edit kf dbg -type f -printf "%p %s\n" 2>/dev/null; cd /workspace && ls -l d4.log mt4_assets.tgz facesheet4.jpg facecrops4.jpg 2>/dev/null | awk "{print \$9, \$5}"' 2>/dev/null) || { sleep 30; continue; }
  echo "$L" | while read p s; do [ -z "$p" ] && continue; [ "$p" = "d4.log" ] && { $F 'cat /workspace/d4.log' > $D/d4.log 2>/dev/null; continue; }
    src=/workspace/mt4/$p; case $p in mt4_assets.tgz|facesheet4.jpg|facecrops4.jpg) src=/workspace/$p;; esac
    mkdir -p $D/$(dirname $p); [ -f "$D/$p" ] && [ "$(stat -c %s $D/$p)" = "$s" ] && continue
    $F "cat $src" > "$D/$p.part" 2>/dev/null && [ "$(stat -c %s $D/$p.part)" = "$s" ] && mv "$D/$p.part" "$D/$p" && echo "$(date +%T) GOT $p"
  done
  grep -q ASSETS_PACKED $D/d4.log 2>/dev/null && [ -f $D/mt4_assets.tgz ] && { echo "$(date +%T) ALL_PULLED"; break; }
  sleep 45
done
