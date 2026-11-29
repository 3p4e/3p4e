#!/bin/sh
# Runs on the relay: every 10 min copies finished clips (and edited keyframes) from the box (fvR.sh) to Mumbai /opt/bd_work/regen;
# after /workspace/REGEN_DONE and nothing left to copy it marks /workspace/DRAINED (the box then destroys itself). No secrets here.
cd /opt/abra-v3; L=/opt/abra-v3/regen_watch.log; M="ssh -i bd_deploy_key -o BatchMode=yes root@189.72.149.20"
$M "mkdir -p /opt/bd_work/regen/clips /opt/bd_work/regen/kf_q"
while true; do
  ./fvR.sh "ls /workspace/out 2>/dev/null" 2>/dev/null | grep -E "_[AB]\.mp4$" | sort > rw.all
  $M "ls /opt/bd_work/regen/clips" | sort > rw.have; comm -23 rw.all rw.have > rw.need; n=$(wc -l < rw.need)
  [ "$n" -gt 0 ] && ./fvR.sh "cd /workspace/out && tar cf - $(tr '\n' ' ' < rw.need)" 2>/dev/null | $M "tar xf - -C /opt/bd_work/regen/clips"
  ./fvR.sh "cd /workspace/v3bundle/kf && ls *_q.jpg >/dev/null 2>&1 && tar cf - *_q.jpg" 2>/dev/null | $M "tar xf - -C /opt/bd_work/regen/kf_q" 2>/dev/null
  st=$(./fvR.sh "ls /workspace/REGEN_DONE 2>/dev/null; tail -1 /workspace/regen.log" 2>/dev/null | tail -2 | tr '\n' ' ')
  echo "$(date -u +%FT%TZ) copied $n of $(wc -l < rw.all) | $st" >> $L
  case "$st" in *REGEN_DONE*) [ "$n" = 0 ] && ./fvR.sh "touch /workspace/DRAINED" && echo "DRAINED" >> $L && exit 0;; esac
  ./fvR.sh true >/dev/null 2>&1 || { echo "box gone" >> $L; exit 0; }
  sleep 600
done
