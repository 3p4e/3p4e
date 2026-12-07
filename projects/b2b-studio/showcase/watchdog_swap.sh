#!/bin/bash
# Swap in the updated watchdog (launcher in a file: the ssh command line must not contain the killed pattern)
for p in $(pgrep -f "watchdog_until.sh"); do kill $p; done
nohup /workspace/watchdog_until.sh > /dev/null 2>&1 &
sleep 1; pgrep -af watchdog | cut -c1-80; grep "^UP=" /workspace/watchdog_until.sh
