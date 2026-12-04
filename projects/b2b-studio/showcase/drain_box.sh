#!/bin/bash
# Pull every asset off a render box to the Mumbai host, streamed through the relay (nothing stored on the relay), then verify.
# Owner rule: a box is destroyed only after ALL its assets are on the server. Run ON THE RELAY:
#   bash drain_box.sh <A|B>            -> /opt/bd_masters/showcase_20261204/<box>/ on Mumbai + a file-count/size check
# Copied: showcase/out (all clips incl. _r2), showcase/kf (keyframes + sheets), showcase/films (jobs/prompts), showcase/refs,
# /workspace/rej (rejected keyframes), ace_sc (music, FLAC to save space) and every log. DRAINED is NOT touched here:
# that is a separate, deliberate step after the check below matches.
set -e; B=$1; W=/opt/abra-v3/fvB$B.sh; KEY=/opt/abra-v3/bd_deploy_key; IN=root@189.72.149.20; D=/opt/bd_masters/showcase_20261204/$B
SSH="ssh -i $KEY -o BatchMode=yes -o StrictHostKeyChecking=accept-new -o ConnectTimeout=15 -o ServerAliveInterval=15 $IN"
$SSH "mkdir -p $D"
# music: WAV -> FLAC on the box first (lossless, about half the size)
$W 'cd /workspace && if [ -d ace_sc ]; then mkdir -p ace_flac; for w in ace_sc/*.wav; do f=ace_flac/$(basename ${w%.wav}).flac; [ -f $f ] || ffmpeg -nostdin -v error -y -i $w -c:a flac $f; done; fi; true' 2>/dev/null
$W 'cd /workspace && tar cf - showcase/out showcase/kf showcase/films showcase/refs $(ls -d rej ace_flac 2>/dev/null) *.log showcase/*.log 2>/dev/null' 2>/dev/null | $SSH "tar xf - -C $D"
echo "box:    $($W 'cd /workspace && find showcase/out showcase/kf $(ls -d rej ace_flac 2>/dev/null) -type f | wc -l; du -sb showcase/out showcase/kf | awk "{s+=\$1} END {print s}"' 2>/dev/null | tr '\n' ' ')"
echo "mumbai: $($SSH "cd $D && find showcase/out showcase/kf \$(ls -d rej ace_flac 2>/dev/null) -type f | wc -l; du -sb showcase/out showcase/kf | awk '{s+=\$1} END {print s}'" | tr '\n' ' ')"
