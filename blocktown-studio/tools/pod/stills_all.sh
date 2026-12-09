#!/bin/bash
# One still per shot (middle of the shot), to validate framing and light before the full render.
#   cd /workspace/project && BT=4 W=6 setsid nohup bash tools/pod/stills_all.sh videos/07-name assets/blender/X.blend hq [shots] > stills.log 2>&1 &
# Output renders/<name>/<quality>/shotNN.png ; logs stills_w*.log ; at the end: stills_done.txt
cd "${PROJ:-/workspace/project}" || exit 1
. tools/pod/lib.sh
V=${1:?video folder}; BLEND=${2:?world .blend}; Q=${3:-hq}
SHOTS=$(shot_list "$V" "${4:-}") || exit 1
W=${W:-3}
rm -f stills_done.txt stills_w*.log
for w in $(seq 0 $((W-1))); do
  L=$(worker_list $w $W $SHOTS); [ -z "$L" ] && continue
  nohup ${BLENDER:-blender} ${BT:+-t $BT} -b "$BLEND" -P tools/blender/render_shot.py -- --video "$V" --shots $L --quality $Q --still > stills_w$w.log 2>&1 &
done
wait
echo ALLDONE > stills_done.txt
