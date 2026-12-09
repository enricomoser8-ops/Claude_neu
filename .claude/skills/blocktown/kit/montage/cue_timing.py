"""Times every shot on the voice: CUES of shots.py -> timing.json. Run it AFTER voice_edit.py.

python tools/montage/cue_timing.py videos/NN-name [--pad-end 0.2]

Inputs (video folder):
  script.txt   the text the voice REALLY says (bracketed [notes] and ElevenLabs [tags] are ignored, everything
               else counts as spoken: no comments outside brackets);
  words.json   word times of voice_final.wav (voice_edit.py);
  marks.json   (optional) where the inserted sounds land (voice_edit.py);
  shots.py     the CUES list, one entry per shot, in order:
                 CUES = [
                     ("In this town", 0.0),   # shot 1 starts on these words, offset 0.0 s
                     "Except",                 # offset chosen automatically
                     ("@BUZZ:1", -0.05),       # starts on the 1st inserted sound BUZZ (marks.json)
                     None,                     # cutaway: starts halfway through the previous shot
                 ]
               phrase = first words of the passage the shot shows, searched in script order;
               offset = seconds added to the word start (negative = the cut comes before the words); automatic
               offsets alternate before/after the words, so cuts never all fall exactly on sentence starts;
               optional `MIN_SHOT = 0.8` at the start of a line in shots.py overrides the shortest shot (s).
Outputs (video folder):
  timing.json  {"fps", "duration", "shots": {"1": {"start", "end", "frames"}, ...}}; frames add up exactly to
               the video length (no drift), and every shot has at least 12 frames;
  words.json   rewritten with the SCRIPT spelling and interpolated times for words Whisper misheard (subtitles);
               sound subtitles ({"sound": ...} entries) are kept, unless the script writes the same word (then
               the script word takes the sound's time).

--pad-end S adds S seconds to the last shot, so the video does not stop on the last breath. Re-run cue_timing.py
after any change of the voice; to render only an excerpt, add one extra CUE after it to bound the last shot.
"""
import argparse
import difflib
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

AUTO = [-0.32, 0.22, -0.18, 0.38, -0.45, 0.15, -0.25, 0.3]   # automatic offsets (cycled)
MIN_SHOT = 0.9                                              # shortest shot (s)


def load_cues(path):
    """Executes only the `CUES = [ ... ]` block of shots.py (the rest needs Blender)."""
    with open(path, encoding="utf-8") as f:
        src = f.read()
    i0 = src.index("CUES = [")
    ns = {}
    exec(src[i0:src.index("\n]", i0) + 2], ns)
    mm = re.search(r"^MIN_SHOT = ([0-9.]+)", src, re.M)
    return ns["CUES"], float(mm.group(1)) if mm else MIN_SHOT


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("video")
    ap.add_argument("--pad-end", type=float, default=0.0, help="extra seconds on the last shot")
    a_ = ap.parse_args()
    vdir = C.video_dir(a_.video)
    fps = int(C.load_studio()["video"]["fps"])
    words = C.read_json(os.path.join(vdir, "words.json"))
    marks = C.read_json(os.path.join(vdir, "marks.json"), [])
    sw = C.script_words(os.path.join(vdir, "script.txt"))
    a = [C.norm(x) for x in sw]
    b = [C.norm(x["w"]) for x in words]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    t0 = [None] * len(a)
    t1 = [None] * len(a)
    used = set()
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            t0[blk.a + k] = words[blk.b + k]["t0"]
            t1[blk.a + k] = words[blk.b + k]["t1"]
            used.add(blk.b + k)
    # a sound subtitle also written in the script ("BZZZZ.") takes the script spelling; others are kept as they are
    extra = [w for i, w in enumerate(words) if w.get("sound") and i not in used]
    known = [i for i, x in enumerate(t0) if x is not None]
    if not known:
        raise SystemExit("no script word found in words.json")
    for i in range(len(a)):                   # words Whisper misheard: time interpolated between neighbours
        if t0[i] is None:
            prev = max([k for k in known if k < i], default=None)
            nxt = min([k for k in known if k > i], default=None)
            if prev is None:
                t0[i], t1[i] = 0.0, t0[nxt]
            elif nxt is None:
                t0[i], t1[i] = t1[prev], t1[prev] + 0.3
            else:
                span = t0[nxt] - t1[prev]
                fr = (i - prev) / (nxt - prev)
                t0[i] = t1[prev] + span * (fr - 1 / (nxt - prev))
                t1[i] = t1[prev] + span * fr
    sw_t = [{"w": sw[i], "t0": round(t0[i], 3), "t1": round(t1[i], 3)} for i in range(len(a))]
    total = max([w["t1"] for w in words] + [m["t"] + m["dur"] for m in marks]) + 0.35 + a_.pad_end
    # ---- cues
    cues, min_shot = load_cues(os.path.join(vdir, "shots.py"))
    starts, pos, auto_k = [], 0, 0
    for c in cues:
        if c is None:
            starts.append(None)
            continue
        phrase, off = (c, None) if isinstance(c, str) else c
        if phrase.startswith("@"):
            snd, rank = phrase[1:].split(":")
            ms = [m for m in marks if m["sound"] == snd]
            if len(ms) < int(rank):
                raise SystemExit(f"sound not found in marks.json: {phrase}")
            starts.append(ms[int(rank) - 1]["t"] + (off if off is not None else -0.12))
            continue
        tg = [C.norm(x) for x in phrase.split() if C.norm(x)]
        found = next((j for j in range(pos, len(a) - len(tg) + 1) if a[j:j + len(tg)] == tg), None)
        if found is None:
            raise SystemExit(f"cue not found in script.txt (after word {pos}): {phrase!r}")
        if off is None:
            off = AUTO[auto_k % len(AUTO)]
            auto_k += 1
        starts.append(sw_t[found]["t0"] + off)
        pos = found + 1
    starts[0] = 0.0
    for i, s in enumerate(starts):
        if s is None:
            nxt = next((x for x in starts[i + 1:] if x is not None), total)
            starts[i] = (starts[i - 1] + nxt) / 2
    for i in range(1, len(starts)):       # never a too-short or backwards shot
        starts[i] = max(starts[i], starts[i - 1] + min_shot)
    shots, acc = {}, 0
    for i, s in enumerate(starts):
        end = starts[i + 1] if i + 1 < len(starts) else total
        n = max(12, round(end * fps) - acc)
        shots[str(i + 1)] = {"start": round(acc / fps, 3), "end": round(end, 3), "frames": n}
        acc += n
    C.write_json(os.path.join(vdir, "timing.json"), {"fps": fps, "duration": round(total, 3), "shots": shots})
    C.write_json(os.path.join(vdir, "words.json"), sorted(sw_t + extra, key=lambda w: w["t0"]), indent=0)
    short = [k for k, v in shots.items() if v["frames"] < 36]
    print(f"{len(known)}/{len(a)} script words aligned; {len(shots)} shots, {acc} frames, {total:.1f} s"
          + (f"; short shots (< 1.2 s): {', '.join(short)}" if short else ""))


if __name__ == "__main__":
    main()
