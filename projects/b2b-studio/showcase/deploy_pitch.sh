#!/bin/bash
# Publish one showcase pitch page token folder on the pitch site (Mumbai, /opt/stacks/ai-studio-pitch/site) and check it answers 200.
#   deploy_pitch.sh <key>      (token from the scratchpad tokens file; never printed in full)
set -e; K=$1; S=/a0/usr/projects/vast/.scratch; R=/a0/usr/projects/vast/projects/b2b-studio
TOK=$(python3 -c "import json;print(json.load(open('$S/cut/page_tokens_new.json'))['$K'])")
tar cf /a0/usr/projects/vast/.scratch/shm/pub_$K.tar -C /dev/shm/pub ./$TOK
# space guard: tar + extracted copy both sit on the server's /opt until the tar is removed (see tools/push_pages.sh, 5 Dec 2026)
NEED=$(( 2 * $(du -m /a0/usr/projects/vast/.scratch/shm/pub_$K.tar | cut -f1) + 800 )); FREE=$(python3 $R/tools/remote.py india "df --output=avail -m /opt | tail -1" 30 | tr -d ' ')
if [ -z "$FREE" ] || [ "$FREE" -lt "$NEED" ]; then echo "REFUSED $K: server has ${FREE:-?} MB free, needs $NEED MB" >&2; rm -f /a0/usr/projects/vast/.scratch/shm/pub_$K.tar; exit 3; fi
python3 $R/tools/remote.py put /a0/usr/projects/vast/.scratch/shm/pub_$K.tar /opt/stacks/_upload/pub_$K.tar >/dev/null
python3 $R/tools/remote.py india "cd /opt/stacks/ai-studio-pitch/site && tar xf /opt/stacks/_upload/pub_$K.tar && cp mh40CJuLNCeMzLTm/icon.png mh40CJuLNCeMzLTm/russo.ttf ./$TOK/ && chmod -R a+rX ./$TOK && rm -f /opt/stacks/_upload/pub_$K.tar && echo unpacked" 120
# "More from the studio" section + bigdogma.tech links (cut/patch_more.py, 5 Dec 2026), on every newly published page
python3 $R/tools/remote.py india "P=/opt/stacks/ai-studio-pitch/site; python3 /opt/bd_work/patch_more.py \$P \$(sha1sum \$P/_bdstudio/more.js | cut -c1-10) $TOK >/dev/null" 120
# stacked BIG DOGMA lockup in the nav (cut/patch_lockup.py, 5 Dec 2026)
python3 $R/tools/remote.py india "P=/opt/stacks/ai-studio-pitch/site; for t in $TOK; do python3 /opt/bd_work/patch_lockup.py /opt/bd_work/lockup_stack.svg \$P/\$t/index.html; done >/dev/null" 120
F1=$(grep -o "[a-z0-9_]*_film.mp4" /dev/shm/pub/$TOK/index.html | head -1)
echo "$K page $(curl -s -o /dev/null -w '%{http_code}' https://pitch.bigdogma.tech/$TOK/) pdf $(curl -s -o /dev/null -w '%{http_code}' https://pitch.bigdogma.tech/$TOK/offer.pdf) film $F1 $(curl -s -o /dev/null -w '%{http_code}' https://pitch.bigdogma.tech/$TOK/$F1)"
rm -f /a0/usr/projects/vast/.scratch/shm/pub_$K.tar
