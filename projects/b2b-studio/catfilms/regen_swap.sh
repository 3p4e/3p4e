#!/bin/bash
# Slop regeneration, live swap on the Mumbai server (owner 2026-11-29: replace only films whose new shots were judged better).
#   regen_swap.sh <staging dir with hls_new/<id>/ and mp4_new/<id>.mp4> <id> [<id> ...]
# Per film: the live films/hls/<id> folder and films/<id>.mp4 are MOVED (rename, same disk) to /opt/bd_work/hls_pre_regen/,
# the new ones are moved in. films/hunt/ (Slop Hunt) holds hard links to the original files, so it keeps the originals.
# Refuses a film whose new master/variants/audio are incomplete. Undo: move the backup back.
set -u
ST=$1; shift; S=/opt/stacks/bigdogma-site/site/films; B=/opt/bd_work/hls_pre_regen; mkdir -p $B
for id in "$@"; do
  N=$ST/hls_new/$id; M=$ST/mp4_new/$id.mp4
  if [ ! -s $N/master.m3u8 ] || [ ! -s $M ] || [ "$(ls -d $N/v0 $N/v1 $N/v2 2>/dev/null | wc -l)" != 3 ] || [ ! -d $N/a_mk ]; then echo "SKIP $id incomplete"; continue; fi
  if [ -e $B/$id ]; then echo "SKIP $id already swapped once (backup exists)"; continue; fi
  h0=$(md5sum $S/hunt/$id.mp4 2>/dev/null | cut -c1-12)
  mkdir -p $B/$id && mv $S/hls/$id $B/$id/hls && mv $S/$id.mp4 $B/$id/$id.mp4 && mv $N $S/hls/$id && mv $M $S/$id.mp4 && chmod -R a+rX $S/hls/$id $S/$id.mp4 || { echo "FAIL $id"; continue; }
  h1=$(md5sum $S/hunt/$id.mp4 2>/dev/null | cut -c1-12)
  echo "SWAPPED $id hunt_copy_unchanged=$([ "$h0" = "$h1" ] && echo yes || echo NO)"
done
