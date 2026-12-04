#!/bin/bash
# Publish one showcase pitch page token folder on the pitch site (Mumbai, /opt/stacks/ai-studio-pitch/site) and check it answers 200.
#   deploy_pitch.sh <key>      (token from the scratchpad tokens file; never printed in full)
set -e; K=$1; S=/tmp/claude-0/-home-user-3p4e/50442171-da10-52d9-9948-b5cc07f6bc8a/scratchpad; R=/home/user/3p4e/projects/b2b-studio
TOK=$(python3 -c "import json;print(json.load(open('$S/cut/page_tokens_new.json'))['$K'])")
tar cf /dev/shm/pub_$K.tar -C /dev/shm/pub ./$TOK
python3 $R/tools/remote.py put /dev/shm/pub_$K.tar /opt/stacks/_upload/pub_$K.tar >/dev/null
python3 $R/tools/remote.py india "cd /opt/stacks/ai-studio-pitch/site && tar xf /opt/stacks/_upload/pub_$K.tar && cp mh40CJuLNCeMzLTm/icon.png mh40CJuLNCeMzLTm/russo.ttf ./$TOK/ && chmod -R a+rX ./$TOK && rm -f /opt/stacks/_upload/pub_$K.tar && echo unpacked" 120
F1=$(grep -o "[a-z0-9_]*_film.mp4" /dev/shm/pub/$TOK/index.html | head -1)
echo "$K page $(curl -s -o /dev/null -w '%{http_code}' https://pitch.bigdogma.tech/$TOK/) pdf $(curl -s -o /dev/null -w '%{http_code}' https://pitch.bigdogma.tech/$TOK/offer.pdf) film $F1 $(curl -s -o /dev/null -w '%{http_code}' https://pitch.bigdogma.tech/$TOK/$F1)"
rm -f /dev/shm/pub_$K.tar
