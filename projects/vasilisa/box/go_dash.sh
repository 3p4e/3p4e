#!/bin/bash
# go_dash.sh: waits for the first frames, then paints the pictures of the two style dashboards (fast mode)
export PATH=/venv/main/bin:$PATH; cd /workspace/vas
while pgrep -f "^bash go_kf.sh" >/dev/null; do sleep 5; done
python3 run_kf.py base && python3 run_kf.py settings; python3 run_kf.py drawing_styles; echo GO_DASH_DONE
