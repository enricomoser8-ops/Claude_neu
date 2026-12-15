"""Sound mix of a Blocktown Short by enno's rules (04.12. + 09.12.) -> videos/NN-name/mix.wav for assemble.py --audio.

python tools/montage/mix_enno.py videos/NN-name [--mu 5.5] [--no-music]

enno's start sounds (assets/sounds/enno/): ding.wav hit on the first word; riser.wav 1.1x faster, ending 80 ms
  before the first cut; the FIRST shutter of shutter_5x.wav (2.77-3.13 s) on the first cut, the same shutter on
  up to 4 later cuts at -11 dB.
Music: studio.json "music" (enno's musik_blocktown_enno.mp3) from its first beat, 4 LU under the voice
  (--mu), voice-band dip 1.9 kHz -8 dB and 3 dB ducking while he speaks, 1.5 s fade at the end. Dark topics:
  --no-music.
Story sounds (Blocktown course: one every 1.5-2 s): videos/NN-name/sfx_story.json
  [{"kind": "file", "file": "assets/sounds/whoosh_real.wav", "t": 3.8, "db": -12},
   {"kind": "hops", "t0": 1.8, "t1": 3.0, "rate": 22, "db": -18},      # rabbit feet on grass (synthesised)
   {"kind": "birds", "t0": 0.0, "t1": 1.7, "db": -26},                 # meadow ambience (synthesised)
   {"kind": "boing", "t": 3.8, "db": -12}]                             # cartoon spring (hat flies off)
  "t" may also be a word from words.json ("Kaninchen") with "occ" and "off".
Levels: dB against the voice peaks (95th percentile of the 50-ms RMS while speaking). End: -14 LUFS, <= -1.5 dBTP.
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np
from scipy.ndimage import minimum_filter1d
from scipy.signal import resample_poly

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
from dsp import SR, ns, bp, lp, hp, peq, place, pan, integrated, true_peak, write_wav, modal  # noqa: E402


def load(path):
    """any audio file -> float (2, n) at 48 kHz (through ffmpeg)"""
    raw = subprocess.run([C.ffmpeg(), "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, "<f4").astype(np.float64).reshape(-1, 2).T.copy()


def rms50(x):
    m = np.mean(x, axis=0) ** 2
    w = int(0.05 * SR)
    return np.sqrt(np.convolve(m, np.ones(w) / w, mode="same") + 1e-12)


def db(a):
    return 20 * np.log10(max(a, 1e-9))


def onset(x, thr=0.5):
    m = np.abs(x).max(axis=0)
    return int(np.argmax(m >= thr * m.max()))


# ------------------------------------------------------------------ synthesised story sounds
def hop(r):
    """one soft rabbit foot-fall on grass: low thump + short grass rustle"""
    d = 0.09
    th = modal(d, [(r.uniform(90, 150), 1.0, 0.018), (r.uniform(220, 320), 0.35, 0.01)])
    nz = r.standard_normal(ns(d)) * np.exp(-np.arange(ns(d)) / SR / 0.012)
    nz = bp(nz, 900, 4500) * 0.5
    return (th + nz) * r.uniform(0.5, 1.0)


def hops(t0, t1, rate, r):
    n = ns(t1 - t0 + 0.2)
    out = np.zeros((2, n))
    t = 0.0
    while t < t1 - t0:
        place(out, pan(hop(r), r.uniform(-0.7, 0.7)), t)
        t += r.exponential(1.0 / rate)
    k = ns(0.15)
    out[:, :k] *= np.linspace(0, 1, k)[None, :]
    out[:, -k:] *= np.linspace(1, 0, k)[None, :]
    return out


def chirp(r):
    d = r.uniform(0.05, 0.12)
    t = np.arange(ns(d)) / SR
    f0 = r.uniform(2800, 4200)
    f = f0 * (1 + r.uniform(0.2, 0.5) * np.sin(np.pi * t / d)) + 300 * np.sin(2 * np.pi * r.uniform(25, 45) * t)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2
    return y * r.uniform(0.3, 1.0)


def birds(t0, t1, r):
    n = ns(t1 - t0 + 0.2)
    out = np.zeros((2, n))
    t = r.uniform(0.0, 0.3)
    while t < t1 - t0:
        p = r.uniform(-0.8, 0.8)
        for k in range(r.integers(2, 5)):                      # a little phrase of 2-4 chirps
            place(out, pan(chirp(r), p), t + k * r.uniform(0.09, 0.15))
        t += r.uniform(0.35, 0.8)
    air = lp(r.standard_normal(n), 900) * 0.05                 # soft wind under the birds
    out += np.stack([air, np.roll(air, 300)])
    k = ns(0.2)
    out[:, -k:] *= np.linspace(1, 0, k)[None, :]
    return out


def boing(r):
    d = 0.55
    t = np.arange(ns(d)) / SR
    f = 190 * (1 + 0.9 * np.exp(-t / 0.05)) * (1 + 0.12 * np.sin(2 * np.pi * 14 * t) * np.exp(-t / 0.25))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.18)
    y += 0.3 * np.sin(2 * np.pi * np.cumsum(2.01 * f) / SR) * np.exp(-t / 0.1)
    return pan(hp(y, 80), 0.1)


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("video")
    ap.add_argument("--mu", type=float, default=5.5, help="music LU under the voice (enno 11.12.: 4; 14.12. a bit quieter -> 5.5)")
    ap.add_argument("--no-music", action="store_true", help="dark topics: no music")
    ap.add_argument("--out", default="mix.wav")
    a = ap.parse_args()
    st_ = C.load_studio()
    vdir = C.video_dir(a.video)
    timing = C.read_json(os.path.join(vdir, "timing.json"))
    words = C.read_json(os.path.join(vdir, "words.json"))
    dur = float(timing["duration"])
    N = ns(dur)
    fit = lambda x: np.pad(x, ((0, 0), (0, max(0, N - x.shape[1]))))[:, :N]   # noqa: E731
    cuts = sorted(float(s["start"]) for s in timing["shots"].values())[1:]
    r = np.random.default_rng(9)

    vp = next((os.path.join(vdir, f) for f in ("voice_final.wav", "voice_test.wav", "voice.mp3")
               if os.path.exists(os.path.join(vdir, f))), None)
    if not vp:
        raise SystemExit("no voice in " + vdir)
    voice = fit(load(vp))
    speak = np.zeros(N, bool)
    for w in words:
        speak[ns(w["t0"]):ns(w["t1"])] = True
    v_ref = db(np.percentile(rms50(voice)[speak], 95))
    lv = integrated(voice)

    def word_t(spec, occ=1):
        k = 0
        for w in words:
            if w["w"].strip(".,!?").lower() == str(spec).lower():
                k += 1
                if k == occ:
                    return w["t0"]
        raise SystemExit(f"word not found: {spec}")

    stems = []                                                   # (name, stereo N, dB under voice peaks)

    def add(name, x, t, gdb):
        b = np.zeros((2, N))
        place(b, x, t)
        stems.append((name, b, gdb))

    E = C.resolve("assets/sounds/enno")
    rd = lambda n: load(os.path.join(E, n))                      # noqa: E731
    w0 = words[0]["t0"]
    d = rd("ding.wav")
    o = onset(d, 0.1)
    s = w0 - o / SR
    if s < 0:
        d, s = d[:, ns(-s):], 0.0
    add("ding", d, s, -4)
    if cuts:
        c1 = cuts[0]
        rz = resample_poly(rd("riser.wav"), 10, 11, axis=1)
        f = ns(0.004)
        rz[:, -f:] *= np.linspace(1, 0, f)[None, :]
        s = c1 - 0.08 - rz.shape[1] / SR
        if s < 0:
            rz, s = rz[:, ns(-s):], 0.0
        add("riser", rz, s, -13)
        sh = rd("shutter_5x.wav")[:, ns(2.77):ns(3.13)].copy()
        sh[:, -ns(0.005):] *= np.linspace(1, 0, ns(0.005))[None, :]
        add("shutter", sh, c1 - onset(sh) / SR, -8)
        b = np.zeros((2, N))
        for c in cuts[1:5]:
            place(b, sh, c - onset(sh) / SR)
        if cuts[1:]:
            stems.append(("shutter_cuts", b, -11))

    for k, e in enumerate(C.read_json(os.path.join(vdir, "sfx_story.json"), [])):
        t = e.get("t", e.get("t0", 0.0))
        if isinstance(t, str):
            t = word_t(t, e.get("occ", 1))
        t += e.get("off", 0.0)
        kind = e["kind"]
        if kind == "file":
            x = load(C.resolve(e["file"], vdir))
            if e.get("dur"):
                x = x[:, :ns(e["dur"])]
                x[:, -ns(0.05):] *= np.linspace(1, 0, ns(0.05))[None, :]
            add(f"file{k}", x, t - onset(x, 0.3) / SR if e.get("on_onset", True) else t, e.get("db", -12))
        elif kind == "hops":
            add(f"hops{k}", hops(t, e["t1"], e.get("rate", 20), r), t, e.get("db", -18))
        elif kind == "birds":
            add(f"birds{k}", birds(t, e["t1"], r), t, e.get("db", -26))
        elif kind == "boing":
            add(f"boing{k}", boing(r), t, e.get("db", -12))

    # duck the speech band of the effects while he speaks; music: pocket + ducking + level
    ctrl = 1000
    act = np.zeros(int(N / SR * ctrl) + 2)
    for w in words:
        act[max(0, int((w["t0"] - 0.08) * ctrl)): int((w["t1"] + 0.1) * ctrl)] = 1
    env = np.zeros_like(act)
    v = 0.0
    for i, x in enumerate(act):
        v += (x - v) * (0.014 if x > v else 0.0022)
        env[i] = v
    envN = np.interp(np.arange(N) / SR, np.arange(len(env)) / ctrl, env)
    sfx = np.zeros((2, N))
    rep = {}
    for name, x, gdb in stems:
        ref = db(rms50(x).max())
        sfx += x * 10 ** ((v_ref + gdb - ref) / 20)
        rep[name] = gdb
    sb = np.vstack([bp(sfx[0], 1000, 4000), bp(sfx[1], 1000, 4000)])
    sfx = (sfx - sb) + sb * (10 ** (-6.0 * envN / 20))[None, :]

    mus = np.zeros((2, N))
    if not a.no_music and st_.get("music"):
        m = load(C.resolve(st_["music"]))
        m0 = onset(m, 0.05)                                      # first beat: the file starts with ~0.8 s silence
        m = fit(m[:, m0:])
        m[:, :ns(0.01)] *= np.linspace(0, 1, ns(0.01))[None, :]
        fo = ns(min(1.5, dur / 3))
        m[:, -fo:] *= np.linspace(1, 0, fo)[None, :]           # linear (squared sounded like the music stopped 0.7 s early)
        m = np.vstack([peq(m[0], 1900, -8.0, 0.3), peq(m[1], 1900, -8.0, 0.3)])
        m = m * (10 ** (-3.0 * envN / 20))[None, :]
        mus = m * 10 ** ((lv - a.mu - integrated(m)) / 20)

    mix = voice + mus + sfx

    def limit(x, ceil_db=-1.5):
        ceil = 10 ** (ceil_db / 20)
        up = np.abs(resample_poly(x, 4, 1, axis=-1)).max(axis=0)
        e4 = up[:4 * x.shape[1]].reshape(-1, 4).max(axis=1)
        gg = minimum_filter1d(np.minimum(1.0, ceil / np.maximum(e4, 1e-9)), size=int(0.005 * SR) * 2 + 1)
        rel = np.exp(-1 / (0.06 * SR))
        out = np.empty_like(gg)
        g = 1.0
        for i in range(len(gg)):
            g = gg[i] if gg[i] < g else gg[i] + (g - gg[i]) * rel
            out[i] = g
        k = int(0.002 * SR)
        return x * np.minimum(out, np.convolve(out, np.ones(k) / k, mode="same"))[None, :]

    for _ in range(8):
        mix *= 10 ** ((-14.0 - integrated(mix)) / 20)
        mix = limit(mix)
        if abs(integrated(mix) + 14.0) < 0.1 and true_peak(mix) <= -1.25:
            break
    out = os.path.join(vdir, a.out)
    write_wav(out, mix)
    print(json.dumps(dict(out=out, lufs=round(integrated(mix), 2), tp=round(true_peak(mix), 2), dur=dur,
                          music_lu_under=None if a.no_music else a.mu, voice_lufs=round(lv, 1), sfx_db=rep)))


if __name__ == "__main__":
    main()
