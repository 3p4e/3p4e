#!/bin/bash
# Deduplicated upload of built pitch pages: /dev/shm/pub/<token> dirs -> the pitch site. Media already on the server (same content) is
# hard-linked there instead of uploaded; only the rest travels. Usage: push_pages.sh <token> [<token> ...]
set -e
cd /dev/shm/pub; R=/home/user/3p4e/projects/b2b-studio/tools; M=/dev/shm/push_manifest.txt
for t in "$@"; do find "./$t" -type f; done | sed 's|^\./||' | while read p; do echo "$(md5sum -- "$p" | cut -c1-32) $(stat -c %s -- "$p") $p"; done > $M
python3 $R/remote.py put $M /opt/bd_work/push_manifest.txt >/dev/null
python3 $R/remote.py put $R/link_or_list.py /opt/bd_work/link_or_list.py >/dev/null
python3 $R/remote.py india "python3 /opt/bd_work/link_or_list.py /opt/stacks/ai-studio-pitch/site /opt/bd_work/push_manifest.txt" 600 > /dev/shm/push_out.txt
grep -c MISSING /dev/shm/push_out.txt || true; tail -1 /dev/shm/push_out.txt
grep '^MISSING ' /dev/shm/push_out.txt | cut -c9- | sed 's|^|./|' > /dev/shm/push_list.txt
if [ -s /dev/shm/push_list.txt ]; then
  tar cf /dev/shm/push.tar -T /dev/shm/push_list.txt; echo "upload $(du -m /dev/shm/push.tar | cut -f1) MB"
  # Space guard (5 Dec 2026: a 1.1 GB batch filled the server disk). The tar and its extracted copy both sit on /opt until the
  # tar is removed, so require 2 x tar + 800 MB free. Media is only de-duplicated against files ALREADY on the server, not
  # within a batch: push pages that share new films one at a time so later pages hard-link the earlier uploads.
  NEED=$(( 2 * $(du -m /dev/shm/push.tar | cut -f1) + 800 ))
  FREE=$(python3 $R/remote.py india "df --output=avail -m /opt | tail -1" 30 | tr -d ' ')
  if [ -z "$FREE" ] || [ "$FREE" -lt "$NEED" ]; then echo "REFUSED: server has ${FREE:-?} MB free, this batch needs $NEED MB. Push fewer pages per call." >&2; rm -f /dev/shm/push.tar; exit 3; fi
  python3 $R/remote.py put /dev/shm/push.tar /opt/bd_work/push.tar >/dev/null
  python3 $R/remote.py india "cd /opt/stacks/ai-studio-pitch/site && tar xf /opt/bd_work/push.tar && rm /opt/bd_work/push.tar && echo extracted"
fi
python3 $R/remote.py india "python3 /opt/bd_work/link_or_list.py /opt/stacks/ai-studio-pitch/site /opt/bd_work/push_manifest.txt" 600 | grep -c MISSING || true
# "More from the studio" section + bigdogma.tech links on the pushed pages (cut/patch_more.py, 5 Dec 2026)
python3 $R/remote.py india "P=/opt/stacks/ai-studio-pitch/site; python3 /opt/bd_work/patch_more.py \$P \$(sha1sum \$P/_bdstudio/more.js | cut -c1-10) $* >/dev/null" 300
# stacked BIG DOGMA lockup in the nav (cut/patch_lockup.py, 5 Dec 2026)
python3 $R/remote.py india "P=/opt/stacks/ai-studio-pitch/site; for t in $*; do python3 /opt/bd_work/patch_lockup.py /opt/bd_work/lockup_stack.svg \$P/\$t/index.html; done >/dev/null" 120
