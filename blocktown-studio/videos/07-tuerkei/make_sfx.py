"""Synthesised story sounds of 07-tuerkei (numpy + scipy, tools/montage/dsp.py): writes videos/07-tuerkei/sfx/*.wav,
read by sfx_story.json (the .wav files are not in git: run this once before mix_enno.py).

    python videos/07-tuerkei/make_sfx.py

sea.wav       harbour water lapping against the quay (4.5 s, fades in and out)
gulls.wav     two gull cries (1.3 s)
horn.wav      a warship horn, deep and grey (2.2 s)
hall.wav      the big throne hall: a soft airy room tone with a faint echo (3.0 s, fades in and out)
paper.wav     a letter unfolded (0.6 s)
march.wav     boots marching in step on stone (1.6 s)
steps.wav     calm footsteps on stone / floorboards (1.4 s)
slide.wav     a wooden marker pushed across a parchment map (0.7 s)
wind.wav      dry steppe wind with soft gusts (4.0 s, fades in and out)
hooves.wav    a donkey's hooves on the dusty road + the cart's wheels creaking (1.6 s)
crowd.wav     a small crowd cheering and clapping (2.2 s)
cloth.wav     a cloth pulled off a board: a soft swish and a flutter (0.7 s)
winch.wav     the crane's winch: a motor hum and a rattling chain (1.5 s)
clank.wav     a stone block set down, a metal clank (0.6 s)
timelapse.wav the building years in a second: fast clanks, hammer taps and a rising whirr (1.2 s)
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "montage"))
import dsp as S  # noqa: E402

OUT = os.path.join(HERE, "sfx")


def norm(x, peak=0.89):
    return x * (peak / (np.max(np.abs(x)) + 1e-12))


def env_exp(n, tau, attack=0.002):
    t = np.arange(n) / S.SR
    e = np.exp(-t / tau)
    a = S.ns(attack)
    if a:
        e[:a] *= np.linspace(0, 1, a)
    return e


def stereo(x, d=31):
    return np.stack([x, np.roll(x, d)])


def put(buf, x, t, g=1.0):
    """add mono x into mono buf at time t (s)"""
    i = S.ns(t)
    j = min(len(buf), i + len(x))
    if i < j:
        buf[i:j] += g * x[: j - i]


def click(r, dur=0.012, hp=2500, tau=0.0015):
    n = S.ns(dur)
    return S.hp(r.standard_normal(n), hp) * env_exp(n, tau, 0.0002)


# ---------------------------------------------------------------- Istanbul: the harbour
def sea(seed=1, dur=4.5):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    swell = 0.45 + 0.55 * np.sin(2 * np.pi * t / 2.0 - 1.2) ** 2
    L = S.bp(S.colored(n, r, 1.0), 120, 4500) * swell
    R = S.bp(S.colored(n, r, 1.0), 120, 4500) * np.roll(swell, S.ns(0.3))
    for k in range(5):                                             # small slaps against the quay wall
        tm = 0.4 + k * 0.85 + r.uniform(-0.1, 0.1)
        m = S.ns(0.18)
        s = S.bp(r.standard_normal(m), 300, 2500) * env_exp(m, 0.04, 0.01)
        put(L, s, tm, 0.5)
        put(R, s, tm + 0.01, 0.4)
    return norm(S.fades(np.stack([L, R]), 0.6, 0.8), 0.6)


def gulls(seed=2, dur=1.3):
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    for tt, f0 in ((0.05, 1450), (0.55, 1250)):
        m = S.ns(0.42)
        t = np.arange(m) / S.SR
        f = f0 * np.interp(t, [0, 0.06, 0.42], [0.8, 1.05, 0.62]) * (1 + 0.02 * np.sin(2 * np.pi * 28 * t))
        ph = np.cumsum(f) / S.SR
        c = sum(np.sin(2 * np.pi * k * ph) / k for k in (1, 2, 3, 4))
        c = S.bp(c, 700, 6000) * np.sin(np.linspace(0, np.pi, m)) ** 0.7
        put(x, c * r.uniform(0.7, 1.0), tt)
    return norm(S.fades(np.stack([x * 0.8, np.roll(x, 120)]), 0.005, 0.1), 0.7)


def horn(seed=3, dur=2.2):
    """A deep ship horn (a low minor third: grey, not friendly), with a harbour echo."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = np.zeros(n)
    for f, a in ((73.4, 1.0), (87.3, 0.6)):
        ph = np.cumsum(f * (1 + 0.003 * S.smooth_noise(n, r, 3.0))) / S.SR
        x += a * sum(np.sin(2 * np.pi * k * ph) / k ** 1.1 for k in range(1, 14))
    x = S.lp(x, 900) * np.interp(t, [0, 0.15, 1.5, 1.9, dur], [0, 1, 1, 0.15, 0])
    echo = np.zeros(n)
    d = S.ns(0.32)
    echo[d:] = S.lp(x, 500)[:-d] * 0.3
    return norm(S.fades(np.stack([x + echo, x + np.roll(echo, 400)]), 0.01, 0.15), 0.85)


def hall(seed=4, dur=3.0):
    """Room tone of the big tiled hall: soft air, a distant murmur, a faint long echo."""
    r = S.rng(seed)
    n = S.ns(dur)
    air = S.bp(S.colored(n, r, 1.2), 80, 1800) * 0.5
    mur = S.bp(S.colored(n, r, 0.8), 250, 900) * (0.4 + 0.6 * np.abs(S.smooth_noise(n, r, 3.0))) * 0.25
    x = air + mur
    ir = S.make_ir(1.8, seed)
    y = S.convolve_st(np.stack([x, np.roll(x, 211)]), ir)[:, :n]
    return norm(S.fades(y, 0.6, 0.8), 0.5)


def paper(seed=5, dur=0.6):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    env = np.interp(t, [0, 0.05, 0.18, 0.25, 0.4, dur], [0, 1, 0.3, 0.9, 0.2, 0])
    x = S.bp(S.colored(n, r, 0.3), 700, 9000) * env * 0.6
    for _ in range(70):
        tm = r.uniform(0, dur - 0.02)
        put(x, click(r, 0.006, 1500, 0.001), tm, r.uniform(0.2, 1.0) * np.interp(tm, t, env))
    return norm(S.fades(np.stack([x, np.roll(x, 31)]), 0.005, 0.05), 0.7)


def _steps(seed, dur, rate, lo, hi, tau, people=1, sync=0.0):
    """Footsteps: people walkers; sync = how tightly they keep step (marching: 1)."""
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    for p in range(people):
        tt = 0.02 + (r.uniform(0, 0.02) if sync else r.uniform(0, 0.2))
        while tt < dur - 0.08:
            m = S.ns(0.12)
            t = np.arange(m) / S.SR
            heel = np.sin(2 * np.pi * r.uniform(lo, lo * 1.3) * t) * np.exp(-t / tau)
            heel += 0.6 * S.bp(r.standard_normal(m), lo * 2, hi) * np.exp(-t / (tau * 0.6))
            put(x, heel * r.uniform(0.7, 1.0), tt)
            tt += 1.0 / rate * (r.uniform(0.98, 1.02) if sync else r.uniform(0.92, 1.08))
    return norm(S.fades(stereo(x, 15), 0.001, 0.08), 0.8)


def march(seed=6, dur=1.6):
    return _steps(seed, dur, 3.3, 95, 2800, 0.035, people=4, sync=1.0)


def steps(seed=7, dur=1.4):
    return _steps(seed, dur, 2.8, 110, 2500, 0.03)


def slide(seed=8, dur=0.7):
    """A wooden marker pushed across parchment: a dry scrape, ends with a small tap."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    scrape = S.bp(S.colored(n, r, 0.4), 900, 7000) * (0.6 + 0.4 * np.abs(S.smooth_noise(n, r, 30.0)))
    x = scrape * np.interp(t, [0, 0.05, 0.5, 0.56, dur], [0, 1, 0.9, 0, 0]) * 0.5
    put(x, S.modal(0.12, [(820, 1.0, 0.02), (1900, 0.5, 0.012), (3300, 0.3, 0.008)], r), 0.56, 0.9)
    return norm(S.fades(np.stack([x, np.roll(x, 17)]), 0.005, 0.03), 0.7)


# ---------------------------------------------------------------- the steppe, the town
def wind(seed=9, dur=4.0):
    r = S.rng(seed)
    n = S.ns(dur)
    out = []
    for ch in range(2):
        base = S.bp(S.colored(n, r, 1.4), 140, 3200)
        gust = 0.45 + 0.55 * np.abs(S.smooth_noise(n, r, 0.6))
        grass = S.bp(S.colored(n, r, 0.2), 3000, 9000) * 0.12 * gust      # dry grass hissing
        out.append(base * gust + grass)
    return norm(S.fades(np.stack(out), 0.7, 1.0), 0.65)


def hooves(seed=10, dur=1.6):
    """A donkey's small hooves on hard dust (clip-clop in a trot) and the cart's creaking wooden wheels."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = np.zeros(n)
    tt = 0.03
    k = 0
    while tt < dur - 0.06:
        h = S.modal(0.08, [(r.uniform(520, 640), 1.0, 0.012), (r.uniform(1300, 1600), 0.6, 0.008),
                           (r.uniform(2600, 3100), 0.3, 0.005)], r)
        h += S.bp(r.standard_normal(len(h)), 400, 4000) * env_exp(len(h), 0.006) * 0.5
        put(x, h * (1.0 if k % 2 else 0.75), tt)
        tt += (0.11 if k % 2 == 0 else 0.19) * r.uniform(0.95, 1.05)
        k += 1
    creak = S.reson(S.colored(n, r, 0.6), 380, 22) * (0.5 + 0.5 * np.sin(2 * np.pi * 1.4 * t) ** 8) * 0.3
    x += creak + S.lp(S.colored(n, r, 1.5), 400) * 0.08
    return norm(S.fades(np.stack([x, np.roll(x, 29)]), 0.02, 0.15), 0.75)


def crowd(seed=11, dur=2.2):
    """A small crowd: rising voices ('ah!' vowels on many pitches), cheers and claps."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = np.zeros(n)
    for _ in range(14):                                            # voices
        f0 = r.uniform(140, 320)
        t0 = r.uniform(0.0, 0.4)
        m = S.ns(r.uniform(0.7, 1.4))
        tv = np.arange(m) / S.SR
        f = f0 * (1 + 0.25 * np.interp(tv, [0, 0.15, tv[-1]], [0, 1, 0.7])) * (1 + 0.01 * np.sin(2 * np.pi * 5 * tv))
        ph = np.cumsum(f) / S.SR
        v = sum(np.sin(2 * np.pi * k * ph) / k for k in range(1, 12))
        v = S.reson(v, r.uniform(700, 900), 4) + 0.6 * S.reson(v, r.uniform(1100, 1400), 5)
        v *= np.interp(tv, [0, 0.06, tv[-1] * 0.6, tv[-1]], [0, 1, 0.7, 0])
        put(x, v * r.uniform(0.4, 1.0), t0)
    x = norm(x) * 0.7
    cl = np.zeros(n)
    for _ in range(9):                                             # claps
        rate, tt = r.uniform(4.0, 5.5), r.uniform(0.2, 0.5)
        f0 = r.uniform(900, 1700)
        while tt < dur - 0.05:
            m = S.ns(0.04)
            put(cl, S.bp(r.standard_normal(m), f0, f0 * 3.5) * env_exp(m, 0.006, 0.0005) * r.uniform(0.5, 1.0), tt)
            tt += 1.0 / rate * r.uniform(0.9, 1.1)
    x += norm(cl) * 0.5
    x *= np.interp(t, [0, 0.12, dur - 0.6, dur], [0.3, 1, 0.9, 0])
    return norm(np.stack([x, np.roll(x, 97)]), 0.8)


def cloth(seed=12, dur=0.7):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    sw = S.bp(S.colored(n, r, 0.6), 400, 5000) * np.interp(t, [0, 0.12, 0.3, dur], [0, 1, 0.4, 0])
    fl = S.bp(S.colored(n, r, 0.3), 1200, 6000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 22 * t))) * \
        np.interp(t, [0, 0.15, 0.45, dur], [0, 0.6, 0.2, 0])
    x = sw + 0.5 * fl
    put(x, S.lp(r.standard_normal(S.ns(0.08)), 600) * env_exp(S.ns(0.08), 0.02), 0.5, 0.6)   # lands softly
    return norm(S.fades(np.stack([x, np.roll(x, 41)]), 0.005, 0.05), 0.7)


def winch(seed=13, dur=1.5):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    f = 110 * (1 + 0.04 * np.interp(t, [0, 0.3, dur], [0, 1, 1]))
    ph = np.cumsum(f) / S.SR
    hum = sum(np.sin(2 * np.pi * k * ph) / k for k in range(1, 9)) * 0.3
    x = S.lp(hum, 1400) + S.bp(S.colored(n, r, 0.8), 300, 2000) * 0.15
    tt = 0.05
    while tt < dur - 0.03:                                         # chain links over the drum
        put(x, click(r, 0.01, 1800, 0.002), tt, r.uniform(0.15, 0.3))
        tt += 0.045 * r.uniform(0.9, 1.1)
    x *= np.interp(t, [0, 0.1, dur - 0.2, dur], [0, 1, 1, 0])
    return norm(S.fades(np.stack([x, np.roll(x, 23)]), 0.01, 0.05), 0.7)


def clank(seed=14, dur=0.6):
    r = S.rng(seed)
    x = np.zeros(S.ns(dur))
    thump = S.modal(0.3, [(70, 1.0, 0.08), (140, 0.5, 0.05), (310, 0.3, 0.03)], r)
    put(x, thump, 0.0, 1.0)
    put(x, S.modal(0.4, [(1180, 0.6, 0.12), (2330, 0.4, 0.09), (3720, 0.25, 0.06), (5100, 0.15, 0.04)], r), 0.01,
        0.6)
    put(x, S.bp(r.standard_normal(S.ns(0.2)), 300, 5000) * env_exp(S.ns(0.2), 0.04), 0.0, 0.3)
    return norm(S.fades(np.stack([x, np.roll(x, 19)]), 0.0005, 0.08), 0.8)


def timelapse(seed=15, dur=1.2):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = np.zeros(n)
    tt = 0.02
    while tt < dur - 0.05:                                         # hammer taps and small clanks, very fast
        if r.random() < 0.7:
            h = S.modal(0.06, [(r.uniform(900, 1500), 1.0, 0.012), (r.uniform(2500, 3500), 0.4, 0.006)], r)
        else:
            h = S.modal(0.12, [(r.uniform(1100, 1300), 0.7, 0.04), (r.uniform(2200, 2600), 0.4, 0.03)], r)
        put(x, h * r.uniform(0.3, 0.8), tt)
        tt += r.uniform(0.03, 0.07)
    f = np.interp(t, [0, dur], [180, 520])
    whirr = S.bp(np.sin(S.phase(f)) + 0.3 * S.colored(n, r, 0.5), 150, 3000) * 0.35
    x += whirr * np.interp(t, [0, 0.2, dur - 0.15, dur], [0, 1, 1, 0])
    return norm(S.fades(np.stack([x, np.roll(x, 37)]), 0.005, 0.06), 0.75)


SOUNDS = (("sea", sea), ("gulls", gulls), ("horn", horn), ("hall", hall), ("paper", paper), ("march", march),
          ("steps", steps), ("slide", slide), ("wind", wind), ("hooves", hooves), ("crowd", crowd), ("cloth", cloth),
          ("winch", winch), ("clank", clank), ("timelapse", timelapse))


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn in SOUNDS:
        p = os.path.join(OUT, f"{name}.wav")
        x = fn()
        assert x.shape[0] == 2 and np.all(np.isfinite(x)), name
        S.write_wav(p, x, bits=16)
        print("wrote", p, f"{x.shape[1] / S.SR:.2f} s")


if __name__ == "__main__":
    main()
