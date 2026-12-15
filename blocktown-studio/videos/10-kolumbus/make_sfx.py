"""Synthesised story sounds of 10-kolumbus (numpy + scipy, tools/montage/dsp.py): writes videos/10-kolumbus/sfx/*.wav,
read by sfx_story.json (the .wav files are not in git: run this once before mix_enno.py).

    python videos/10-kolumbus/make_sfx.py

laugh.wav     the scholars laugh at Kolumbus: a few 'ha-ha-ha' voices on different pitches (1.1 s)
laugh1.wav    one man laughs, relieved (Kolumbus on the beach) (0.9 s)
paper.wav     a page / a map lifted or thrown: dry paper rustle (0.6 s)
scratch.wav   the writer's quill scratching on paper (1.1 s)
spin.wav      a globe given a turn: a soft whirr with slowing ticks of the bearing (0.9 s)
murmur.wav    men arguing at the table: low mumbling voices (1.2 s)
slide.wav     the little ship model pushed west across the parchment chart (1.3 s)
slide_end.wav the ship model slides on and stops at ASIEN with a tiny wooden tap (tap at 0.55 s) (0.7 s)
shrink.wav    the globe shrinks in his hand: a short falling 'bwoop' (0.35 s)
stroke.wav    a short arrow drawn on the parchment (0.45 s)
stroke2.wav   a long arrow drawn across the whole chart (0.85 s)
taps.wav      three firm finger taps on the chart board, 0.23 s apart (0.6 s)
taps5.wav     three quick taps on the table, 0.17 s apart (0.55 s)
lid.wav       a wooden barrel lid lifted: a knock and a short scrape (0.6 s)
wind.wav      a gust of sea wind up in the crow's nest (the camera swings round) (1.0 s)
cheer.wav     sailors cheering on deck ('ah!' voices, claps) (1.6 s)
waves.wav     the bow wave of the caravel: water rushing and splashing (1.4 s)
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


def voice(f, r, f1=(650, 850), f2=(1050, 1300)):
    """A vowel-like voice on the pitch curve f (Hz per sample)."""
    ph = np.cumsum(f) / S.SR
    v = sum(np.sin(2 * np.pi * k * ph) / k for k in range(1, 12))
    return S.reson(v, r.uniform(*f1), 4) + 0.6 * S.reson(v, r.uniform(*f2), 5)


def ha_voice(r, f0, dur, rate, fall=0.25):
    """'ha-ha-ha': a voice chopped in syllables, the pitch falling a little."""
    m = S.ns(dur)
    t = np.arange(m) / S.SR
    f = f0 * (1 - fall * t / dur) * (1 + 0.015 * np.sin(2 * np.pi * 6 * t))
    v = voice(f, r)
    syl = np.clip(np.sin(2 * np.pi * rate * t), 0, None) ** 0.7
    breath = S.bp(r.standard_normal(m), 900, 4000) * 0.25
    return (v * syl + breath * syl) * np.interp(t, [0, 0.04, dur * 0.7, dur], [0, 1, 0.8, 0])


def laugh(seed=21, dur=1.1, n_voices=4):
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    for k in range(n_voices):
        put(x, ha_voice(r, r.uniform(110, 190), r.uniform(0.7, 1.0), r.uniform(5.0, 6.5)) * r.uniform(0.6, 1.0),
            r.uniform(0.0, 0.12))
    return norm(S.fades(np.stack([x, np.roll(x, 83)]), 0.01, 0.1), 0.75)


def laugh1(seed=22, dur=0.9):
    r = S.rng(seed)
    x = np.zeros(S.ns(dur))
    put(x, ha_voice(r, 140, 0.85, 5.2, fall=0.3), 0.0)
    return norm(S.fades(stereo(x, 23), 0.01, 0.08), 0.7)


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


def scratch(seed=13, dur=1.1):
    """A quill scratching on paper: short strokes of thin high noise with little ticks."""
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


def spin(seed=14, dur=0.9):
    """A globe turned by hand: a soft airy whirr and the ticks of the bearing, slowing down."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    whirr = S.bp(S.colored(n, r, 0.8), 300, 2500) * np.interp(t, [0, 0.05, dur], [0, 1, 0]) * 0.35
    x = whirr
    tt, gap = 0.02, 0.035
    while tt < dur - 0.05:
        put(x, S.modal(0.03, [(2400, 1.0, 0.004), (3900, 0.5, 0.003)], r), tt, 0.4 * (1 - tt / dur))
        tt += gap
        gap *= 1.12
    return norm(S.fades(stereo(x, 9), 0.003, 0.08), 0.6)


def murmur(seed=15, dur=1.2):
    """Men arguing at a table: low mumbled syllables of three voices, overlapping."""
    r = S.rng(seed)
    n = S.ns(dur)
    x = np.zeros(n)
    for k in range(3):
        f0 = r.uniform(95, 140)
        tt = r.uniform(0.0, 0.15)
        while tt < dur - 0.15:
            d = r.uniform(0.08, 0.18)
            m = S.ns(d)
            tm = np.arange(m) / S.SR
            f = f0 * (1 + r.uniform(-0.12, 0.15) * tm / d)
            v = voice(f, r, (450, 650), (900, 1150)) * np.sin(np.linspace(0, np.pi, m)) ** 0.8
            put(x, v * r.uniform(0.5, 1.0), tt)
            tt += d + r.uniform(0.01, 0.06)
    x = S.lp(x, 2500)
    return norm(S.fades(np.stack([x, np.roll(x, 71)]), 0.03, 0.12), 0.65)


def slide(seed=8, dur=1.3, tap_at=None):
    """The little wooden ship pushed across the parchment: a dry scrape; with tap_at a small wooden tap when it stops."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    stop = tap_at if tap_at is not None else dur - 0.08
    scrape = S.bp(S.colored(n, r, 0.4), 900, 7000) * (0.6 + 0.4 * np.abs(S.smooth_noise(n, r, 30.0)))
    x = scrape * np.interp(t, [0, 0.06, stop - 0.06, stop, dur], [0, 1, 0.9, 0, 0]) * 0.5
    if tap_at is not None:
        put(x, S.modal(0.12, [(820, 1.0, 0.02), (1900, 0.5, 0.012), (3300, 0.3, 0.008)], r), tap_at, 0.9)
    return norm(S.fades(np.stack([x, np.roll(x, 17)]), 0.005, 0.03), 0.7)


def shrink(seed=16, dur=0.35):
    """The globe shrinks: a soft falling 'bwoop' (a sine glide with a little noise)."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    f = 900 * (300 / 900) ** (t / dur)
    x = np.sin(S.phase(f)) * np.interp(t, [0, 0.02, dur * 0.7, dur], [0, 1, 0.6, 0])
    x += 0.15 * S.bp(r.standard_normal(n), 500, 3000) * np.interp(t, [0, 0.05, dur], [0, 1, 0])
    return norm(S.fades(stereo(x, 7), 0.002, 0.04), 0.55)


def stroke(seed=17, dur=0.45):
    """A pen drawing a line on parchment: a steady soft scrape with a fine grain."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = S.bp(S.colored(n, r, 0.2), 1800, 8000) * (0.7 + 0.3 * np.abs(S.smooth_noise(n, r, 40.0)))
    x *= np.interp(t, [0, 0.03, dur - 0.06, dur], [0, 1, 0.9, 0])
    for _ in range(int(dur * 60)):
        tm = r.uniform(0, dur - 0.02)
        put(x, click(r, 0.004, 3000, 0.0008), tm, r.uniform(0.1, 0.4))
    return norm(S.fades(stereo(x, 13), 0.003, 0.03), 0.55)


def taps(seed=18, dur=0.6, n_taps=3, gap=0.23):
    """Firm finger taps on the chart (parchment on a wooden board)."""
    r = S.rng(seed)
    x = np.zeros(S.ns(dur))
    for k in range(n_taps):
        put(x, S.modal(0.12, [(180, 1.0, 0.03), (420, 0.6, 0.02), (900, 0.3, 0.012)], r), 0.01 + k * gap)
        put(x, S.bp(r.standard_normal(S.ns(0.02)), 1500, 6000) * env_exp(S.ns(0.02), 0.003), 0.01 + k * gap, 0.4)
    return norm(S.fades(stereo(x, 11), 0.0005, 0.05), 0.8)


def lid(seed=19, dur=0.6):
    """A wooden barrel lid lifted: a dull knock as it comes loose, then a short wood-on-wood scrape."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = np.zeros(n)
    put(x, S.modal(0.25, [(160, 1.0, 0.05), (380, 0.6, 0.03), (820, 0.3, 0.015)], r), 0.0)
    m = S.ns(0.3)
    sc = S.reson(S.bp(r.standard_normal(m), 300, 3000), 700, 10) * np.sin(np.linspace(0, np.pi, m)) * 0.6
    put(x, sc, 0.12)
    x *= np.interp(t, [0, dur - 0.08, dur], [1, 1, 0])
    return norm(S.fades(stereo(x, 19), 0.001, 0.05), 0.8)


def wind(seed=20, dur=1.0):
    """A gust of sea wind (the camera swings round the crow's nest): low rushing noise that swells and fades."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    out = []
    for ch in range(2):
        x = S.bp(S.colored(n, r, 1.2), 150, 2200) * (0.6 + 0.4 * np.abs(S.smooth_noise(n, r, 3.0)))
        out.append(x * np.interp(t, [0, 0.35, 0.6, dur], [0, 1, 0.8, 0]))
    return norm(np.stack(out), 0.6)


def cheer(seed=11, dur=1.6):
    """Sailors cheering: rising 'ah!' voices on many pitches, a few claps."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = np.zeros(n)
    for _ in range(6):
        f0 = r.uniform(120, 230)
        t0 = r.uniform(0.0, 0.25)
        m = S.ns(r.uniform(0.6, 1.1))
        tv = np.arange(m) / S.SR
        f = f0 * (1 + 0.3 * np.interp(tv, [0, 0.12, tv[-1]], [0, 1, 0.6])) * (1 + 0.012 * np.sin(2 * np.pi * 5 * tv))
        v = voice(f, r) * np.interp(tv, [0, 0.05, tv[-1] * 0.6, tv[-1]], [0, 1, 0.7, 0])
        put(x, v * r.uniform(0.4, 1.0), t0)
    x = norm(x) * 0.75
    cl = np.zeros(n)
    for _ in range(3):
        rate, tt = r.uniform(4.0, 5.0), r.uniform(0.25, 0.45)
        f0 = r.uniform(900, 1600)
        while tt < dur - 0.3:
            m = S.ns(0.04)
            put(cl, S.bp(r.standard_normal(m), f0, f0 * 3.5) * env_exp(m, 0.006, 0.0005) * r.uniform(0.5, 1.0), tt)
            tt += 1.0 / rate * r.uniform(0.9, 1.1)
    x += norm(cl) * 0.3
    x *= np.interp(t, [0, 0.1, dur - 0.5, dur], [0.3, 1, 0.85, 0])
    return norm(np.stack([x, np.roll(x, 97)]), 0.8)


def waves(seed=23, dur=1.4):
    """The bow wave: water rushing along the hull, a few splashes."""
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    out = []
    for ch in range(2):
        x = S.bp(S.colored(n, r, 0.9), 200, 6000) * (0.5 + 0.5 * np.abs(S.smooth_noise(n, r, 2.5)))
        x *= np.interp(t, [0, 0.3, dur - 0.4, dur], [0, 1, 0.8, 0])
        for _ in range(5):
            m = S.ns(0.15)
            put(x, S.bp(r.standard_normal(m), 800, 7000) * env_exp(m, 0.05, 0.01), r.uniform(0.1, dur - 0.3),
                r.uniform(0.3, 0.7))
        out.append(x)
    return norm(np.stack(out), 0.6)


SOUNDS = (("laugh", laugh), ("laugh1", laugh1), ("paper", paper), ("scratch", scratch), ("spin", spin),
          ("murmur", murmur), ("slide", slide), ("slide_end", lambda: slide(seed=9, dur=0.7, tap_at=0.55)), ("shrink", shrink), ("stroke", stroke),
          ("stroke2", lambda: stroke(seed=24, dur=0.85)), ("taps", taps), ("taps5", lambda: taps(seed=25, dur=0.55, gap=5 / 30)), ("lid", lid), ("wind", wind),
          ("cheer", cheer), ("waves", waves))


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
