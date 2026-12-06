#!/bin/bash
# Launcher (kept in a file so the ssh command line never contains the watchdog path - see tools/VAST_SSH.md lesson 9)
for p in $(pgrep -f "/workspace/watchdog.sh"); do kill $p; done
nohup /workspace/watchdog_until.sh > /dev/null 2>&1 &
nohup /workspace/carkf/run_carkf.sh > /dev/null 2>&1 &
sleep 2; pgrep -af "watchdog|run_carkf" | cut -c1-120
