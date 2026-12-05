#!/bin/bash
L(){ echo "$(date +%T) $*" >> /workspace/showcase.log; }
export PATH=/venv/main/bin:$PATH; cd /workspace/showcase; mkdir -p refs cut
python3 cut_showcase.py out /workspace/ace_sc refs cut sec_yacht sec_whisky sec_evcharge sec_hotel sec_perfume sec_insurance > /workspace/cut_1205.log 2>&1
L CUT_DONE $? $(ls cut/*.mp4 2>/dev/null | wc -l)
