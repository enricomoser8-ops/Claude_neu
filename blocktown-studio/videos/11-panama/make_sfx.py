"""Synthesised story sounds of 11-panama (numpy + scipy, tools/montage/dsp.py): writes videos/11-panama/sfx/*.wav,
read by sfx_story.json (the .wav files are not in git: run this once before mix_enno.py).

    python videos/11-panama/make_sfx.py

market.wav    the harbour market: a murmur of voices, a few calls, light clatter (2.4 s, fades in and out)
jungle.wav    the jungle: humid air, insects, two tropical bird calls (3.0 s, fades in and out)
steps.wav     several boots walking on a soft muddy path (1.6 s)
coin.wav      a coin dropped into a palm: two small clinks (0.4 s)
horn.wav      the paddle steamer's whistle: a friendly steam whistle, short-long (1.6 s)
shovel.wav    the steam shovel: steam chuffs, a chain rattling over the sheave, a deep engine (1.3 s)
dump.wav      clay falling from the bucket into the dump car: a heavy thud and rumble (0.8 s)
train.wav     the little locomotive chuffing slowly, a far whistle (1.3 s)
ship.wav      a steamship in calm water: soft water at the bow and a low engine (1.8 s, fades in and out)
dig.wav       shovels biting into clay, rhythmically (1.6 s)
crowd.wav     workers cheering and calling out (1.4 s)
flash.wav     magnesium flash powder: a soft 'whoomph' and a crackle (0.7 s)
paper.wav     newspapers fluttering away (0.8 s)
marker.wav    a red line drawn across the map (a felt / chalk stroke) (0.9 s)
weave.wav     straw strands woven: a dry rhythmic rustle and small ticks (1.6 s)
leaf.wav      a palm leaf bent and snapped off its stalk, a rustle (0.6 s)
timelapse.wav months in a second: weaving ticks speeding up and a rising airy whirr (1.2 s)
cheer.wav     a few villagers cheer (1.0 s)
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


def _voices(r, n, count, f_lo, f_hi, t_max, dur_lo=0.4, dur_hi=1.0, rise=0.2):
    """Vowel-like voices on many pitches ('ah', 'oh'), each with a small pitch movement."""
    x = np.zeros(n)
    for _ in range(count):
        f0 = r.uniform(f_lo, f_hi)
        t0 = r.uniform(0.0, t_max)
        m = S.ns(r.uniform(dur_lo, dur_hi))
        tv = np.arange(m) / S.SR
        f = f0 * (1 + rise * np.interp(tv, [0, 0.12, tv[-1]], [0, 1, 0.6])) * (1 + 0.012 * np.sin(2 * np.pi * 5 * tv))
        ph = np.cumsum(f) / S.SR
        v = sum(np.sin(2 * np.pi * k * ph) / k for k in range(1, 12))
        v = S.reson(v, r.uniform(600, 950), 4) + 0.6 * S.reson(v, r.uniform(1100, 1500), 5)
        v *= np.interp(tv, [0, 0.05, tv[-1] * 0.6, tv[-1]], [0, 1, 0.7, 0])
        put(x, v * r.uniform(0.3, 1.0), t0)
    return x


def _steps(seed, dur, rate, lo, hi, tau, people=1, squish=0.0):
    """Footsteps of `people` walkers (not in step); squish = a wet mud component."""
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    for p in range(people):
        tt = 0.02 + r.uniform(0, 0.25)
        while tt < dur - 0.08:
            m = S.ns(0.14)
            t = np.arange(m) / S.SR
            heel = np.sin(2 * np.pi * r.uniform(lo, lo * 1.3) * t) * np.exp(-t / tau)
            heel += 0.5 * S.bp(r.standard_normal(m), lo * 2, hi) * np.exp(-t / (tau * 0.6))
            if squish:
                heel += squish * S.bp(r.standard_normal(m), 250, 1400) * np.interp(t, [0, 0.03, 0.12, t[-1]],
                                                                                [0, 1, 0.2, 0])
            put(x, heel * r.uniform(0.6, 1.0) * (1.0 if p == 0 else 0.6), tt)
            tt += 1.0 / rate * r.uniform(0.92, 1.08)
    return norm(S.fades(stereo(x, 15), 0.001, 0.08), 0.8)


# ---------------------------------------------------------------- 1850: the market, the jungle, the steamer
def market(seed=1, dur=2.4):
    r = S.rng(seed)
    n = S.ns(dur)
    mur = S.bp(S.colored(n, r, 0.8), 200, 1600) * (0.5 + 0.5 * np.abs(S.smooth_noise(n, r, 2.5))) * 0.35
    v = _voices(r, n, 10, 120, 300, dur - 0.6, rise=0.08) * 0.35
    calls = _voices(r, n, 2, 220, 360, dur - 0.9, 0.35, 0.6, rise=0.3)
    x = mur + norm(v) * 0.45 + norm(calls) * 0.35
    for _ in range(6):                                             # crates, baskets, a pot set down
        put(x, S.modal(0.1, [(r.uniform(300, 600), 1.0, 0.02), (r.uniform(900, 1500), 0.4, 0.01)], r),
            r.uniform(0.2, dur - 0.3), r.uniform(0.1, 0.25))
    return norm(S.fades(np.stack([x, np.roll(x, 173)]), 0.5, 0.7), 0.6)


def jungle(seed=2, dur=3.0):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    air = S.bp(S.colored(n, r, 1.3), 100, 2500) * 0.3
    ins = S.bp(r.standard_normal(n), 4500, 7500) * (0.5 + 0.5 * np.sin(2 * np.pi * 28 * t) ** 2) * 0.08
    x = air + ins
    for tt, f0, k in ((0.5, 1800, 3), (1.7, 2300, 2)):             # two bird calls (a whistled 'tu-tu-tuu')
        for j in range(k):
            m = S.ns(0.12 if j < k - 1 else 0.25)
            tv = np.arange(m) / S.SR
            f = f0 * (1.0 + 0.15 * j) * np.interp(tv, [0, tv[-1]], [1.0, 0.85])
            c = np.sin(S.phase(f)) * np.sin(np.linspace(0, np.pi, m)) ** 0.8
            put(x, c * 0.35, tt + j * 0.16)
    return norm(S.fades(np.stack([x, np.roll(x, 211)]), 0.6, 0.8), 0.6)


def steps(seed=3, dur=1.6):
    return _steps(seed, dur, 2.4, 80, 1800, 0.035, people=3, squish=0.5)


def coin(seed=4, dur=0.4):
    r = S.rng(seed)
    x = np.zeros(S.ns(dur))
    for tt, g in ((0.0, 1.0), (0.09, 0.5)):
        put(x, S.modal(0.25, [(r.uniform(3900, 4300), 1.0, 0.08), (r.uniform(6100, 6600), 0.6, 0.05),
                              (r.uniform(8800, 9400), 0.3, 0.03)], r), tt, g)
    return norm(S.fades(stereo(x, 17), 0.0005, 0.05), 0.7)


def horn(seed=5, dur=1.6):
    """A steam whistle (a bright chord, breathy), short then long, with a harbour echo."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = np.zeros(n)
    for f, a in ((392.0, 1.0), (493.9, 0.7), (587.3, 0.5)):
        ph = np.cumsum(f * (1 + 0.004 * S.smooth_noise(n, r, 4.0))) / S.SR
        x += a * (np.sin(2 * np.pi * ph) + 0.3 * np.sin(4 * np.pi * ph))
    x += S.bp(S.colored(n, r, 0.3), 1500, 6000) * 0.25
    x *= np.interp(t, [0, 0.03, 0.22, 0.27, 0.38, 0.42, 1.2, 1.45, dur], [0, 1, 1, 0, 0, 1, 1, 0.1, 0])
    echo = np.zeros(n)
    d = S.ns(0.28)
    echo[d:] = S.lp(x, 2500)[:-d] * 0.25
    return norm(S.fades(np.stack([x + echo, x + np.roll(echo, 300)]), 0.005, 0.1), 0.8)


# ---------------------------------------------------------------- 1906: the cut
def shovel(seed=6, dur=1.3):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    eng = S.lp(np.sin(S.phase(np.full(n, 46.0))) + 0.5 * np.sin(S.phase(np.full(n, 92.0))), 400) * 0.35
    x = eng + S.lp(S.colored(n, r, 1.2), 300) * 0.15
    tt = 0.05
    while tt < dur - 0.1:                                          # steam chuffs
        m = S.ns(0.18)
        put(x, S.bp(r.standard_normal(m), 400, 5000) * env_exp(m, 0.06, 0.005), tt, 0.5)
        tt += 0.32 * r.uniform(0.95, 1.05)
    tt = 0.2
    while tt < 1.0:                                                # the chain over the sheave
        put(x, click(r, 0.012, 1500, 0.003), tt, r.uniform(0.15, 0.3))
        tt += 0.05 * r.uniform(0.9, 1.1)
    x *= np.interp(t, [0, 0.08, dur - 0.2, dur], [0, 1, 1, 0])
    return norm(S.fades(np.stack([x, np.roll(x, 23)]), 0.01, 0.05), 0.75)


def dump(seed=7, dur=0.8):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = S.lp(S.colored(n, r, 1.5), 500) * np.interp(t, [0, 0.03, 0.25, dur], [0, 1, 0.4, 0])
    put(x, S.modal(0.4, [(55, 1.0, 0.12), (110, 0.6, 0.08), (230, 0.3, 0.05)], r), 0.02, 1.2)
    for _ in range(14):                                            # clumps
        put(x, S.lp(r.standard_normal(S.ns(0.05)), 900) * env_exp(S.ns(0.05), 0.01), r.uniform(0.02, 0.45),
            r.uniform(0.2, 0.5))
    return norm(S.fades(np.stack([x, np.roll(x, 19)]), 0.001, 0.1), 0.8)


def train(seed=8, dur=1.3):
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    tt = 0.03
    k = 0
    while tt < dur - 0.1:
        m = S.ns(0.16)
        put(x, S.bp(r.standard_normal(m), 250, 4000) * env_exp(m, 0.05, 0.004), tt, 0.9 if k % 2 == 0 else 0.55)
        tt += 0.19 * r.uniform(0.97, 1.03)
        k += 1
    x += S.lp(S.colored(n, r, 1.4), 200) * 0.2
    for _ in range(5):                                             # wheels over rail joints
        put(x, S.modal(0.06, [(r.uniform(700, 900), 1.0, 0.01), (r.uniform(1800, 2200), 0.4, 0.006)], r),
            r.uniform(0.1, dur - 0.1), 0.25)
    return norm(S.fades(np.stack([x, np.roll(x, 29)]), 0.02, 0.12), 0.75)


def ship(seed=9, dur=1.8):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    wash = S.bp(S.colored(n, r, 0.9), 150, 4000) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 1.2) ** 2) * 0.5
    eng = S.lp(np.sin(S.phase(np.full(n, 38.0))) * (0.7 + 0.3 * np.sin(2 * np.pi * 6 * t)), 300) * 0.3
    x = wash + eng
    return norm(S.fades(np.stack([x, np.roll(x, 151)]), 0.4, 0.5), 0.6)


def dig(seed=10, dur=1.6):
    """Shovels biting into wet clay (a crunchy scrape and a dull thud) at a working rhythm, two men."""
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    for p in range(2):
        tt = 0.05 + p * 0.35
        while tt < dur - 0.2:
            m = S.ns(0.22)
            tv = np.arange(m) / S.SR
            scrape = S.bp(r.standard_normal(m), 700, 5000) * np.interp(tv, [0, 0.02, 0.15, tv[-1]], [0, 1, 0.3, 0])
            thud = S.modal(0.15, [(r.uniform(90, 130), 1.0, 0.04), (r.uniform(300, 400), 0.4, 0.02)], r)
            put(x, scrape * 0.6, tt, 1.0 if p == 0 else 0.6)
            put(x, thud, tt + 0.02, 0.8 if p == 0 else 0.5)
            tt += 0.8 * r.uniform(0.95, 1.05)
    return norm(S.fades(np.stack([x, np.roll(x, 27)]), 0.002, 0.08), 0.8)


def crowd(seed=11, dur=1.4):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = norm(_voices(r, n, 10, 110, 240, 0.4, 0.5, 1.1, rise=0.25)) * 0.8
    x *= np.interp(t, [0, 0.1, dur - 0.4, dur], [0.3, 1, 0.8, 0])
    return norm(np.stack([x, np.roll(x, 97)]), 0.75)


def flash(seed=12, dur=0.7):
    """Magnesium flash powder: a soft low 'whoomph' (filtered noise burst) and a short bright crackle."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    body = S.lp(S.colored(n, r, 1.0), 900) * np.interp(t, [0, 0.015, 0.12, 0.5, dur], [0, 1, 0.5, 0.08, 0])
    x = norm(body) * 0.8
    for _ in range(40):
        tm = r.uniform(0.005, 0.25)
        put(x, click(r, 0.006, 3000, 0.0008), tm, r.uniform(0.1, 0.5) * np.exp(-tm / 0.1))
    return norm(S.fades(stereo(x, 41), 0.001, 0.1), 0.8)


# ---------------------------------------------------------------- the city, Ecuador
def paper(seed=13, dur=0.8):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    env = np.interp(t, [0, 0.05, 0.3, dur], [0, 1, 0.6, 0])
    x = S.bp(S.colored(n, r, 0.3), 600, 8000) * env * 0.5
    flap = S.bp(S.colored(n, r, 0.2), 900, 5000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 17 * t))) * env * 0.4
    x += flap
    for _ in range(50):
        tm = r.uniform(0, dur - 0.02)
        put(x, click(r, 0.006, 1500, 0.001), tm, r.uniform(0.2, 0.8) * np.interp(tm, t, env))
    return norm(S.fades(np.stack([x, np.roll(x, 31)]), 0.005, 0.05), 0.7)


def marker(seed=14, dur=0.9):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    stroke = S.bp(S.colored(n, r, 0.3), 1200, 8000) * (0.7 + 0.3 * np.abs(S.smooth_noise(n, r, 25.0)))
    x = stroke * np.interp(t, [0, 0.04, 0.75, 0.82, dur], [0, 1, 0.9, 0, 0]) * 0.5
    return norm(S.fades(np.stack([x, np.roll(x, 13)]), 0.005, 0.03), 0.6)


def weave(seed=15, dur=1.6, rate=6.0):
    r = S.rng(seed)
    n = S.ns(dur)
    x = S.bp(S.colored(n, r, 0.4), 1500, 8000) * (0.3 + 0.7 * np.abs(S.smooth_noise(n, r, 8.0))) * 0.15
    tt = 0.03
    while tt < dur - 0.05:
        m = S.ns(0.07)
        tv = np.arange(m) / S.SR
        put(x, S.bp(r.standard_normal(m), 2000, 9000) * np.sin(np.pi * tv / tv[-1]) * 0.5, tt, r.uniform(0.5, 1.0))
        put(x, click(r, 0.006, 3000, 0.001), tt + 0.05, r.uniform(0.1, 0.3))
        tt += 1.0 / rate * r.uniform(0.85, 1.15)
    return norm(S.fades(np.stack([x, np.roll(x, 21)]), 0.02, 0.1), 0.65)


def leaf(seed=16, dur=0.6):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = S.bp(S.colored(n, r, 0.4), 800, 7000) * np.interp(t, [0, 0.05, 0.2, 0.3, dur], [0, 0.6, 0.3, 0.8, 0]) * 0.5
    put(x, S.modal(0.08, [(r.uniform(1400, 1700), 1.0, 0.012), (r.uniform(3000, 3600), 0.5, 0.006)], r), 0.22, 0.9)
    put(x, S.bp(r.standard_normal(S.ns(0.03)), 2000, 8000) * env_exp(S.ns(0.03), 0.005), 0.22, 0.6)
    return norm(S.fades(np.stack([x, np.roll(x, 33)]), 0.005, 0.05), 0.7)


def timelapse(seed=17, dur=1.2):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = np.zeros(n)
    tt = 0.02
    while tt < dur - 0.05:
        put(x, S.bp(r.standard_normal(S.ns(0.03)), 2500, 9000) * env_exp(S.ns(0.03), 0.006), tt, r.uniform(0.3, 0.7))
        tt += np.interp(tt, [0, dur], [0.08, 0.025]) * r.uniform(0.9, 1.1)
    f = np.interp(t, [0, dur], [220, 620])
    whirr = S.bp(np.sin(S.phase(f)) * 0.4 + S.colored(n, r, 0.5) * 0.6, 200, 4000) * 0.3
    x += whirr * np.interp(t, [0, 0.2, dur - 0.15, dur], [0, 1, 1, 0])
    return norm(S.fades(np.stack([x, np.roll(x, 37)]), 0.005, 0.06), 0.7)


def cheer(seed=18, dur=1.0):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = norm(_voices(r, n, 5, 160, 380, 0.15, 0.4, 0.8, rise=0.3)) * 0.8
    cl = np.zeros(n)
    for _ in range(4):
        tt, rate = r.uniform(0.05, 0.2), r.uniform(4.0, 5.5)
        f0 = r.uniform(900, 1600)
        while tt < dur - 0.05:
            m = S.ns(0.04)
            put(cl, S.bp(r.standard_normal(m), f0, f0 * 3.5) * env_exp(m, 0.006, 0.0005) * r.uniform(0.5, 1.0), tt)
            tt += 1.0 / rate * r.uniform(0.9, 1.1)
    x += norm(cl) * 0.4
    x *= np.interp(t, [0, 0.06, dur - 0.3, dur], [0.3, 1, 0.8, 0])
    return norm(np.stack([x, np.roll(x, 89)]), 0.75)


SOUNDS = (("market", market), ("jungle", jungle), ("steps", steps), ("coin", coin), ("horn", horn),
          ("shovel", shovel), ("dump", dump), ("train", train), ("ship", ship), ("dig", dig), ("crowd", crowd),
          ("flash", flash), ("paper", paper), ("marker", marker), ("weave", weave), ("leaf", leaf),
          ("timelapse", timelapse), ("cheer", cheer))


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
