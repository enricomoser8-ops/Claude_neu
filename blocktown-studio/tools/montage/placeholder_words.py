"""Placeholder word times from script.txt, until the real voice is there (then voice_edit.py writes words.json).

python tools/montage/placeholder_words.py videos/NN-name

Each word lasts 0.08 s + 0.04 s per letter (at most 1.2 s), 0.05 s gap after a comma, 0.14 s after . ? !
(the same rhythm as the cut voices, about 3.6 words/s). Then run cue_timing.py for timing.json.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402


def main():
    vdir = C.video_dir(sys.argv[1])
    t = 0.0
    out = []
    for w in C.script_words(os.path.join(vdir, "script.txt")):
        letters = sum(ch.isalnum() for ch in w)
        d = min(1.2, 0.08 + 0.04 * letters)
        out.append({"w": w, "t0": round(t, 2), "t1": round(t + d, 2)})
        t += d + (0.14 if w[-1] in ".?!" else 0.05 if w[-1] in ",;" else 0.0)
    with open(os.path.join(vdir, "words.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=0)
    print(f"{len(out)} words, {out[-1]['t1']:.1f} s ({len(out) / out[-1]['t1']:.2f} words/s)")


if __name__ == "__main__":
    main()
