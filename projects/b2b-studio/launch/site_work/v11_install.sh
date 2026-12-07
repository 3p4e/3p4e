#!/bin/bash
# 7 Dec 2026: puts the 21 v11 sector films (web copies in /opt/bd_work/v11/web) on bigdogma.tech (studio gallery: "Sector films" chip, 8 languages)
# and on the pitch pages that lost their films (pitch_add_v11.py). Runs on Mumbai. Backups: /opt/bd_work/backup_v11_20261207.
# Then: hls_build.sh with /opt/bd_work/v11/hls.list, Cloudflare purge, live check.
set -e
SITE=/opt/stacks/bigdogma-site/site; PITCH=/opt/stacks/ai-studio-pitch/site; V=/opt/bd_work/v11; B=/opt/bd_work/backup_v11_20261207; W=$V/studio
[ -e $B/classic.html ] && { echo "backup exists: already installed?"; exit 1; }
mkdir -p $B/pages $W/films $W/out
cp -p $SITE/classic.html $SITE/index.html $SITE/i18n.js $B/
for f in $V/web/sec_*.mp4 $V/web/sec_*.jpg; do case $f in *_9x16*) ;; *) ln -f $f $W/films/$(basename $f);; esac; done   # studio gallery: 16:9 only
python3 $V/add_sector_films4.py $SITE/classic.html $SITE/i18n.js $W/films $W/out
cp $W/films/sec_*.mp4 $W/films/sec_*.jpg $SITE/films/
tag=$(grep -o "i18n.js?v=[a-z0-9]*" $W/out/index.html | head -1)
cp $W/out/i18n.js $SITE/i18n.js; cp $W/out/index.html $SITE/classic.html
sed -i "s/i18n\.js?v=[a-z0-9]*/$tag/" $SITE/index.html
grep -o "i18n.js?v=[a-z0-9]*" $SITE/index.html $SITE/classic.html
python3 $V/pitch_add_v11.py $V/web $B/pages | tail -n 45
{ ls $SITE/films/sec_*_[ab].mp4; ls $PITCH/*/sec_*_[ab].mp4 $PITCH/*/sec_*_[ab]_9x16.mp4 2>/dev/null; } > $V/hls.list
echo INSTALL_DONE $(wc -l < $V/hls.list) files for HLS
