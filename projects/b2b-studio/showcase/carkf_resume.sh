#!/bin/bash
# Resume after the paint refs (09:58): green + purple refs set aside and redone with a new seed; fv02 s2-s5 (mixed photos) set aside
cd /workspace/carkf; mkdir -p refs/foton/_rejected kf/fv02_nokjen_grad/_old
mv refs/foton/v9_green.png refs/foton/v9_purple.png refs/foton/_rejected/ 2>/dev/null
for s in 2 3 4 5; do mv kf/fv02_nokjen_grad/fv02_nokjen_grad_s$s.png kf/fv02_nokjen_grad/_old/ 2>/dev/null; done
[ -d kf/fv03_reka ] && mv kf/fv03_reka kf/_old_fv03_reka
nohup /workspace/carkf/run_carkf.sh > /dev/null 2>&1 &
( SEED=23 /venv/main/bin/python paint_refs.py refs/foton green purple > /workspace/paint3.log 2>&1; echo "$(date +%T) PAINT_REFS2_DONE" >> /workspace/showcase.log ) > /dev/null 2>&1 &
sleep 1; pgrep -af "run_carkf|kf_o1|paint_refs" | cut -c1-90
