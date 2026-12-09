#!/bin/bash
# ONE shot spread frame by frame over W processes (render_all.sh gives a whole shot to one process: when a single
# long shot is left, this finishes it W times faster).
#   cd /workspace/project && W=6 BT=4 setsid nohup bash tools/pod/render_split.sh videos/07-name assets/blender/X.blend 12 hq > split.log 2>&1 &
# Each process renders one frame in W (SPLIT="k/W", read by render_shot.py). The shot folder is emptied first.
# Logs split_w*.log ; at the end: split_done.txt
cd "${PROJ:-/workspace/project}" || exit 1
. tools/pod/lib.sh
V=${1:?video folder}; BLEND=${2:?world .blend}; SHOT=${3:?shot number}; Q=${4:-hq}
W=${W:-6}
rm -f split_done.txt split_w*.log
rm -rf "renders/$(render_name "$V")/$Q/shot$(printf %02d "$SHOT")"
for w in $(seq 0 $((W-1))); do
  SPLIT="$w/$W" nohup ${BLENDER:-blender} -t ${BT:-4} -b "$BLEND" -P tools/blender/render_shot.py -- --video "$V" --shots "$SHOT" --quality $Q > split_w$w.log 2>&1 &
done
wait
echo ALLDONE > split_done.txt
