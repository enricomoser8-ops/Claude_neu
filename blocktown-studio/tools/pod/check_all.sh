#!/bin/bash
# The shot checker (tools/blender/check_shots.py) on the pod, BEFORE the render, in W parallel processes.
#   cd /workspace/project && BT=4 W=6 setsid nohup bash tools/pod/check_all.sh videos/07-name assets/blender/X.blend [shots] > check.log 2>&1 &
# NOLIGHT=1: skip the light thumbnails (faster).
# Result: check.txt = every alert sorted by shot ("CHECK" lines), then one summary per shot ("CHECKSHOT" lines),
# then any Python error; thumbnails in renders/<name>/check/ ; at the end: check_done.txt
# Fix every alert (or explain it) before rendering: a render costs far more than a check.
cd "${PROJ:-/workspace/project}" || exit 1
. tools/pod/lib.sh
V=${1:?video folder}; BLEND=${2:?world .blend}
SHOTS=$(shot_list "$V" "${3:-}") || exit 1
W=${W:-6}
EXTRA=""; [ -n "${NOLIGHT:-}" ] && EXTRA="--no-light"
rm -f check_done.txt check_w*.log
for w in $(seq 0 $((W-1))); do
  L=$(worker_list $w $W $SHOTS); [ -z "$L" ] && continue
  nohup ${BLENDER:-blender} ${BT:+-t $BT} -b "$BLEND" -P tools/blender/check_shots.py -- --video "$V" --shots $L $EXTRA \
    > check_w$w.log 2>&1 &
done
wait
{
  grep -h "^CHECK " check_w*.log | sort -k2,2n -k3,3n
  echo "---"
  grep -h "^CHECKSHOT" check_w*.log | sort -k2,2n
  grep -h -B2 -A8 "Traceback\|Error" check_w*.log | head -60
} > check.txt
echo ALLDONE > check_done.txt
