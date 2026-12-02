#!/bin/sh
# relay trickle: pull finished showcase clips off the box as they appear (sizes stable for one pass), log to sc_pull.log
cd /opt/abra-v3; D=/opt/abra-v3/showcase_out; mkdir -p $D
while true; do
  ./fvS.sh 'cd /workspace/showcase/out 2>/dev/null && find . -name "*.mp4" -mmin +0.5 -printf "%p %s\n"' 2>/dev/null > /tmp/sc_list
  while read p s; do f=$D/${p#./}; [ -f "$f" ] && [ "$(stat -c %s "$f")" = "$s" ] && continue
    mkdir -p "$(dirname "$f")"; ./fvS.sh "cat /workspace/showcase/out/${p#./}" > "$f.part" 2>/dev/null
    [ "$(stat -c %s "$f.part")" = "$s" ] && mv "$f.part" "$f" && echo "$(date +%T) GOT ${p#./}" >> $D/../sc_pull.log
  done < /tmp/sc_list
  [ -f $D/../sc_pull.stop ] && exit 0; sleep 60
done
