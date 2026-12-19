#!/bin/bash
# 2026-11-19: shared case pool for the local server (NP=6) and the desktop (NP=16), so neither sits idle.
# general worker: W = local|local2|desktop|desktop2 (a second worker on the same machine runs alongside the first), 2026-11-19
# usage: dispatch.sh local|desktop [container-to-wait-for]
#   pool: dispatch_pending.txt (one case per line, popped under flock). local never takes you_* (1.5 M cells);
#   desktop takes you_* first, then anything. Desktop runs are started detached there (setsid) and polled,
#   so a dropped ssh does not kill the run; results (postProcessing, log.*, case_meta.json, run.out) are copied back.
cd "$(dirname "$0")"
W=$1; WAIT=$2; LOG=dispatch.log; POOL=dispatch_pending.txt
D=$CFD_REMOTE; R=${CFD_REMOTE_DIR:-thermocfd}   # desktop: export CFD_REMOTE=user@host (ssh login), CFD_REMOTE_DIR = case folder there (relative to its home or absolute)
case $W in desktop*) [ -n "$D" ] || { echo "set CFD_REMOTE=user@host for desktop runs" >&2; exit 1; };; esac
log() { echo "$(date -u +%FT%TZ) [$W] $*" >> $LOG; }
pop() {  # print and remove the next case this worker may take
  exec 9>$POOL.lock; flock 9
  local c=""
  if [ "${W%2}" = desktop ]; then c=$(grep -m1 '^you_' $POOL); [ -z "$c" ] && c=$(head -1 $POOL)
  else c=$(grep -m1 -v '^you_' $POOL); fi
  [ -n "$c" ] && grep -vx "$c" $POOL > $POOL.tmp && mv $POOL.tmp $POOL
  flock -u 9; echo "$c"
}
fetch() { rsync -a --include='postProcessing/***' --include='log.*' --include='case_meta.json' --include='run.out' --exclude='*' $D:$R/$1/ $2/; }
where() { ls -d */"$1" 2>/dev/null | head -1; }   # 11-25: cases sit in cfd/<topic>/<case>; pool lines stay bare case names
if [ -n "$WAIT" ]; then
  log "waiting for running $WAIT"
  if [ "${W%2}" = local ]; then podman wait $WAIT > /dev/null 2>&1
  else until ssh -o ConnectTimeout=10 $D "! podman ps -q --filter id=$WAIT | grep -q ." 2>/dev/null; do sleep 120; done; fi
  log "running case finished"
fi
while true; do
  c=$(pop); [ -z "$c" ] && { log "pool empty, worker done"; break; }
  p=$(where "$c"); [ -z "$p" ] && { log "skip $c: no cfd/*/$c"; continue; }
  log "start $p"
  if [ "${W%2}" = local ]; then
    NP=6 ./$p/run_podman.sh > $p/run.out 2>&1
  else
    until rsync -a --exclude='processor*' $p/ $D:$R/$c/; do sleep 120; done
    ssh $D "cd $R; rm -f $c/DONE; setsid nohup bash -c 'NP=16 ./$c/run_podman.sh > $c/run.out 2>&1; touch $c/DONE' > /dev/null 2>&1 < /dev/null &"
    until ssh -o ConnectTimeout=10 $D "test -f $R/$c/DONE" 2>/dev/null; do sleep 120; done
    until fetch $c $p; do sleep 120; done
  fi
  log "end $p: $(tail -1 $p/run.out) $(grep '^Time =' $p/log.cht | tail -1)"
done
