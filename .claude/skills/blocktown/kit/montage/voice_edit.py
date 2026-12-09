"""Step 2 of the voice: tighten the silences, final speed-up, optional sounds placed on words.

python tools/montage/voice_edit.py videos/NN-name [--speed 1.13] [--pitch 0] [--out voice_final.wav] [--audio-only]

Inputs (video folder):
  voice.mp3, voice.json      made by voice_prep.py (Whisper word timestamps of voice.mp3);
  voice_edit.json (optional) {"speed": 1.13, "max_gap": 0.18, "nearest_silence": false,
                              "drop": ["Exact sentence to remove from the voice."]}
                             speed / max_gap default to studio.json "voice"; "drop" removes whole passages (words
                             as Whisper heard them) without asking for a new voice;
  sound_rules.json (optional) sounds put INTO the voice track, at a word:
    {"sounds": {"BUZZ": {"file": "assets/sounds/buzz.wav", "gain_db": -4, "attacks": [0.05], "label": "BZZZ..."}},
     "rules":  [{"action": "replace", "word": "buzz", "occ": 1, "sound": "BUZZ"}]}
    sound  : file (relative to the video folder or the project root), gain_db, attacks = times (s from the start
             of the file) where a subtitle word pops, label = that subtitle ("WORD", a list with one per attack,
             or null for no subtitle);
    rule   : action  "replace" = the spoken word is cut out and the sound takes its place (write a short stand-in
                                 word in the ElevenLabs text, e.g. "Us!", and replace it);
                     "after"   = the sound is inserted in the silence after the word (the voice waits for it);
                     "under"   = the sound is mixed under the voice from the start of the word (no shift);
             word    = one word as Whisper writes it (case and punctuation ignored); "aliases": other spellings;
             occ     = which occurrence of the word (1 = first);
             span    = replace: number of consecutive words replaced (default 1);
             max_dur = cut the sound to this length (s, 0.35 s fade-out);
             pre     = replace: silence kept before the sound (s; default: half of the real silence);
                       after: silence before the sound (default 0.08); under: offset of the sound (negative = earlier);
             post    = after: silence after the sound (default 0.12);
             nearest = override "nearest_silence" for this rule.
Outputs (video folder):
  voice_final.wav  the finished voice track (voice + inserted sounds), used by assemble.py;
  words.json       [{"w", "t0", "t1"}] word times in voice_final.wav (+ {"w": label, "sound": NAME} entries for
                   sound subtitles); cue_timing.py then rewrites the words with the script spelling;
  marks.json       [{"sound", "t", "dur", "word", "under"?}] where each sound lands (cue "@NAME:k" in shots.py).

--pitch N      raise (or lower) the voice only by N semitones, same duration and timings (sounds untouched):
               to re-pitch a finished video, run it with --audio-only so words.json / marks.json are kept.

Pitfalls:
  - Whisper often places words 0.1-0.2 s late: every cut is made in the middle of a REAL silence (energy below
    -42 dB), never on Whisper's times, so no word gets clipped and there is no click.
  - In long passages without punctuation Whisper drifts (+-0.3 s): "nearest_silence": true picks the silence nearest
    to the word, but it ignores silences shorter than 0.1 s; if a word disappears, set "nearest": false on that rule.
  - An "after" rule stops the voice for the whole sound: for a short accent under a sentence (a coin, a ding) use
    "under", or better a hit in sfx_cues.json.
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

SR = C.SR
NEAREST = [False]


def silent_runs(voice, thr=-42.0, min_len=0.05):
    """Real silences of the voice (10 ms frames under thr dB): [(start, end)] in s."""
    m = voice.mean(1)
    hop = SR // 100
    n = len(m) // hop
    e = 20 * np.log10(np.sqrt((m[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    runs, i = [], 0
    while i < n:
        if e[i] < thr:
            j = i
            while j < n and e[j] < thr:
                j += 1
            if (j - i) / 100 >= min_len:
                runs.append((i / 100, j / 100))
            i = j
        else:
            i += 1
    return runs


def run_before(runs, t):
    """Silence just before a word that starts (according to Whisper) at t."""
    if NEAREST[0]:
        c = [r for r in runs if r[1] - r[0] >= 0.1 and r[0] <= t + 0.35]
        return min(c, key=lambda r: abs(r[1] - t)) if c else (max(0.0, t - 0.05), t)
    c = [r for r in runs if r[1] <= t + 0.06]
    return c[-1] if c else (max(0.0, t - 0.05), t)


def run_after(runs, t):
    """Silence just after a word that ends (according to Whisper) at t."""
    if NEAREST[0]:
        c = [r for r in runs if r[1] - r[0] >= 0.1 and r[1] >= t - 0.35]
        return min(c, key=lambda r: abs(r[0] - t)) if c else (t, t + 0.05)
    c = [r for r in runs if r[0] >= t - 0.12]
    return c[0] if c else (t, t + 0.05)


def tighten(voice, words, cfg):
    """Pass 1: remove "drop" passages and shorten every silence longer than max_gap. Returns voice and words."""
    runs = silent_runs(voice)
    cuts = []
    for phrase in cfg.get("drop", []):
        seq = [C.norm(x) for x in phrase.split() if C.norm(x)]
        k = next((i for i in range(len(words)) if [C.norm(w["w"]) for w in words[i:i + len(seq)]] == seq), None)
        if k is None:
            raise SystemExit(f"passage to drop not found in voice.json: {phrase}")
        rb, ra = run_before(runs, words[k]["t0"]), run_after(runs, words[k + len(seq) - 1]["t1"])
        a, b = (rb[0] + rb[1]) / 2, (ra[0] + ra[1]) / 2
        cuts.append((a, b, set(range(k, k + len(seq)))))
        print(f"dropped \"{phrase}\": {a:.2f}-{b:.2f} s")
    mg = cfg.get("max_gap")
    if mg:
        for r0, r1 in runs:
            if r1 - r0 > mg and not any(a - 0.01 <= r0 <= b + 0.01 or a - 0.01 <= r1 <= b + 0.01 for a, b, _ in cuts):
                cuts.append((r0 + mg / 2, r1 - mg / 2, set()))
    cuts.sort(key=lambda c: c[0])
    pieces, cur = [], 0
    for a, b, _ in cuts:
        pieces.append(voice[int(cur * SR):int(a * SR)])
        cur = b
    pieces.append(voice[int(cur * SR):])
    f = int(0.004 * SR)
    for p in pieces:                      # 4 ms fades (cuts are in silence anyway: no click)
        if len(p) > 2 * f:
            p[:f] *= np.linspace(0, 1, f)[:, None]
            p[-f:] *= np.linspace(1, 0, f)[:, None]
    gone = set().union(*[c[2] for c in cuts]) if cuts else set()

    def mp(t):
        d = 0.0
        for a, b, _ in cuts:
            if t >= b:
                d += b - a
            elif t > a:
                return a - d
        return t - d

    new = [dict(w, t0=mp(w["t0"]), t1=mp(w["t1"])) for i, w in enumerate(words) if i not in gone]
    out = np.concatenate(pieces)
    print(f"silences tightened to {mg} s: {len(voice) / SR:.2f} s -> {len(out) / SR:.2f} s")
    return out, new


def load_sound(vdir, snd, name):
    if name not in snd:
        raise SystemExit(f"sound_rules.json: sound {name!r} is not defined in \"sounds\"")
    s = snd[name]
    path = C.resolve(s["file"], vdir)
    if not os.path.exists(path):
        raise SystemExit(f"sound file not found: {s['file']}")
    return C.load_audio(path) * (10 ** (float(s.get("gain_db", 0.0)) / 20)), s.get("attacks", []), s.get("label")


def main():
    st = C.load_studio()["voice"]
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("video")
    ap.add_argument("--speed", type=float, default=None, help="final speed-up (default: voice_edit.json, studio.json)")
    ap.add_argument("--pitch", type=float, default=0.0, help="extra semitones on the voice only, same timing")
    ap.add_argument("--out", default="voice_final.wav")
    ap.add_argument("--audio-only", action="store_true", help="write the wav only, keep words.json and marks.json")
    args = ap.parse_args()
    vdir = C.video_dir(args.video)
    cfg = {"speed": st["speed"], "max_gap": st["max_gap"]}
    cfg.update(C.read_json(os.path.join(vdir, "voice_edit.json"), {}))
    speed = args.speed or float(cfg["speed"])
    NEAREST[0] = bool(cfg.get("nearest_silence"))
    # faster without changing the pitch; inserted sounds keep their own speed
    voice = C.load_audio(os.path.join(vdir, "voice.mp3"), f"atempo={speed}")
    wj = C.read_json(os.path.join(vdir, "voice.json"))
    words = [{"w": w["word"].strip(), "t0": float(w["start"]) / speed, "t1": float(w["end"]) / speed}
             for s in wj["segments"] for w in s.get("words", [])]
    voice, words = tighten(voice, words, cfg)
    runs = silent_runs(voice)
    sr_cfg = C.read_json(os.path.join(vdir, "sound_rules.json"), {})
    sounds, rules = sr_cfg.get("sounds", {}), sr_cfg.get("rules", [])

    # 1) find the words
    events = []
    for r in rules:
        act, target, rank, snd = r["action"], C.norm(r["word"]), int(r.get("occ", 1)), r["sound"]
        if act not in ("replace", "after", "under"):
            raise SystemExit(f"unknown action {act!r} (replace, after, under)")
        names = {target} | {C.norm(x) for x in r.get("aliases", [])}
        span = int(r.get("span", 1))
        k = [i for i, w in enumerate(words) if C.norm(w["w"]) in names]
        if len(k) < rank:
            raise SystemExit(f"word not found: {r['word']} #{rank} (found {len(k)}; check voice.json)")
        i = k[rank - 1]
        w_ = dict(words[i])
        w_["t1"] = words[i + span - 1]["t1"]
        keep = NEAREST[0]
        if r.get("nearest") is not None:
            NEAREST[0] = bool(r["nearest"])
        rb, ra = run_before(runs, w_["t0"]), run_after(runs, w_["t1"])
        NEAREST[0] = keep
        w_["a"], w_["b"] = (rb[0] + rb[1]) / 2, (ra[0] + ra[1]) / 2   # cut in the middle of real silences
        w_["rb0"] = rb[0]                     # start of the silence before the word (end of the previous word)
        j = i + span
        w_["after_t0"] = words[j]["t0"] if j < len(words) else w_["b"] + 1   # first word kept after the sound
        events.append((w_, act, snd, r, i, span))
        print(f"{act:8s} {snd:10s} on \"{words[i]['w']}\" at {words[i]['t0']:.2f} s")
    events.sort(key=lambda e: e[0]["t0"])

    # 2) build the track
    out, fx, marks, subs, removed, shift_at, unders = [], [], [], [], set(), [], []   # out = voice, fx = sounds
    z = lambda x: np.zeros_like(x)  # noqa: E731
    cur, shift = 0, 0.0      # current sample in the source voice, accumulated shift (s)
    for w, act, snd, r, idx, span in events:
        s, attacks, label = load_sound(vdir, sounds, snd)
        if r.get("max_dur"):
            s = s[:int(float(r["max_dur"]) * SR)].copy()
            fade = min(len(s), int(0.35 * SR))
            s[-fade:] *= np.linspace(1, 0, fade)[:, None]
        if act == "under":
            unders.append((w["t0"] + float(r.get("pre") or 0.0), s, snd, attacks, label))
            continue
        if act == "replace":
            a = int(w["a"] * SR)
            if r.get("pre") is not None:
                a = int(min(w["a"], w["rb0"] + float(r["pre"])) * SR)
            b = int(w["b"] * SR)
            pad = np.zeros((int(0.04 * SR), 2), np.float32)
            out += [voice[cur:a], pad, z(s), pad]
            fx += [z(voice[cur:a]), pad, s, pad]
            t_ins = a / SR + shift + 0.04
            removed.update(range(idx, idx + span))
            dshift = (len(s) + 2 * len(pad) - (b - a)) / SR
            cur = b
            shift_at.append((min(w["b"], w["after_t0"] - 0.001), shift + dshift))
        else:  # after
            a = int(w["b"] * SR)
            pre = float(r["pre"]) if r.get("pre") is not None else 0.08
            post = float(r["post"]) if r.get("post") is not None else 0.12
            pad1, pad2 = np.zeros((int(pre * SR), 2), np.float32), np.zeros((int(post * SR), 2), np.float32)
            out += [voice[cur:a], pad1, z(s), pad2]
            fx += [z(voice[cur:a]), pad1, s, pad2]
            t_ins = a / SR + shift + pre
            dshift = (len(s) + len(pad1) + len(pad2)) / SR
            cur = a
            shift_at.append((w["b"], shift + dshift))
        shift += dshift
        marks.append({"sound": snd, "t": round(t_ins, 3), "dur": round(len(s) / SR, 3), "word": w["w"]})
        subs += label_words(snd, t_ins, attacks, label)
    out.append(voice[cur:])
    fx.append(z(voice[cur:]))
    vo, mix = np.concatenate(out), np.concatenate(fx)
    if args.pitch:
        # pitch AFTER the edit, on the voice alone: the silences are measured on the original voice, so the
        # timings do not move (a pitched voice has fewer silences under -42 dB and would be tightened less)
        r = 2 ** (args.pitch / 12)
        up = C.filter_audio(vo, f"asetrate={SR}*{r:.6f},aresample={SR},atempo={1 / r:.6f}")
        vo = np.pad(up, ((0, max(0, len(vo) - len(up))), (0, 0)))[:len(vo)]
    mix += vo

    def mapt(t):
        sh = 0.0
        for ts, s_ in shift_at:
            if t >= ts:
                sh = s_
        return t + sh

    for t0, s, snd, attacks, label in unders:
        p = int(mapt(t0) * SR)
        mix[p:p + len(s)] += s[:max(0, len(mix) - p)]
        marks.append({"sound": snd, "t": round(mapt(t0), 3), "dur": round(len(s) / SR, 3), "under": True})
        subs += label_words(snd, mapt(t0), attacks, label)
    peak = np.abs(mix).max()
    if peak > 0.97:
        mix *= 0.97 / peak
    wav = os.path.join(vdir, args.out)
    C.write_wav(wav, mix)
    print(f"OK {args.out}: {len(mix) / SR:.2f} s, {len(marks)} sound(s), speed x{speed:g}"
          + (f", pitch {args.pitch:+g}" if args.pitch else ""))
    if args.audio_only:
        return
    ww = [{"w": w["w"], "t0": round(mapt(w["t0"]), 3), "t1": round(mapt(w["t1"]), 3)}
          for i, w in enumerate(words) if i not in removed]
    C.write_json(os.path.join(vdir, "words.json"), sorted(ww + subs, key=lambda x: x["t0"]), indent=0)
    C.write_json(os.path.join(vdir, "marks.json"), sorted(marks, key=lambda m: m["t"]))


def label_words(snd, t_ins, attacks, label):
    if not label:
        return []
    labs = label if isinstance(label, list) else [label] * len(attacks)
    return [{"w": lab, "t0": round(t_ins + at, 3), "t1": round(t_ins + at + 0.18, 3), "sound": snd}
            for at, lab in zip(attacks, labs)]


if __name__ == "__main__":
    main()
