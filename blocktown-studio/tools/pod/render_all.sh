#!/bin/bash
# Renders the shots of a video on the pod in W parallel Blender processes of BT threads each.
#   cd /workspace/project && BT=4 W=6 setsid nohup bash tools/pod/render_all.sh videos/07-name assets/blender/X.blend hq [1-12,15] > render.log 2>&1 &
# quality: preview | final | hq ; shot list: "1-53", "3,7,12" (default: every shot of timing.json).
# Shots are dealt round robin, one Blender process per worker (the world is loaded once per worker).
# ALWAYS set BT=4 and W=<allowed cores/4> (setup.sh prints it): on machines with hundreds of cores, Blender
# without -t starts hundreds of threads and one frame takes 77 s instead of 2 s.
# RESUME=1: only the missing frames of each shot (shot interrupted or started on another pod).
# Output renders/<name>/<quality>/shotNN/####.png ; logs render_w*.log ; at the end: render_done.txt
# Stop: pkill -x blender (never pkill -f blender: it also matches your own ssh/bash command lines).
cd "${PROJ:-/workspace/project}" || exit 1
. tools/pod/lib.sh
V=${1:?video folder}; BLEND=${2:?world .blend}; Q=${3:-hq}
SHOTS=$(shot_list "$V" "${4:-}") || exit 1
W=${W:-3}
rm -f render_done.txt render_w*.log
for w in $(seq 0 $((W-1))); do
  L=$(worker_list $w $W $SHOTS); [ -z "$L" ] && continue
  nohup ${BLENDER:-blender} ${BT:+-t $BT} -b "$BLEND" -P tools/blender/render_shot.py -- --video "$V" --shots $L --quality $Q > render_w$w.log 2>&1 &
done
wait
grep -h "Traceback\|Error" render_w*.log | head -20
echo ALLDONE > render_done.txt
