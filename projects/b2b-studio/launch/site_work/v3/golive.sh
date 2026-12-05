#!/bin/sh
# v3 go-live. Run ON THE SERVER, and only after the owner has approved it. Nothing here runs by itself.
#   sh golive.sh /path/to/dist_index.html      switch the home page to v3
#   sh golive.sh --rollback /opt/bd_work/site_pre_v3_golive_<stamp>   put the old home page back
# What the switch does:
#   1. backs up index.html and the v3 sub-pages to /opt/bd_work/site_pre_v3_golive_<stamp>
#   2. keeps today's home page as classic.html (noindex), which v3 reads its films, prices and FAQ from
#   3. installs the pre-rendered v3 page (v3/dist/index.html from the repo) as index.html
#   4. points the v3 sub-pages back to "/" instead of v3.html
# After the switch, gen_site.py must write classic.html, not index.html (one line: the open(f"{OUT}/index.html") call),
# and v3/prerender.js must be run again after each content change.
set -eu
SITE=/opt/stacks/bigdogma-site/site
if [ "${1:-}" = "--rollback" ]; then
  B="${2:?backup folder}"; cp -a "$B/index.html" "$SITE/index.html"; cp -a "$B"/v3/*.html "$SITE/v3/"; rm -f "$SITE/classic.html"
  echo "rolled back from $B"; exit 0
fi
NEW="${1:?path to the pre-rendered index.html}"
grep -q 'name="bd3-content" content="classic.html"' "$NEW" || { echo "not a v3 go-live file: $NEW"; exit 1; }
grep -q 'name="bd3-home"' "$SITE/index.html" && { echo "index.html is already v3; nothing done"; exit 1; }
B=/opt/bd_work/site_pre_v3_golive_$(date +%Y%m%d_%H%M%S); mkdir -p "$B/v3"
cp -a "$SITE/index.html" "$B/index.html"; cp -a "$SITE"/v3/*.html "$B/v3/"
sed 's#<meta name="robots" content="[^"]*">#<meta name="robots" content="noindex,follow">#' "$SITE/index.html" > "$SITE/classic.html"
grep -q 'noindex,follow' "$SITE/classic.html" || { echo "could not mark classic.html noindex; stopped before the switch"; rm -f "$SITE/classic.html"; exit 1; }
for f in "$SITE"/v3/*.html; do sed -i 's#<meta name="bd3-home" content="[^"]*">#<meta name="bd3-home" content="./">#' "$f"; done
cp "$NEW" "$SITE/index.html"
echo "v3 is the home page. Backup: $B"
echo "Then: purge the Cloudflare cache for / and check https://bigdogma.tech/ and https://bigdogma.tech/classic.html"
