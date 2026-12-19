#!/bin/bash
# 2026-11-19: cases moved from the desktop queue; run here with NP=6.
cd "$(dirname "$0")"
LOG=queueJ.log
for c in "$@"; do
  p=$(ls -d */"$c" 2>/dev/null | head -1); c=${p:-$c}   # 11-25: cfd/<topic>/<case>
  echo "$(date -u +%FT%TZ) start $c" >> $LOG
  NP=6 ./$c/run_podman.sh > $c/run.out 2>&1
  echo "$(date -u +%FT%TZ) end $c: $(tail -1 $c/run.out) $(grep "^Time =" $c/log.cht | tail -1)" >> $LOG
done
echo "$(date -u +%FT%TZ) QUEUE_DONE" >> $LOG
