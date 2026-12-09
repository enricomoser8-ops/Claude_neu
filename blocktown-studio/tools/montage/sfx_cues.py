"""Sound effects placed on WORDS (written before the voice exists) -> sfx.json for assemble.py.

python tools/montage/sfx_cues.py videos/NN-name

Input (video folder): sfx_cues.json
  {"hits": [{"file": "assets/sounds/door_creak.mp3", "at": "word or phrase" | "@BUZZ:1" | 12.5 | "end",
             "occ": 1, "off": 0.0, "gain_db": -30, "dur": 2.0}],
   "beds": [{"file": "assets/sounds/fridge_hum.wav", "from": "word" | 0 | "@BUZZ:1", "to": "word" | 40.7 | "end",
             "gain_db": -27, "loop": 3.1}]}
  hits: one sound at a word (occ = which occurrence, off = seconds added), at an inserted sound ("@NAME:k",
        marks.json), or at a time in seconds; "dur" cuts it (0.35 s fade-out);
  beds: a sound repeated every `loop` seconds between two points (a vibration, an alarm that lasts...).
        Not for background ambience or music under the whole video: keep the voice alone and clear.
  Words are searched in words.json (after cue_timing.py, so with the script spelling).
  Levels: effects sit well under the voice (about -26 to -38 dB here); creaks and squeaks even lower.
Output (video folder): sfx.json = [{"file", "t", "gain_db", "dur"?}] sorted by time; missing files are listed.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("video")
    vdir = C.video_dir(ap.parse_args().video)
    cues = C.read_json(os.path.join(vdir, "sfx_cues.json"))
    words = C.read_json(os.path.join(vdir, "words.json"))
    marks = C.read_json(os.path.join(vdir, "marks.json"), [])
    total = C.read_json(os.path.join(vdir, "timing.json"))["duration"]
    nw = [C.norm(w["w"]) for w in words]

    def when(at, occ=1):
        if isinstance(at, (int, float)):
            return float(at)
        if at == "end":
            return total
        if at.startswith("@"):
            snd, rank = at[1:].split(":")
            ms = [m for m in marks if m["sound"] == snd]
            if len(ms) < int(rank):
                raise SystemExit(f"sound not found in marks.json: {at}")
            return ms[int(rank) - 1]["t"]
        tg = [C.norm(x) for x in at.split() if C.norm(x)]
        found = 0
        for j in range(len(nw) - len(tg) + 1):
            if nw[j:j + len(tg)] == tg:
                found += 1
                if found == occ:
                    return words[j]["t0"]
        raise SystemExit(f"word not found for a sound effect: {at!r} #{occ}")

    out = []
    for b in cues.get("beds", []):
        t, t_end = when(b.get("from", 0)), when(b.get("to", "end"))
        loop = float(b.get("loop", 16.5))
        while t < t_end - 0.5:
            e = {"file": b["file"], "t": round(t, 3), "gain_db": b.get("gain_db", -27)}
            if t + loop > t_end:
                e["dur"] = round(t_end - t, 3)
            out.append(e)
            t += loop
    for h in cues.get("hits", []):
        e = {"file": h["file"], "t": round(max(0.0, when(h["at"], h.get("occ", 1)) + h.get("off", 0.0)), 3),
             "gain_db": h.get("gain_db", -10)}
        if "dur" in h:
            e["dur"] = h["dur"]
        out.append(e)
    missing = sorted({e["file"] for e in out if not os.path.exists(C.resolve(e["file"], vdir))})
    C.write_json(os.path.join(vdir, "sfx.json"), sorted(out, key=lambda e: e["t"]), indent=0)
    print(f"sfx.json: {len(out)} sounds" + (f"; MISSING FILES: {missing}" if missing else ""))


if __name__ == "__main__":
    main()
