#!/bin/bash
# Public structure files for atp_synthase.py. usage: fetch_data.sh DIR
set -e; mkdir -p "$1"; cd "$1"
for i in 6n2y 6n2z 6n30; do curl -sSf -o $i.cif.gz "https://files.rcsb.org/download/${i^^}.cif.gz"; done
curl -sSf -o 6n2y_opm.pdb https://opm-assets.storage.googleapis.com/pdb/6n2y.pdb
