#!/bin/bash
# Deploy a full build of the studio site (gen_site.py output) to /opt/stacks/bigdogma-site on the Mumbai server.
#   BUILD=/path/to/launch/site bash deploy_site.sh
# Since the v3 go-live (5 Dec 2026) the build holds the CLASSIC page (classic.html, noindex); the home page is v3.
# So this script:
#   - refuses a build without classic.html, or one whose index.html is not v3 (gen_site.py from before the go-live)
#   - carries over from the live folder what the build does not make: index.html (v3), v3.html, v3/, sitemap.xml
#   - installs the nginx config from the repo (site_nginx.conf: v3 redirects, v3 404, absolute_redirect off)
#   - restarts the container (the site folder is a bind mount: a reload would keep serving the old folder)
#   - refuses to run unless the server has room for the upload and the kept previous folder (site.prev-<time>)
# After a deploy: run v3/prerender.js against the new classic.html and upload v3/dist/index.html.
# Not yet run end to end since this rewrite (the old build tree was lost); dry-run first: DRY=1 BUILD=... bash deploy_site.sh
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); TOOLS=$HERE/../../tools
BUILD=${BUILD:?set BUILD to the gen_site.py output folder}; DRY=${DRY:-0}
R=/opt/stacks/bigdogma-site; TS=$(date -u +%Y%m%d%H%M); TAR=/dev/shm/bigdogma_site_$TS.tar
[ -f "$BUILD/classic.html" ] || { echo "no classic.html in $BUILD: build with the current gen_site.py"; exit 1; }
if [ -f "$BUILD/index.html" ] && ! grep -q 'name="bd3-home"' "$BUILD/index.html"; then
  echo "$BUILD/index.html is a classic page: delete it, v3 is the home page"; exit 1; fi
tar cf "$TAR" -C "$(dirname "$BUILD")" "$(basename "$BUILD")"
NEED=$(( $(stat -c%s "$TAR") / 1048576 * 2 + 2048 ))   # upload + unpacked copy + 2 GB headroom, in MB
FREE=$(python3 "$TOOLS/remote.py" india "df -m --output=avail /opt | tail -1" 60 | tr -dc 0-9)
echo "build $(( $(stat -c%s "$TAR") / 1048576 )) MB, server free ${FREE} MB, need ${NEED} MB"
[ "$FREE" -ge "$NEED" ] || { echo "not enough room on the server; free space first"; rm -f "$TAR"; exit 1; }
[ "$DRY" = 1 ] && { echo "dry run: stopping before the upload"; rm -f "$TAR"; exit 0; }
python3 "$TOOLS/remote.py" put "$TAR" "/opt/stacks/_upload/bigdogma_site_$TS.tar" | tail -1
python3 "$TOOLS/remote.py" put "$HERE/site_nginx.conf" "/opt/stacks/_upload/nginx_$TS.conf" | tail -1
B=$(basename "$BUILD")
python3 "$TOOLS/remote.py" india "set -e; cd $R; mkdir stage-$TS; tar xf /opt/stacks/_upload/bigdogma_site_$TS.tar -C stage-$TS; \
  N=stage-$TS/$B; cp -a site/index.html site/v3.html site/sitemap.xml \$N/; cp -a site/v3 \$N/; \
  grep -q 'name=\"bd3-home\"' \$N/index.html; chmod -R a+rX \$N; \
  cp -a nginx.conf nginx.conf.prev-$TS; mv site site.prev-$TS; mv \$N site; cat /opt/stacks/_upload/nginx_$TS.conf > nginx.conf; \
  rm -f /opt/stacks/_upload/bigdogma_site_$TS.tar /opt/stacks/_upload/nginx_$TS.conf; rmdir stage-$TS; \
  if docker exec bigdogma-site nginx -t 2>&1 | grep -q successful; then docker compose restart >/dev/null 2>&1; sleep 2; \
  else cat nginx.conf.prev-$TS > nginx.conf; echo 'nginx config failed its test: previous config restored'; fi; \
  docker ps --filter name=bigdogma-site --format '{{.Status}}'; ls site/films | wc -l; echo 'previous site kept as site.prev-$TS'" 600
rm -f "$TAR"
