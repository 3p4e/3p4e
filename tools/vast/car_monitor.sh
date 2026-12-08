#!/bin/bash
# Car clips monitor (box 64602564, ssh6.vast.ai:22412)
# Incremental pull every 15 min; detects RENDER_DONE; exits when render complete.
KEY=/root/.ssh/vast_recovery_64602564
DEST=/a0/usr/projects/vast/media/car_clips_render
LOG=$DEST/monitor.log
SSHO="-i $KEY -o StrictHostKeyChecking=no -o ConnectTimeout=10 -o BatchMode=yes -p 22412"
echo "$(date -u +%FT%TZ) MONITOR_START" >> $LOG
while true; do
  BOX_COUNT=$(timeout 20 ssh $SSHO root@ssh6.vast.ai 'ls /workspace/car/out/*.mp4 2>/dev/null | wc -l' 2>/dev/null | tail -1)
  DONE=$(timeout 20 ssh $SSHO root@ssh6.vast.ai 'test -f /workspace/car/RENDER_DONE && echo YES || echo NO' 2>/dev/null | tail -1)
  LOCAL_COUNT=$(ls $DEST/*.mp4 2>/dev/null | wc -l)
  if [ -z "$BOX_COUNT" ]; then
    echo "$(date -u +%FT%TZ) SSH_UNREACHABLE local=$LOCAL_COUNT" >> $LOG
  else
    NEWPULL=0
    for f in $(timeout 20 ssh $SSHO root@ssh6.vast.ai 'ls /workspace/car/out/' 2>/dev/null | grep '\.mp4$'); do
      if [ ! -f "$DEST/$f" ]; then
        timeout 40 scp $SSHO "root@ssh6.vast.ai:/workspace/car/out/$f" $DEST/ >/dev/null 2>&1 && NEWPULL=$((NEWPULL+1)) || echo "$(date -u +%FT%TZ) PULL_FAIL $f" >> $LOG
        sleep 3
      fi
    done
    LOCAL_COUNT=$(ls $DEST/*.mp4 2>/dev/null | wc -l)
    echo "$(date -u +%FT%TZ) box=$BOX_COUNT local=$LOCAL_COUNT new=$NEWPULL done=${DONE:-NO}" >> $LOG
    if [ "$DONE" = "YES" ]; then
      echo "$(date -u +%FT%TZ) RENDER_COMPLETE box=$BOX_COUNT local=$LOCAL_COUNT" >> $LOG
      echo "RENDER_COMPLETE $BOX_COUNT clips at $(date -u +%FT%TZ)" > $DEST/RENDER_COMPLETE.txt
      break
    fi
  fi
  sleep 900
done
