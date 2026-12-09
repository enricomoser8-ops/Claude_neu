"""Joins the per-shot clips into one images-only video, checking every clip's frame count against timing.json.

python tools/montage/join_clips.py videos/NN-name [--quality hq] [--out NN-name_images.mp4]

Input : renders/<name>/<quality>/clips/shotNN.mp4 (pack_shots.sh on the pod, or render_local.py), timing.json.
Output: videos/NN-name/<name>_images.mp4 (stream copy, no re-compression). Keep it: assemble.py --video-src
        re-edits sound and subtitles from it without any render.
Before joining, look at each clip IN MOTION (or a contact sheet:
  ffmpeg -i shot07.mp4 -vf "fps=5,scale=240:-1,tile=6x2" -frames:v 1 sheet.jpg ) and re-render the bad shots.
"""
import argparse
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402


def frame_count(path):
    p = subprocess.run([C.ffmpeg(), "-hide_banner", "-i", path, "-map", "0:v", "-c", "copy", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.findall(r"frame=\s*(\d+)", p.stderr)
    return int(m[-1]) if m else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("video")
    ap.add_argument("--quality", default="hq")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    vdir = C.video_dir(a.video)
    name = C.video_name(vdir)
    shots = C.read_json(os.path.join(vdir, "timing.json"))["shots"]
    cdir = os.path.join(C.ROOT, "renders", name, a.quality, "clips")
    bad, files = [], []
    for k in sorted(shots, key=int):
        f = os.path.join(cdir, f"shot{int(k):02d}.mp4")
        n = int(shots[k]["frames"])
        got = frame_count(f) if os.path.exists(f) else 0
        if got != n:
            bad.append(f"shot {k}: {got} frames, timing.json says {n}" + ("" if got else " (missing)"))
        files.append(f)
    if bad:
        raise SystemExit("cannot join:\n  " + "\n  ".join(bad))
    lst = os.path.join(cdir, "_list.txt")
    with open(lst, "w", encoding="utf-8") as fh:
        fh.writelines(f"file '{f.replace(os.sep, '/')}'\n" for f in files)
    out = os.path.join(vdir, a.out or f"{name}_images.mp4")
    subprocess.run([C.ffmpeg(), "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    "-movflags", "+faststart", out], check=True)
    print(f"OK {out}: {len(files)} shots, {C.duration(out):.2f} s")


if __name__ == "__main__":
    main()
