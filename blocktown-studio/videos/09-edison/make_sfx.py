"""Synthesised story sounds of 09-edison (numpy + scipy, tools/montage/dsp.py): writes videos/09-edison/sfx/*.wav,
read by sfx_story.json (the .wav files are not in git: run this once before mix_enno.py).

    python videos/09-edison/make_sfx.py

door.wav      the lab door swings open: a wooden creak and a latch click (0.8 s)
flash.wav     the magnesium flash: a soft "whoomph" with a crackle (0.7 s)
scribble.wav  a pencil scribbling in a notepad (1.0 s)
gasout.wav    the gas flame goes out: a short soft hiss that dies (0.6 s)
switch.wav    the knife switch closes (metal clack) and a faint electric hum swells (1.2 s)
fizz.wav      the filament flares and burns through: a crackling fizz and a tiny pop (0.6 s)
clink.wav     a glass bulb set down on a wooden tray (0.35 s)
ticking.wav   the wall clock racing: fast ticks (1.6 s)
crowd.wav     a few people cheering (1.6 s)
paper.wav     a newspaper shaken (0.7 s)
steps.wav     hurried footsteps on cobbles (1.4 s)
gasp.wav      an audience gasps "oh!" (0.9 s)
applause.wav  a hall applauding (1.6 s)
gavel.wav     one gavel knock on the sound block, with a short room echo (0.7 s)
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


def door(seed=1, dur=0.8):
    """A wooden door creak (a slow stick-slip: a train of tiny resonant clicks whose rate glides) + the latch."""
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    tt, k = 0.06, 0
    while tt < 0.62:
        rate = 90 + 160 * np.sin(np.pi * (tt - 0.06) / 0.56)
        m = S.ns(0.012)
        put(x, S.reson(r.standard_normal(m), r.uniform(600, 760), 18) * env_exp(m, 0.003, 0.0003), tt,
            0.6 + 0.4 * np.sin(np.pi * (tt - 0.06) / 0.56))
        tt += 1.0 / rate
        k += 1
    put(x, click(r, 0.02, 1500, 0.003), 0.02, 2.5)                    # the latch
    x = S.bp(x, 250, 5000)
    return norm(S.fades(stereo(x, 23), 0.002, 0.08), 0.7)


def flash(seed=2, dur=0.7):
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


def scribble(seed=3, dur=1.0):
    """A pencil on paper: bursts of fine scratchy noise in strokes."""
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    tt = 0.02
    while tt < dur - 0.1:
        L = r.uniform(0.06, 0.16)
        m = S.ns(L)
        tv = np.arange(m) / S.SR
        st = S.bp(r.standard_normal(m), 1800, 9000) * np.sin(np.pi * tv / L) ** 0.6
        st *= 0.6 + 0.4 * np.sin(2 * np.pi * r.uniform(14, 22) * tv) ** 2
        put(x, st * r.uniform(0.5, 1.0), tt)
        tt += L + r.uniform(0.02, 0.07)
    return norm(S.fades(stereo(x, 17), 0.005, 0.05), 0.55)


def gasout(seed=4, dur=0.6):
    """The gas flame goes out: a soft breathy hiss that fades with a tiny 'pff'."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = S.bp(S.colored(n, r, 0.4), 900, 7000) * np.interp(t, [0, 0.03, 0.25, dur], [0, 1, 0.35, 0])
    m = S.ns(0.08)
    put(x, S.lp(r.standard_normal(m), 700) * env_exp(m, 0.02, 0.003), 0.22, 1.2)
    return norm(S.fades(stereo(x, 29), 0.003, 0.08), 0.6)


def switch(seed=5, dur=1.2):
    """A heavy knife switch: the copper blade snaps into its clips (two metal clicks), then a faint hum swells."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = np.zeros(n)
    hit = S.modal(0.18, [(2300, 1.0, 0.02), (3700, 0.6, 0.012), (5400, 0.4, 0.008), (1250, 0.5, 0.03)], r)
    put(x, hit, 0.01)
    put(x, click(r, 0.02, 2000, 0.002), 0.01, 0.4)
    put(x, 0.6 * S.modal(0.12, [(2600, 1.0, 0.015), (4100, 0.5, 0.01)], r), 0.045)
    hum = sum(np.sin(2 * np.pi * f * t) / k for k, f in ((1, 120.0), (2, 240.0), (3, 360.0)))
    hum = S.bp(hum + 0.2 * S.colored(n, r, 1.0), 90, 2000) * np.interp(t, [0, 0.1, 0.45, 0.9, dur], [0, 0, 0.12,
                                                                                                    0.1, 0])
    x += hum
    return norm(S.fades(stereo(x, 19), 0.001, 0.1), 0.75)


def fizz(seed=6, dur=0.6):
    """The filament flares and burns through: a crackling fizz rising, then a tiny glassy pop."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = S.hp(r.standard_normal(n), 2500) * np.interp(t, [0, 0.05, 0.2, 0.26, dur], [0, 0.4, 0.8, 0.05, 0]) * 0.4
    for _ in range(60):
        tm = r.uniform(0.0, 0.24)
        put(x, click(r, 0.004, 3500, 0.0006), tm, r.uniform(0.2, 0.8))
    put(x, S.modal(0.2, [(3100, 0.8, 0.03), (4700, 0.5, 0.02), (6900, 0.3, 0.012)], r), 0.24, 0.9)
    return norm(S.fades(stereo(x, 13), 0.002, 0.08), 0.7)


def clink(seed=7, dur=0.35):
    """A glass bulb set down on a wooden tray: a soft wooden tap + a small glass ring."""
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    put(x, S.modal(0.1, [(420, 1.0, 0.018), (980, 0.5, 0.01)], r) * 0.6, 0.005)
    put(x, S.modal(0.3, [(3400, 0.6, 0.06), (5200, 0.4, 0.04), (7900, 0.25, 0.025)], r) * 0.5, 0.008)
    return norm(S.fades(stereo(x, 11), 0.001, 0.05), 0.6)


def ticking(seed=8, dur=1.6):
    """The wall clock racing (time lapse): ticks speeding up, alternating tick / tock."""
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    tt, k = 0.02, 0
    while tt < dur - 0.05:
        f0 = 2900 if k % 2 else 2300
        put(x, S.modal(0.05, [(f0, 1.0, 0.006), (f0 * 1.7, 0.5, 0.004)], r) * 0.8, tt)
        put(x, click(r, 0.01, 1800, 0.001), tt, 0.4)
        tt += max(0.045, 0.16 - 0.11 * tt / dur)
        k += 1
    return norm(S.fades(stereo(x, 9), 0.002, 0.06), 0.6)


def _voices(r, n, count, f_lo, f_hi, t_max, shape, dur_lo=0.5, dur_hi=1.2):
    x = np.zeros(n)
    for _ in range(count):
        f0 = r.uniform(f_lo, f_hi)
        t0 = r.uniform(0.0, t_max)
        m = S.ns(r.uniform(dur_lo, dur_hi))
        tv = np.arange(m) / S.SR
        f = f0 * (1 + shape * np.interp(tv, [0, 0.12, tv[-1]], [0, 1, -0.3])) * (1 + 0.01 * np.sin(2 * np.pi * 5 * tv))
        ph = np.cumsum(f) / S.SR
        v = sum(np.sin(2 * np.pi * k * ph) / k for k in range(1, 12))
        v = S.reson(v, r.uniform(650, 850), 4) + 0.6 * S.reson(v, r.uniform(1000, 1300), 5)
        v *= np.interp(tv, [0, 0.05, tv[-1] * 0.6, tv[-1]], [0, 1, 0.6, 0])
        put(x, v * r.uniform(0.4, 1.0), t0)
    return norm(x)


def _claps(r, n, people, t0, rate_lo=4.0, rate_hi=5.5):
    cl = np.zeros(n)
    dur = n / S.SR
    for _ in range(people):
        rate, tt = r.uniform(rate_lo, rate_hi), t0 + r.uniform(0.0, 0.25)
        f0 = r.uniform(900, 1700)
        while tt < dur - 0.05:
            m = S.ns(0.04)
            put(cl, S.bp(r.standard_normal(m), f0, f0 * 3.5) * env_exp(m, 0.006, 0.0005) * r.uniform(0.5, 1.0), tt)
            tt += 1.0 / rate * r.uniform(0.9, 1.1)
    return norm(cl)


def crowd(seed=9, dur=1.6):
    """A few people cheering (rising 'hey!' vowels) and a few claps."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = _voices(r, n, 9, 150, 330, 0.3, 0.25) * 0.7 + _claps(r, n, 5, 0.2) * 0.4
    x *= np.interp(t, [0, 0.1, dur - 0.5, dur], [0.3, 1, 0.8, 0])
    return norm(np.stack([x, np.roll(x, 97)]), 0.8)


def paper(seed=10, dur=0.7):
    """A newspaper shaken in the air: crisp crackles in waves."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    env = 0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 2.6 * t)) * np.interp(t, [0, 0.05, dur - 0.1, dur], [0, 1, 1, 0])
    x = S.bp(S.colored(n, r, 0.3), 800, 9000) * env * 0.5
    for _ in range(80):
        tm = r.uniform(0, dur - 0.02)
        put(x, click(r, 0.006, 1500, 0.001), tm, r.uniform(0.2, 1.0) * np.interp(tm, t, env))
    return norm(S.fades(stereo(x, 31), 0.005, 0.05), 0.65)


def steps(seed=11, dur=1.4):
    """Hurried footsteps (hard heels) on cobbles."""
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    tt = 0.03
    while tt < dur - 0.08:
        m = S.ns(0.1)
        tv = np.arange(m) / S.SR
        heel = np.sin(2 * np.pi * r.uniform(120, 150) * tv) * np.exp(-tv / 0.025)
        heel += 0.7 * S.bp(r.standard_normal(m), 400, 4000) * np.exp(-tv / 0.012)
        put(x, heel * r.uniform(0.75, 1.0), tt)
        tt += 0.235 * r.uniform(0.95, 1.05)
    return norm(S.fades(stereo(x, 15), 0.001, 0.08), 0.75)


def gasp(seed=12, dur=0.9):
    """An audience gasps: many breathy 'oh!' voices together (rising then falling)."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    v = _voices(r, n, 16, 170, 360, 0.08, 0.18, 0.4, 0.75) * 0.6
    breath = S.bp(S.colored(n, r, 0.5), 500, 4000) * np.interp(t, [0, 0.04, 0.3, dur], [0, 1, 0.3, 0]) * 0.5
    x = v + norm(breath) * 0.35
    x *= np.interp(t, [0, 0.04, 0.5, dur], [0, 1, 0.6, 0])
    return norm(np.stack([x, np.roll(x, 113)]), 0.75)


def applause(seed=13, dur=1.6):
    """A full hall applauding (many hands) with a little room."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = _claps(r, n, 30, 0.0, 4.5, 6.5) * np.interp(t, [0, 0.25, dur - 0.4, dur], [0.2, 1, 0.9, 0])
    ir = S.make_ir(1.2, seed)
    y = S.convolve_st(np.stack([x, np.roll(x, 173)]), ir)[:, :n]
    return norm(S.fades(y * 0.6 + np.stack([x, np.roll(x, 173)]) * 0.4, 0.01, 0.2), 0.75)


def gavel(seed=14, dur=0.7):
    """One gavel knock: a hard wooden hit on the sound block, a short courtroom echo."""
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    hit = S.modal(0.25, [(310, 1.0, 0.035), (720, 0.7, 0.02), (1350, 0.45, 0.012), (2400, 0.3, 0.006)], r)
    put(x, hit, 0.005)
    put(x, click(r, 0.015, 1200, 0.002), 0.005, 0.8)
    ir = S.make_ir(0.9, seed)
    y = S.convolve_st(np.stack([x, x]), ir)[:, :n]
    return norm(S.fades(np.stack([x, x]) + 0.35 * y, 0.001, 0.12), 0.85)


SOUNDS = (("door", door), ("flash", flash), ("scribble", scribble), ("gasout", gasout), ("switch", switch),
          ("fizz", fizz), ("clink", clink), ("ticking", ticking), ("crowd", crowd), ("paper", paper),
          ("steps", steps), ("gasp", gasp), ("applause", applause), ("gavel", gavel))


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
