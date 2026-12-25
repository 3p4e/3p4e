#!/bin/bash
# make_onstart.sh <warn_minutes> <destroy_minutes> > onstart_filled.sh     then: vast_box.py create <offer> onstart_filled.sh <disk>
[[ "$1" =~ ^[0-9]+$ && "$2" =~ ^[0-9]+$ && "$2" -gt "$1" ]] || { echo "usage: make_onstart.sh <warn_min> <destroy_min>, destroy later than warn" >&2; exit 2; }
sed "s/__UP__/$1/; s/__END__/$2/" "$(dirname "$0")/../box/onstart.sh"
