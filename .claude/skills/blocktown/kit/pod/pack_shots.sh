#!/bin/bash
# Packs every fully rendered shot into a small video (x264 crf 12, visually lossless) to bring it back fast.
#   cd /workspace/project && bash tools/pod/pack_shots.sh videos/07-name hq
# Output renders/<name>/<quality>/clips/shotNN.mp4 ; incomplete shots are skipped, existing clips are kept:
# after re-rendering a shot, delete its clip first (on EVERY pod that has one, or an old clip comes back).
cd "${PROJ:-/workspace/project}" || exit 1
. tools/pod/lib.sh
V=${1:?video folder}; Q=${2:-hq}
R=renders/$(render_name "$V")/$Q
mkdir -p "$R/clips"
python3 - "$V" "$R" <<'PY'
import json, os, subprocess, sys
V, R = sys.argv[1], sys.argv[2]
T = json.load(open(os.path.join(V, "timing.json")))
fps = str(T.get("fps", 30))
for k, v in sorted(T["shots"].items(), key=lambda kv: int(kv[0])):
    d = os.path.join(R, "shot%02d" % int(k))
    n = int(v["frames"])
    have = len([f for f in os.listdir(d) if f.endswith(".png")]) if os.path.isdir(d) else 0
    if have < n:
        print("shot", k, "incomplete:", have, "/", n)
        continue
    out = os.path.join(R, "clips", "shot%02d.mp4" % int(k))
    if os.path.exists(out):
        continue
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", fps, "-i", os.path.join(d, "%04d.png"),
                    "-frames:v", str(n), "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p",
                    out], check=True)
    print("clip", k, n)
PY
