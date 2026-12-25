#!/bin/bash
# FV="<command that runs its argument on the box and passes stdin through>" sync.sh push kf|ltx   |   sync.sh pull cand|clips
# FV is a relay wrapper (projects/b2b-studio/tools/VAST_SSH.md, point 4) or "ssh -p PORT root@IP". Both directions are checked by sha256.
set -o pipefail
R=$(cd "$(dirname "$0")/.." && pwd); O=$R/previz/out; W=${WORK:-$R/work}; V=${BOXDIR:-/workspace/vas}; mkdir -p "$W"
[ -n "$FV" ] || { echo "set FV" >&2; exit 2; }
case "$1 $2" in
"push kf"|"push ltx")
  T=$(mktemp -d) || exit 1; trap 'rm -r "${T:?}"' EXIT
  cp "$R"/render/jobs.json "$R"/box/run_*.py "$T"; [ -f "$W/approvals.json" ] && cp "$W/approvals.json" "$T"
  if [ "$2" = kf ]; then cp -r "$O/sheet_in" "$O/kf_in" "$T"; [ -d "$W/sheets" ] && cp -r "$W/sheets" "$T"
  else ls "$W"/kf/*.png >/dev/null 2>&1 || { echo "no approved first frames in $W/kf" >&2; exit 1; }
    mkdir "$T/kf" "$T/clay" "$T/wire"; cp "$W"/kf/*.png "$T/kf"; for m in clay wire; do cp "$O/$m"/S[0-9][0-9].mp4 "$T/$m" || exit 1; done; fi
  (cd "$T" && find . -type f ! -name SHA256 -exec sha256sum {} + > SHA256)
  tar czf - -C "$T" . | $FV "mkdir -p $V && tar xzf - -C $V" && $FV "cd $V && sha256sum -c --quiet SHA256 && echo PUSH_OK" ;;
"pull cand"|"pull clips")
  bad=0; mkdir -p "$W/$2"
  $FV "cd $V && find $2 -type f ! -name '*.part*' -exec sha256sum {} +" < /dev/null 2>/dev/null | grep -E '^[0-9a-f]{64} ' > "$W/.remote" || { echo "nothing to pull"; exit 1; }
  while read -r h f; do
    [ -f "$W/$f" ] && [ "$(sha256sum < "$W/$f" | cut -c1-64)" = "$h" ] && continue
    mkdir -p "$(dirname "$W/$f")"; $FV "cat $V/$f" < /dev/null > "$W/$f.part" 2>/dev/null
    if [ "$(sha256sum < "$W/$f.part" | cut -c1-64)" = "$h" ]; then [ -f "$W/$f" ] && mv "$W/$f" "$W/$f.$(date +%s).bak"; mv "$W/$f.part" "$W/$f"; echo "PULLED $f"; else echo "SHA_MISMATCH $f"; bad=1; fi
  done < "$W/.remote"
  [ $bad = 0 ] && echo "ALL_PULLED $(wc -l < "$W/.remote") files verified"; exit $bad ;;
*) echo "push kf|ltx, or pull cand|clips" >&2; exit 2 ;;
esac
