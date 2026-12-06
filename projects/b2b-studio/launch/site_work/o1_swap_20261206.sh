#!/bin/bash
# 6 Dec 2026: the O1 re-render of the 6 studio sector films, after QA (vqa_new.py -> /opt/bd_work/vqa_o1) and a frame-by-frame comparison
# with the 5 Dec versions (owner rule: a new version replaces the live one only if clearly better):
#   whisky   -> replaced (O1: clear ice sphere, cleaner glass; the 5 Dec cut had an opaque cloudy sphere)
#   evcharge, perfume -> added (the 5 Dec cuts failed QA and never went live; O1 cuts grade C, no defects in 16:9)
#   yacht, hotel, insurance -> the 5 Dec versions stay (O1 tie / lower grade)
# Runs on Mumbai. Backups in /opt/bd_work/backup_o1_swap_20261206. Then: hls_build.sh, Cloudflare purge, live check.
set -e
SITE=/opt/stacks/bigdogma-site/site; C=/opt/bd_masters/showcase_o1_20261206/cut; W=/opt/bd_work/o1films; B=/opt/bd_work/backup_o1_swap_20261206
[ -e $B/classic.html ] && { echo "backup exists: already swapped?"; exit 1; }
mkdir -p $B $W/films $W/out
cp -p $SITE/classic.html $SITE/index.html $SITE/i18n.js $SITE/films/sec_whisky.mp4 $SITE/films/sec_whisky.jpg $B/
[ -d $SITE/films/hls/sec_whisky ] && cp -a $SITE/films/hls/sec_whisky $B/hls_sec_whisky
web(){ ffmpeg -nostdin -v error -y -i $C/sec_$1_16x9.mp4 -vf scale=1280:720 -c:v libx264 -profile:v main -b:v 1250k -maxrate 1600k -bufsize 2500k \
         -preset slow -c:a aac -b:a 160k -movflags +faststart $W/films/sec_$1.mp4
       ffmpeg -nostdin -v error -y -ss $2 -i $C/sec_$1_16x9.mp4 -frames:v 1 -vf scale=960:540 -q:v 3 $W/films/sec_$1.jpg; }
web whisky 8.0; web evcharge 4.5; web perfume 1.5
ls -la $W/films
# whisky: same card, new file hashes and running time
python3 - <<'PY'
import hashlib, re, subprocess
W = "/opt/bd_work/o1films/films"; S = "/opt/stacks/bigdogma-site/site/classic.html"; h = open(S, encoding="utf-8").read()
v = lambda p: hashlib.sha1(open(p, "rb").read()).hexdigest()[:10]
d = int(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{W}/sec_whisky.mp4"], capture_output=True, text=True).stdout))
n0 = h.count("films/sec_whisky.mp4?v="); h = re.sub(r"films/sec_whisky\.mp4\?v=\w+", "films/sec_whisky.mp4?v=" + v(f"{W}/sec_whisky.mp4"), h)
h = re.sub(r"films/sec_whisky\.jpg\?v=\w+", "films/sec_whisky.jpg?v=" + v(f"{W}/sec_whisky.jpg"), h)
i = h.index('data-film="sec_whisky"'); j = h.index('<span class="du">', i) + len('<span class="du">'); k = h.index("</span>", j)
assert k - i < 800; h = h[:j] + f"{d // 60}:{d % 60:02d}" + h[k:]
open("/opt/bd_work/o1films/classic_whisky.html", "w", encoding="utf-8").write(h); print("whisky refs", n0, "new time", f"{d // 60}:{d % 60:02d}")
PY
python3 /opt/bd_work/o1films/add_sector_films3.py /opt/bd_work/o1films/classic_whisky.html $SITE/i18n.js $W/films $W/out evcharge perfume
# install: films first, then the pages (classic.html = the patched page; v3 index.html only gets the new i18n tag)
cp $W/films/sec_whisky.mp4 $W/films/sec_whisky.jpg $W/films/sec_evcharge.* $W/films/sec_perfume.* $SITE/films/
tag=$(grep -o "i18n.js?v=[a-z0-9]*" $W/out/index.html | head -1)
cp $W/out/i18n.js $SITE/i18n.js; cp $W/out/index.html $SITE/classic.html
sed -i "s/i18n\.js?v=[a-z0-9]*/$tag/" $SITE/index.html
grep -o "i18n.js?v=[a-z0-9]*" $SITE/index.html $SITE/classic.html
printf "%s\n" $SITE/films/sec_whisky.mp4 $SITE/films/sec_evcharge.mp4 $SITE/films/sec_perfume.mp4 > $W/hls.list
echo SWAP_DONE
