#!/bin/bash
# Pull every finished asset off the GPU boxes as soon as it is complete (6 Dec 2026). Runs on the relay and streams straight to Mumbai
# /opt/bd_work/pull/<box>/ (the relay disk is nearly full, so nothing is stored here but the index). Finished = unmodified for 60 s.
cd /opt/abra-v3; mkdir -p /opt/bd_pull; L=/opt/bd_pull/puller.log; echo "$(date -u +%T) start" >> $L
M="ssh -i /opt/abra-v3/bd_deploy_key -o StrictHostKeyChecking=no -o ConnectTimeout=20 root@189.72.149.20"
DIRS="/workspace/tb/kfq /workspace/ice /workspace/icev/out /workspace/icevout /workspace/out /workspace/vout"
while true; do
  for box in fvt fvn fv3 fza; do
    [ -x ./$box.sh ] || continue
    H=/opt/bd_pull/$box.have; [ -s $H ] || echo "__none__" > $H
    list=$(timeout 60 ./$box.sh "for d in $DIRS; do [ -d \$d ] && find \$d -maxdepth 1 -type f \( -name \"*.png\" -o -name \"*.mp4\" -o -name \"*.jpg\" \) -mmin +1 -printf \"%p %s\n\"; done" 2>/dev/null)
    new=$(echo "$list" | grep -vxF -f $H | awk 'NF==2{print $1}')
    [ -z "$new" ] && continue
    n=$(echo "$new" | wc -l)
    if timeout 1800 ./$box.sh "tar cf - $(echo $new)" 2>/dev/null | timeout 1800 $M "mkdir -p /opt/bd_work/pull/$box && tar xf - -C /opt/bd_work/pull/$box"; then
      echo "$list" | grep -vxF -f $H | awk 'NF==2' >> $H; echo "$(date -u +%T) $box +$n" >> $L
    else echo "$(date -u +%T) $box FAIL $n" >> $L; fi
  done
  sleep 90
done
