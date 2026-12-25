#!/bin/bash
# make_onstart.sh kf|ltx <warn_minutes> <destroy_minutes> > onstart_filled.sh     then: vast_box.py create <offer> onstart_filled.sh <disk>
case "$1" in kf|ltx) ;; *) echo "usage: make_onstart.sh kf|ltx <warn_min> <destroy_min>" >&2; exit 2;; esac
[[ "$2" =~ ^[0-9]+$ && "$3" =~ ^[0-9]+$ && "$3" -gt "$2" ]] || { echo "destroy_min must be a number larger than warn_min" >&2; exit 2; }
sed "s/__ROLE__/$1/; s/__UP__/$2/; s/__END__/$3/" "$(dirname "$0")/../box/onstart.sh"
