"""Synthesised story sounds of 05-einstein (numpy + scipy, tools/montage/dsp.py): writes videos/05-einstein/sfx/*.wav,
read by sfx_story.json (the .wav files are not in git: run this once before mix_enno.py).

    python videos/05-einstein/make_sfx.py

chalk.wav    chalk on the blackboard: short scratchy strokes with a little squeak (1.2 s)
tap.wav      two chalk taps on the board (0.5 s)
pen.wav      a pen signing a paper: quick scribble (1.0 s)
paper.wav    a sheet picked up / turned: rustle (0.6 s)
slide.wav    a note slid across a wooden table (0.5 s)
thud.wav     a pile of letters landing on the desk: soft thump + rustle (0.6 s)
coins.wav    a few coins counted into a hand (0.9 s)
bag.wav      a heavy money bag handed over: thump + jingle (0.7 s)
idea.wav     bright bell "ding" for the idea bulb (1.0 s)
sparkle.wav  twinkling glints (medal, nameplate, prism) (0.9 s)
spark.wav    small electric crackle of the light beam (0.5 s)
globe.wav    a desk globe spun by hand: rattling whirr slowing down (1.2 s)
pat.wav      hands patting jacket pockets (0.6 s)
steps.wav    calm footsteps on stone / floorboards (1.4 s)
run.wav      a boy running on the deck (1.0 s)
clap.wav     a small group clapping (1.6 s)
birds.wav    town birds chirping (3.5 s, fades in and out)
sea.wav      waves against the hull (4.5 s, fades in and out)
gulls.wav    two gull cries (1.3 s)
horn.wav     a steamship horn, deep and friendly (2.2 s)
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


def burst(n, i, m, x):
    """Add the mono snippet x (length m) into a buffer of length n at sample i (clipped at the end)."""
    out = np.zeros(n)
    m = min(m, n - i)
    if m > 0:
        out[i:i + m] = x[:m]
    return out


def ping(f, dur, tau, r=None, partials=((1.0, 1.0),)):
    m = S.ns(dur)
    t = np.arange(m) / S.SR
    y = sum(a * np.sin(2 * np.pi * f * k * t + (r.uniform(0, 6.28) if r is not None else 0)) for k, a in partials)
    return y * np.exp(-t / tau)


# ---------------------------------------------------------------- blackboard, desk, paper

def chalk(seed=1, dur=1.2):
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    t0 = 0.0
    while t0 < dur - 0.12:
        sl = r.uniform(0.09, 0.2)                                   # one stroke
        i, m = S.ns(t0), S.ns(sl)
        g = S.bp(S.colored(m, r, 0.2), 1800, 7500) * (0.5 + 0.5 * np.abs(S.smooth_noise(m, r, 60.0)))
        g *= np.sin(np.linspace(0, np.pi, m)) ** 0.5
        if r.uniform() < 0.35:                                      # a short squeak
            tt = np.arange(m) / S.SR
            g += 0.25 * np.sin(2 * np.pi * r.uniform(2400, 3400) * tt) * np.sin(np.linspace(0, np.pi, m))
        x += burst(n, i, m, g * r.uniform(0.6, 1.0))
        t0 += sl + r.uniform(0.03, 0.08)
    return norm(S.fades(stereo(x, 19), 0.003, 0.05))


def tap(seed=2, dur=0.5):
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    for tt in (0.02, 0.24):
        m = S.ns(0.06)
        k = S.bp(r.standard_normal(m), 900, 5000) * env_exp(m, 0.008, 0.0005)
        k += 0.6 * ping(r.uniform(650, 780), 0.06, 0.012)
        x += burst(n, S.ns(tt), m, k)
    return norm(S.fades(stereo(x, 11), 0.001, 0.05))


def pen(seed=3, dur=1.0):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    scr = S.bp(S.colored(n, r, 0.4), 1500, 6500)
    stroke = np.abs(np.sin(2 * np.pi * 7.5 * t + 1.5 * S.smooth_noise(n, r, 4.0)))
    x = scr * stroke ** 1.5 * np.interp(t, [0, 0.05, 0.8, 1.0], [0, 1, 1, 0])
    return norm(S.fades(stereo(x, 23), 0.004, 0.06))


def paper(seed=4, dur=0.6):
    r = S.rng(seed)
    n = S.ns(dur)
    x = S.bp(S.colored(n, r, 0.6), 700, 8000) * (0.4 + 0.6 * np.abs(S.smooth_noise(n, r, 30.0)))
    crk = np.zeros(n)
    for _ in range(25):
        i = r.integers(0, n - 300)
        crk[i:i + 200] += r.standard_normal(200) * np.exp(-np.arange(200) / 30)
    x = (x + 0.5 * S.hp(crk, 1500)) * env_exp(n, 0.25, 0.01)
    return norm(S.fades(stereo(x, 41), 0.003, 0.08), 0.8)


def slide(seed=5, dur=0.5):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = S.bp(S.colored(n, r, 1.0), 400, 4000) * np.interp(t, [0, 0.05, 0.38, 0.5], [0, 1, 0.8, 0])
    return norm(S.fades(stereo(x, 17), 0.004, 0.05), 0.75)


def thud(seed=6, dur=0.6):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    body = np.sin(2 * np.pi * 85 * t * (1 - 0.3 * t)) * env_exp(n, 0.06, 0.002)
    body += S.lp(r.standard_normal(n), 300) * env_exp(n, 0.04, 0.001) * 0.8
    rust = S.bp(S.colored(n, r, 0.6), 900, 7000) * env_exp(n, 0.15, 0.01) * 0.45
    return norm(S.fades(stereo(body + rust, 13), 0.001, 0.08))


# ---------------------------------------------------------------- money

def _coin(r, f=None):
    f = f or r.uniform(2600, 4200)
    return ping(f, 0.35, r.uniform(0.05, 0.12), r, ((1.0, 1.0), (2.76, 0.5), (5.4, 0.25)))


def coins(seed=7, dur=0.9):
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    for tt in (0.03, 0.22, 0.4, 0.55, 0.62):
        c = _coin(r)
        x += burst(n, S.ns(tt + r.uniform(-0.01, 0.01)), len(c), c * r.uniform(0.5, 1.0))
    return norm(S.fades(stereo(x, 29), 0.001, 0.08), 0.8)


def bag(seed=8, dur=0.7):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = np.sin(2 * np.pi * 70 * t) * env_exp(n, 0.07, 0.002) + S.lp(r.standard_normal(n), 400) * env_exp(n, 0.05)
    for _ in range(14):
        c = _coin(r)
        x += burst(n, S.ns(r.uniform(0.01, 0.25)), len(c), c * r.uniform(0.1, 0.35))
    return norm(S.fades(stereo(x, 37), 0.001, 0.1))


# ---------------------------------------------------------------- shine and magic

def idea(seed=9, dur=1.0):
    r = S.rng(seed)
    n = S.ns(dur)
    x = ping(1568, dur, 0.35, r, ((1.0, 1.0), (2.0, 0.35), (3.0, 0.15), (4.16, 0.1)))
    x += 0.5 * burst(n, S.ns(0.07), n, ping(2093, dur, 0.3, r, ((1.0, 1.0), (2.0, 0.3))))
    return norm(S.fades(stereo(x[:n], 7), 0.001, 0.1), 0.8)


def sparkle(seed=10, dur=0.9):
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    for k in range(9):
        f = 2800 * 2 ** (k / 9) * r.uniform(0.97, 1.03)
        p = ping(f, 0.25, r.uniform(0.04, 0.09), r, ((1.0, 1.0), (2.01, 0.3)))
        x += burst(n, S.ns(0.02 + k * 0.06 + r.uniform(0, 0.02)), len(p), p * r.uniform(0.4, 0.9))
    return norm(S.fades(np.stack([x, np.roll(x, 61) * 0.9]), 0.001, 0.1), 0.75)


def spark(seed=11, dur=0.5):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    f = 120 + 30 * S.smooth_noise(n, r, 20.0)
    ph = np.cumsum(f) / S.SR
    buzz = S.bp(2 * (ph % 1.0) - 1, 300, 5000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 40 * t)))
    crk = np.zeros(n)
    for _ in range(30):
        i = r.integers(0, n - 300)
        crk[i:i + 200] += r.standard_normal(200) * np.exp(-np.arange(200) / 25)
    x = (0.4 * buzz + S.hp(crk, 2500)) * env_exp(n, 0.18, 0.003)
    return norm(S.fades(stereo(x, 43), 0.002, 0.05), 0.75)


def globe(seed=12, dur=1.2):
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    tt, rate = 0.0, 22.0
    while tt < dur - 0.03:                                          # bearing ticks, slowing down
        m = S.ns(0.02)
        k = S.bp(r.standard_normal(m), 600, 3500) * env_exp(m, 0.004, 0.0003)
        x += burst(n, S.ns(tt), m, k * r.uniform(0.5, 1.0))
        tt += 1.0 / rate
        rate = max(6.0, rate * 0.95)
    t = np.arange(n) / S.SR
    x += 0.3 * S.bp(S.colored(n, r, 1.0), 200, 1500) * np.interp(t, [0, 0.05, dur], [0, 1, 0])
    return norm(S.fades(stereo(x, 21), 0.002, 0.1), 0.8)


# ---------------------------------------------------------------- people

def pat(seed=13, dur=0.6):
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    for tt in (0.02, 0.15, 0.3, 0.42):
        m = S.ns(0.07)
        k = S.bp(r.standard_normal(m), 150, 2200) * env_exp(m, 0.015, 0.001)
        x += burst(n, S.ns(tt), m, k * r.uniform(0.7, 1.0))
    return norm(S.fades(stereo(x, 9), 0.001, 0.05), 0.8)


def _steps(seed, dur, rate, lo, hi, tau):
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    tt = 0.02
    while tt < dur - 0.08:
        m = S.ns(0.12)
        t = np.arange(m) / S.SR
        heel = np.sin(2 * np.pi * r.uniform(lo, lo * 1.3) * t) * np.exp(-t / tau)
        heel += 0.6 * S.bp(r.standard_normal(m), lo * 2, hi) * np.exp(-t / (tau * 0.6))
        x += burst(n, S.ns(tt), m, heel * r.uniform(0.7, 1.0))
        tt += 1.0 / rate * r.uniform(0.92, 1.08)
    return norm(S.fades(stereo(x, 15), 0.001, 0.08), 0.8)


def steps(seed=14, dur=1.4):
    return _steps(seed, dur, 2.8, 110, 2500, 0.03)


def run(seed=15, dur=1.0):
    return _steps(seed, dur, 6.0, 160, 3500, 0.02)


def clap(seed=16, dur=1.6):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = np.zeros(n)
    for _ in range(8):                                              # 8 people, each with an own tempo
        rate, tt = r.uniform(4.0, 5.5), r.uniform(0.0, 0.15)
        f0 = r.uniform(900, 1700)
        while tt < dur - 0.05:
            m = S.ns(0.04)
            k = S.bp(r.standard_normal(m), f0, f0 * 3.5) * env_exp(m, 0.006, 0.0005)
            x += burst(n, S.ns(tt), m, k * r.uniform(0.5, 1.0))
            tt += 1.0 / rate * r.uniform(0.9, 1.1)
    x *= np.interp(t, [0, 0.1, dur - 0.5, dur], [0.5, 1, 1, 0])
    return norm(np.stack([x, np.roll(x, 97)]), 0.8)


# ---------------------------------------------------------------- outdoors

def birds(seed=17, dur=3.5):
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    tt = 0.1
    while tt < dur - 0.3:
        for _ in range(r.integers(2, 5)):                           # a little phrase of chirps
            m = S.ns(r.uniform(0.05, 0.09))
            t = np.arange(m) / S.SR
            f = r.uniform(3200, 5200) * (1 + r.uniform(-0.25, 0.25) * t / t[-1])
            c = np.sin(2 * np.pi * np.cumsum(f) / S.SR) * np.sin(np.linspace(0, np.pi, m)) ** 2
            x += burst(n, S.ns(tt), m, c * r.uniform(0.4, 1.0))
            tt += r.uniform(0.07, 0.12)
        tt += r.uniform(0.25, 0.6)
    x += 0.05 * S.lp(S.colored(n, r, 1.5), 600)                     # distant town air
    return norm(S.fades(np.stack([x, np.roll(x, 300) * 0.8]), 0.4, 0.6), 0.6)


def sea(seed=18, dur=4.5):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    swell = 0.45 + 0.55 * np.sin(2 * np.pi * t / 2.2 - 1.2) ** 2
    L = S.bp(S.colored(n, r, 1.0), 120, 4500) * swell
    R = S.bp(S.colored(n, r, 1.0), 120, 4500) * np.roll(swell, S.ns(0.3))
    return norm(S.fades(np.stack([L, R]), 0.6, 0.8), 0.6)


def gulls(seed=19, dur=1.3):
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
        x += burst(n, S.ns(tt), m, c * r.uniform(0.7, 1.0))
    return norm(S.fades(np.stack([x * 0.8, np.roll(x, 120)]), 0.005, 0.1), 0.7)


def horn(seed=20, dur=2.2):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = np.zeros(n)
    for f, a in ((98.0, 1.0), (147.0, 0.7)):                        # a friendly fifth
        ph = np.cumsum(f * (1 + 0.003 * S.smooth_noise(n, r, 3.0))) / S.SR
        x += a * sum(np.sin(2 * np.pi * k * ph) / k ** 1.1 for k in range(1, 14))
    x = S.lp(x, 1100) * np.interp(t, [0, 0.12, 1.6, 2.0, dur], [0, 1, 1, 0.15, 0])
    echo = np.zeros(n)
    d = S.ns(0.28)
    echo[d:] = S.lp(x, 600)[:-d] * 0.3
    return norm(S.fades(np.stack([x + echo, x + np.roll(echo, 400)]), 0.01, 0.15), 0.85)


SOUNDS = (("chalk", chalk), ("tap", tap), ("pen", pen), ("paper", paper), ("slide", slide), ("thud", thud),
          ("coins", coins), ("bag", bag), ("idea", idea), ("sparkle", sparkle), ("spark", spark),
          ("globe", globe), ("pat", pat), ("steps", steps), ("run", run), ("clap", clap), ("birds", birds),
          ("sea", sea), ("gulls", gulls), ("horn", horn))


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
