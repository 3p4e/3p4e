#!/bin/bash
# go_kf.sh: portraits -> Vasilisa's outfits from her own portrait -> first frames (hardest shots first). Existing pictures are kept: to redo one, delete its file and start this again.
export PATH=/venv/main/bin:$PATH; cd /workspace/vas; mkdir -p sheets
take() { for f in cand/sheets/*_*.png; do n=$(basename "$f" .png); n=${n%_*}; [ -f "sheets/$n.png" ] || cp "$f" "sheets/$n.png"; done; }
while pgrep -f "python run_kf.py" >/dev/null; do sleep 2; done
python3 run_kf.py sheets; take; python3 run_kf.py sheets; take
python3 run_kf.py keyframes --only S27,S20,S36,S22,S38
[ -f HOLD ] && { echo HELD; exit; }
python3 run_kf.py keyframes; echo GO_KF_DONE
