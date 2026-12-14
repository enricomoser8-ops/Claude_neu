"""Synthesised story sounds of 08-napoleon (numpy + scipy, tools/montage/dsp.py): writes videos/08-napoleon/sfx/*.wav,
read by sfx_story.json (the .wav files are not in git: run this once before mix_enno.py).

    python videos/08-napoleon/make_sfx.py

paper.wav     a newspaper / a drawing waved or lifted: dry paper rustle (0.6 s)
slide.wav     wooden army pieces pushed across the map on the table, a small tap at the end (0.9 s)
press.wav     the hand press: the iron bar creaks, the platen thumps down on the sheet (0.7 s)
fire.wav      the campfire: soft roar and crackles (6.5 s, fades in and out)
crowd.wav     a few soldiers cheering ('ah!' voices, two claps) (1.6 s)
steps.wav     calm footsteps on gravel (1.6 s)
knock.wav     wood set down on wood / a frame hooked on its nail: one dry knock (0.4 s)
scratch.wav   a quill scratching in a notebook (1.1 s)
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


def paper(seed=5, dur=0.6):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    env = np.interp(t, [0, 0.05, 0.18, 0.25, 0.4, dur], [0, 1, 0.3, 0.9, 0.2, 0])
    x = S.bp(S.colored(n, r, 0.3), 700, 9000) * env * 0.6
    for _ in range(70):
        tm = r.uniform(0, dur - 0.02)
        put(x, click(r, 0.006, 1500, 0.001), tm, r.uniform(0.2, 1.0) * np.interp(tm, t, env))
    return norm(S.fades(stereo(x), 0.005, 0.05), 0.7)


def slide(seed=8, dur=0.9):
    """Wooden pieces pushed across a paper map: a dry scrape, a small tap at the end."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    scrape = S.bp(S.colored(n, r, 0.4), 900, 7000) * (0.6 + 0.4 * np.abs(S.smooth_noise(n, r, 30.0)))
    x = scrape * np.interp(t, [0, 0.06, 0.66, 0.72, dur], [0, 1, 0.9, 0, 0]) * 0.5
    put(x, S.modal(0.12, [(820, 1.0, 0.02), (1900, 0.5, 0.012), (3300, 0.3, 0.008)], r), 0.72, 0.9)
    return norm(S.fades(np.stack([x, np.roll(x, 17)]), 0.005, 0.03), 0.7)


def press(seed=9, dur=0.7):
    """The hand press: a short iron creak of the screw, then the heavy wooden thump of the platen."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = np.zeros(n)
    m = S.ns(0.16)
    tc = np.arange(m) / S.SR
    f = 420 * (1 + 0.25 * tc / tc[-1])
    creak = S.reson(S.bp(r.standard_normal(m), 300, 3000), 900, 18) * 0.4 + 0.2 * np.sin(S.phase(f))
    put(x, creak * np.sin(np.linspace(0, np.pi, m)) ** 0.6, 0.0, 0.5)
    thump = S.modal(0.4, [(62, 1.0, 0.09), (118, 0.6, 0.06), (240, 0.35, 0.04), (520, 0.2, 0.02)], r)
    put(x, thump, 0.18, 1.0)
    put(x, S.bp(r.standard_normal(S.ns(0.12)), 200, 3500) * env_exp(S.ns(0.12), 0.02), 0.18, 0.4)
    x *= np.interp(t, [0, dur - 0.1, dur], [1, 1, 0])
    return norm(S.fades(stereo(x, 19), 0.002, 0.05), 0.85)


def fire(seed=10, dur=6.5):
    """A campfire: a soft low roar and random crackles and pops."""
    r = S.rng(seed)
    n = S.ns(dur)
    out = []
    for ch in range(2):
        roar = S.lp(S.colored(n, r, 1.6), 500) * (0.6 + 0.4 * np.abs(S.smooth_noise(n, r, 1.5))) * 0.5
        cr = np.zeros(n)
        tt = 0.02
        while tt < dur - 0.03:
            put(cr, click(r, 0.01, r.uniform(1200, 3000), r.uniform(0.0008, 0.003)), tt, r.uniform(0.15, 1.0))
            tt += r.exponential(1 / 14.0)
        out.append(roar + 0.45 * cr)
    return norm(S.fades(np.stack(out), 0.5, 0.8), 0.6)


def crowd(seed=11, dur=1.6):
    """A few soldiers cheering: rising 'ah!' voices on many pitches, a couple of claps."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = np.zeros(n)
    for _ in range(9):
        f0 = r.uniform(120, 230)
        t0 = r.uniform(0.0, 0.25)
        m = S.ns(r.uniform(0.6, 1.1))
        tv = np.arange(m) / S.SR
        f = f0 * (1 + 0.3 * np.interp(tv, [0, 0.12, tv[-1]], [0, 1, 0.6])) * (1 + 0.012 * np.sin(2 * np.pi * 5 * tv))
        ph = np.cumsum(f) / S.SR
        v = sum(np.sin(2 * np.pi * k * ph) / k for k in range(1, 12))
        v = S.reson(v, r.uniform(650, 850), 4) + 0.6 * S.reson(v, r.uniform(1050, 1300), 5)
        v *= np.interp(tv, [0, 0.05, tv[-1] * 0.6, tv[-1]], [0, 1, 0.7, 0])
        put(x, v * r.uniform(0.4, 1.0), t0)
    x = norm(x) * 0.75
    cl = np.zeros(n)
    for _ in range(4):
        rate, tt = r.uniform(4.0, 5.0), r.uniform(0.25, 0.45)
        f0 = r.uniform(900, 1600)
        while tt < dur - 0.3:
            m = S.ns(0.04)
            put(cl, S.bp(r.standard_normal(m), f0, f0 * 3.5) * env_exp(m, 0.006, 0.0005) * r.uniform(0.5, 1.0), tt)
            tt += 1.0 / rate * r.uniform(0.9, 1.1)
    x += norm(cl) * 0.35
    x *= np.interp(t, [0, 0.1, dur - 0.5, dur], [0.3, 1, 0.85, 0])
    return norm(np.stack([x, np.roll(x, 97)]), 0.8)


def steps(seed=7, dur=1.6):
    """Calm footsteps on gravel: a soft heel and a crunchy grit noise."""
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    tt = 0.03
    while tt < dur - 0.1:
        m = S.ns(0.14)
        tm = np.arange(m) / S.SR
        heel = np.sin(2 * np.pi * r.uniform(95, 120) * tm) * np.exp(-tm / 0.03)
        grit = S.bp(r.standard_normal(m), 1500, 7000) * np.exp(-tm / 0.05) * 0.6
        put(x, (heel + grit) * r.uniform(0.7, 1.0), tt)
        tt += 0.36 * r.uniform(0.95, 1.05)
    return norm(S.fades(stereo(x, 15), 0.001, 0.08), 0.8)


def knock(seed=12, dur=0.4):
    """One dry knock: wood set down on wood (a rod on the floor or the table, a frame on its nail)."""
    r = S.rng(seed)
    x = np.zeros(S.ns(dur))
    put(x, S.modal(0.3, [(210, 1.0, 0.04), (470, 0.7, 0.03), (980, 0.4, 0.02), (1900, 0.2, 0.01)], r), 0.0)
    put(x, S.bp(r.standard_normal(S.ns(0.03)), 800, 6000) * env_exp(S.ns(0.03), 0.004), 0.0, 0.5)
    return norm(S.fades(stereo(x, 13), 0.0005, 0.06), 0.8)


def scratch(seed=13, dur=1.1):
    """A quill scratching in a notebook: short strokes of thin high noise with little ticks."""
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    tt = 0.02
    while tt < dur - 0.12:
        m = S.ns(r.uniform(0.06, 0.16))
        tm = np.arange(m) / S.SR
        st = S.bp(r.standard_normal(m), 3000, 9000) * np.sin(np.linspace(0, np.pi, m)) ** 0.5
        st *= 0.6 + 0.4 * np.sin(2 * np.pi * r.uniform(18, 30) * tm)
        put(x, st * r.uniform(0.4, 1.0), tt)
        tt += len(st) / S.SR + r.uniform(0.02, 0.08)
    return norm(S.fades(stereo(x, 11), 0.005, 0.05), 0.55)


SOUNDS = (("paper", paper), ("slide", slide), ("press", press), ("fire", fire), ("crowd", crowd),
          ("steps", steps), ("knock", knock), ("scratch", scratch))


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
