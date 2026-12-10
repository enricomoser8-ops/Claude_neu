"""Synthesised story sounds of 04-blitz (numpy + scipy, tools/montage/dsp.py): writes videos/04-blitz/sfx/*.wav,
read by sfx_story.json (the .wav files are not in git: run this once before mix_enno.py).

    python videos/04-blitz/make_sfx.py

thunder.wav   close lightning: a sharp crack, then a long rolling rumble (2.8 s)
zap.wav       cartoon electric zap: buzzing saw tones chopped at 30 Hz + crackles (0.7 s)
engine.wav    the old pickup: a starter whirr, then the engine revving up and driving off (2.0 s)
splash.wav    something jumps out of the pond: a splash + droplets (0.9 s)
sizzle.wav    the hair burning: hiss + little crackles (1.3 s)
rain.wav      steady rain (4 s, fades in and out)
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


def thunder(seed=1, dur=2.8):
    r = S.rng(seed)
    n = S.ns(dur)
    crack = S.hp(S.colored(n, r, 0.3), 1200) * env_exp(n, 0.05, 0.001) * 1.4
    crack2 = np.zeros(n)
    i = S.ns(0.06)
    crack2[i:] = (S.hp(S.colored(n - i, r, 0.5), 600) * env_exp(n - i, 0.08, 0.001))[: n - i] * 0.8
    roll = S.lp(S.colored(n, r, 2.0), 220, order=3)
    mod = 0.55 + 0.45 * np.abs(S.smooth_noise(n, r, 6.0))
    rumble = roll * mod * env_exp(n, 0.9, 0.08)
    mono = crack + crack2 + rumble * 1.6
    L = mono + 0.25 * S.lp(S.colored(n, r, 2.0), 160) * env_exp(n, 0.8, 0.1)
    R = mono + 0.25 * S.lp(S.colored(n, r, 2.0), 160) * env_exp(n, 0.8, 0.1)
    return norm(S.fades(np.stack([L, R]), 0.001, 0.3))


def zap(seed=2, dur=0.7):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    f = 95 + 40 * S.smooth_noise(n, r, 25.0)
    ph = np.cumsum(f) / S.SR
    saw = 2 * (ph % 1.0) - 1 + 0.6 * (2 * ((ph * 2.02) % 1.0) - 1) + 0.4 * (2 * ((ph * 3.97) % 1.0) - 1)
    chop = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 30 * t))
    buzz = S.bp(saw, 150, 6000) * chop
    crk = np.zeros(n)
    for _ in range(40):
        i = r.integers(0, n - 400)
        crk[i:i + 300] += r.standard_normal(300) * np.exp(-np.arange(300) / 40) * r.uniform(0.5, 1.5)
    x = (buzz * 0.7 + S.hp(crk, 2000) * 0.8) * env_exp(n, 0.35, 0.003)
    return norm(S.fades(np.stack([x, np.roll(x, 37)]), 0.002, 0.05))


def engine(seed=3, dur=2.0):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    st = S.ns(0.45)
    whirr = np.zeros(n)                                    # the starter motor
    tw = t[:st]
    whirr[:st] = np.sign(np.sin(2 * np.pi * (16 * tw) * 1.0)) * 0.3 * S.bp(r.standard_normal(st), 300, 1500)[:st]
    f0 = np.interp(t, [0, 0.45, 0.7, 1.2, 2.0], [0, 0, 32, 70, 82])
    ph = np.cumsum(f0) / S.SR
    firing = sum(np.sin(2 * np.pi * k * ph) / k ** 0.8 for k in range(1, 12))
    firing *= (t > 0.45)
    body = S.lp(firing, 900) + 0.25 * S.lp(S.colored(n, r, 1.5), 400) * (t > 0.45)
    x = whirr + body * np.interp(t, [0, 0.45, 0.6, 1.6, 2.0], [0, 0, 1, 1, 0.5])
    return norm(S.fades(S.st(x), 0.005, 0.2))


def splash(seed=4, dur=0.9):
    r = S.rng(seed)
    n = S.ns(dur)
    x = S.bp(S.colored(n, r, 0.6), 350, 5000) * env_exp(n, 0.16, 0.004)
    for _ in range(10):                                    # droplets
        i = S.ns(r.uniform(0.12, 0.75))
        m = S.ns(0.05)
        if i + m >= n:
            continue
        tt = np.arange(m) / S.SR
        f = r.uniform(1200, 3200) * (1 + 0.6 * tt / 0.05)
        x[i:i + m] += np.sin(2 * np.pi * np.cumsum(f) / S.SR) * np.exp(-tt / 0.012) * r.uniform(0.15, 0.35)
    return norm(S.fades(np.stack([x, np.roll(x, 53)]), 0.002, 0.1))


def sizzle(seed=5, dur=1.3):
    r = S.rng(seed)
    n = S.ns(dur)
    hiss = S.hp(S.colored(n, r, 0.0), 3000) * (0.6 + 0.4 * np.abs(S.smooth_noise(n, r, 8.0)))
    crk = np.zeros(n)
    for _ in range(60):
        i = r.integers(0, n - 200)
        crk[i:i + 150] += r.standard_normal(150) * np.exp(-np.arange(150) / 25)
    x = (hiss * 0.5 + S.hp(crk, 1500)) * np.interp(np.arange(n), [0, S.ns(0.05), n - S.ns(0.4), n], [0, 1, 1, 0])
    return norm(np.stack([x, np.roll(x, 29)]))


def rain(seed=6, dur=4.0):
    r = S.rng(seed)
    n = S.ns(dur)
    base = S.bp(S.colored(n, r, 0.8), 600, 9000)
    drops = np.zeros(n)
    for _ in range(int(dur * 120)):
        i = r.integers(0, n - 100)
        drops[i:i + 80] += r.standard_normal(80) * np.exp(-np.arange(80) / 12) * r.uniform(0.2, 1.0)
    x = base * 0.5 + S.hp(drops, 2500) * 0.6
    return norm(S.fades(np.stack([x, np.roll(x, 211)]), 0.5, 0.8), 0.7)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (("thunder", thunder), ("zap", zap), ("engine", engine), ("splash", splash),
                     ("sizzle", sizzle), ("rain", rain)):
        p = os.path.join(OUT, f"{name}.wav")
        S.write_wav(p, fn(), bits=16)
        print("wrote", p)


if __name__ == "__main__":
    main()
