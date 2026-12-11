"""Synthesised story sounds of 06-oetzi (numpy + scipy, tools/montage/dsp.py): writes videos/06-oetzi/sfx/*.wav,
read by sfx_story.json (the .wav files are not in git: run this once before mix_enno.py).

    python videos/06-oetzi/make_sfx.py

wind.wav      mountain wind with slow gusts and a faint whistle (5 s, fades in and out)
storm.wav     the snowstorm: howling gusts + driven snow hiss (3.5 s)
heli.wav      the police helicopter: rotor thumps + turbine whine, comes in, lands, winds down (3.2 s)
crack.wav     ice creaking, then one sharp crack (1.0 s)
knock.wav     a hand patting the border stone twice (0.5 s)
mystery.wav   a low mystery hit: deep boom + a dark, slightly dissonant swell (2.6 s)
glint.wav     a soft metallic glint (the copper blade catching the light, 0.9 s)
tick.wav      one mechanical counter click (0.08 s)
rustle.wav    fur and grass clothes rustling (0.7 s)
paper.wav     a newspaper being opened (0.6 s)
slide.wav     the X-ray tube rolling along its ceiling rail, stops with a clunk (0.7 s)
xray.wav      the exposure: button click, a short electric hum, a click (1.1 s)
lightbox.wav  the lightbox flickering on and humming (1.0 s)
bow.wav       a bow being drawn: wood and string creak (0.6 s)
arrow.wav     an arrow whizzing in, ends at the hit (0.3 s; place it with on_onset false)
thud.wav      a dull, soft "thock" (the arrow arriving, no gore, 0.35 s)
clunk.wav     the copper axe dropping on stony ground, one small bounce (0.5 s)
chatter.wav   teeth chattering in the cold (0.8 s)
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


def put(buf, x, t, g=1.0):
    """add mono x into mono buf at time t (s)"""
    i = S.ns(t)
    j = min(len(buf), i + len(x))
    if i < j:
        buf[i:j] += g * x[: j - i]


def click(r, dur=0.012, hp=2500, tau=0.0015):
    n = S.ns(dur)
    return S.hp(r.standard_normal(n), hp) * env_exp(n, tau, 0.0002)


def wind(seed=1, dur=5.0):
    r = S.rng(seed)
    n = S.ns(dur)
    out = []
    for ch in range(2):
        base = S.bp(S.colored(n, r, 1.4), 120, 2600)
        gust = 0.45 + 0.55 * np.abs(S.smooth_noise(n, r, 0.5))
        wh = S.reson(S.colored(n, r, 0.5), 560 + 90 * ch, 18) * 0.25 + S.reson(S.colored(n, r, 0.5), 910, 22) * 0.15
        out.append(base * gust + wh * gust ** 2)
    return norm(S.fades(np.stack(out), 0.8, 1.2), 0.7)


def storm(seed=2, dur=3.5):
    r = S.rng(seed)
    n = S.ns(dur)
    out = []
    for ch in range(2):
        gust = 0.4 + 0.6 * np.abs(S.smooth_noise(n, r, 1.4))
        body = S.bp(S.colored(n, r, 1.2), 180, 3000) * gust
        hiss = S.bp(S.colored(n, r, 0.2), 2500, 9000) * (0.3 + 0.7 * gust) * 0.35
        howl = (S.reson(S.colored(n, r, 0.6), 430 + 40 * ch, 14) + 0.6 * S.reson(S.colored(n, r, 0.6), 690, 16))
        out.append(body + hiss + 0.35 * howl * gust ** 2)
    return norm(S.fades(np.stack(out), 0.35, 0.8), 0.8)


def heli(seed=3, dur=3.2):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    rate = np.interp(t, [0, 1.6, dur], [17.0, 17.0, 8.0])         # blade passes per second, winding down at the end
    ph = np.cumsum(rate) / S.SR
    idx = np.nonzero(np.diff(np.floor(ph)) > 0)[0]
    kn = S.ns(0.09)
    kt = np.arange(kn) / S.SR
    kern = S.lp(r.standard_normal(kn), 380) * np.exp(-kt / 0.014) * 3.0 + np.sin(S.TAU * 62 * kt) * np.exp(-kt / 0.03)
    thump = np.zeros(n + kn)
    for k, i in enumerate(idx):
        thump[i:i + kn] += kern * (1.0 if k % 2 else 0.8)
    thump = thump[:n]
    fw = np.interp(t, [0, 1.6, dur], [2350.0, 2350.0, 1500.0])
    whine = np.sin(S.phase(fw)) * 0.12 + np.sin(S.phase(fw * 2.01)) * 0.05 + S.bp(S.colored(n, r, 0.8), 900, 5000) * 0.08
    env = np.interp(t, [0, 0.9, 2.4, dur], [0.15, 1.0, 0.85, 0.0])
    x = (S.lp(thump, 1800) + whine) * env
    return norm(S.fades(np.stack([x, np.roll(x, 37)]), 0.05, 0.3), 0.85)


def crack(seed=4, dur=1.0):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    rate = 35 + 45 * np.abs(S.smooth_noise(n, r, 3.0))              # slow creak: a train of tiny ticks
    ph = np.cumsum(rate) / S.SR
    tr = np.zeros(n)
    tr[np.nonzero(np.diff(np.floor(ph)) > 0)[0]] = 1.0
    creak = S.reson(tr, 320, 6) + 0.7 * S.reson(tr, 1150, 5) + 0.4 * S.reson(tr, 2300, 6)
    creak *= np.interp(t, [0, 0.15, 0.5, 0.6], [0, 1, 0.8, 0])
    cr = np.zeros(n)
    put(cr, S.hp(r.standard_normal(S.ns(0.06)), 900) * env_exp(S.ns(0.06), 0.008, 0.0003), 0.6, 2.5)
    put(cr, S.modal(0.35, [(1850, 0.5, 0.05), (2650, 0.35, 0.04), (3900, 0.25, 0.03), (640, 0.3, 0.06)], r), 0.6)
    x = norm(creak) * 0.5 + norm(cr)
    return norm(S.fades(np.stack([x, np.roll(x, 23)]), 0.01, 0.15))


def knock(seed=5, dur=0.5):
    r = S.rng(seed)
    x = np.zeros(S.ns(dur))
    for k, tm in enumerate((0.0, 0.22)):
        h = S.modal(0.2, [(170, 1.0, 0.035), (410, 0.6, 0.022), (1050, 0.3, 0.01)], r)
        h[: S.ns(0.012)] += S.lp(r.standard_normal(S.ns(0.012)), 1500) * env_exp(S.ns(0.012), 0.003) * 0.8
        put(x, h, tm, 1.0 if k == 0 else 0.8)
    return norm(S.fades(np.stack([x, x]), 0.0005, 0.05), 0.8)


def mystery(seed=6, dur=2.6):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    boom = np.sin(S.phase(52 + 30 * np.exp(-t / 0.08))) * env_exp(n, 0.7, 0.004)
    boom += S.lp(r.standard_normal(n), 200) * env_exp(n, 0.12, 0.002) * 0.6
    sw = np.interp(t, [0, 0.12, 1.2, dur], [0, 1, 0.7, 0])
    out = []
    for ch, det in enumerate((1.0, 1.004)):
        pad = sum(a * np.sin(S.TAU * f * det * t + p) for f, a, p in
                  ((110, 0.5, 0.0), (116.5, 0.35, 1.0), (165, 0.3, 2.0), (233, 0.15, 0.5)))
        air = S.bp(S.colored(n, r, 1.0), 300, 1500) * 0.15
        out.append(boom * 1.2 + (pad + air) * sw * 0.5)
    return norm(S.fades(np.stack(out), 0.002, 0.6), 0.85)


def glint(seed=7, dur=0.9):
    r = S.rng(seed)
    x = np.zeros(S.ns(dur))
    for k, f in enumerate((2637, 3136, 3951, 5274)):
        put(x, S.modal(dur - 0.15, [(f, 1.0, 0.22), (f * 2.76, 0.2, 0.08)], r), 0.04 * k, 1.0 - 0.15 * k)
    y = np.roll(x, 61)
    return norm(S.fades(np.stack([x, y]), 0.001, 0.2), 0.6)


def tick(seed=8, dur=0.08):
    r = S.rng(seed)
    x = np.zeros(S.ns(dur))
    put(x, click(r, 0.01, 3000, 0.0012), 0.0, 1.0)
    put(x, S.modal(0.06, [(3200, 0.5, 0.008), (5100, 0.3, 0.005), (1400, 0.25, 0.01)], r), 0.0)
    return norm(S.fades(np.stack([x, x]), 0.0002, 0.01), 0.8)


def rustle(seed=9, dur=0.7):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = S.bp(S.colored(n, r, 0.6), 1200, 7000) * np.abs(S.smooth_noise(n, r, 18.0)) ** 1.5
    for _ in range(40):
        put(x, click(r, 0.004, 2000, 0.0008), r.uniform(0.02, dur - 0.05), r.uniform(0.1, 0.5))
    x *= np.sin(np.pi * t / dur) ** 0.7
    return norm(S.fades(np.stack([x, np.roll(x, 19)]), 0.01, 0.05), 0.7)


def paper(seed=10, dur=0.6):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    env = np.interp(t, [0, 0.05, 0.18, 0.25, 0.4, dur], [0, 1, 0.3, 0.9, 0.2, 0])
    x = S.bp(S.colored(n, r, 0.3), 700, 9000) * env * 0.6
    for _ in range(70):
        tm = r.uniform(0, dur - 0.02)
        put(x, click(r, 0.006, 1500, 0.001), tm, r.uniform(0.2, 1.0) * np.interp(tm, t, env))
    return norm(S.fades(np.stack([x, np.roll(x, 31)]), 0.005, 0.05), 0.7)


def slide(seed=11, dur=0.7):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    roll = S.lp(S.colored(n, r, 1.0), 700) * (0.6 + 0.4 * np.abs(S.smooth_noise(n, r, 25.0)))
    hum = np.sin(S.TAU * 175 * t) * 0.15 + np.sin(S.TAU * 350 * t) * 0.06
    x = (roll + hum) * np.interp(t, [0, 0.08, 0.5, 0.56], [0, 1, 1, 0])
    put(x, S.modal(0.14, [(230, 1.0, 0.03), (610, 0.6, 0.02), (1500, 0.3, 0.01)], r), 0.55, 2.0)
    return norm(S.fades(np.stack([x, np.roll(x, 17)]), 0.01, 0.03), 0.8)


def xray(seed=12, dur=1.1):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = np.zeros(n)
    put(x, click(r, 0.012, 1800, 0.002), 0.0, 1.0)
    ph = (100 * t) % 1.0
    buzz = (2 * ph - 1) * 0.3 + np.sin(S.TAU * 3000 * t) * 0.12 + S.bp(S.colored(n, r, 0.5), 2000, 6000) * 0.05
    buzz = S.lp(buzz, 4000) * np.interp(t, [0, 0.06, 0.1, 0.62, 0.7, dur], [0, 0, 1, 1, 0, 0])
    x += buzz
    put(x, click(r, 0.01, 2500, 0.0015), 0.7, 0.7)
    return norm(S.fades(np.stack([x, np.roll(x, 13)]), 0.0005, 0.05), 0.8)


def lightbox(seed=13, dur=1.0):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = np.zeros(n)
    for tm, g in ((0.0, 0.8), (0.07, 0.5), (0.13, 1.0)):
        put(x, click(r, 0.008, 2200, 0.0012), tm, g)
    hum = np.sin(S.TAU * 100 * t) * 0.18 + np.sin(S.TAU * 200 * t) * 0.1 + np.sin(S.TAU * 300 * t) * 0.05
    hum *= np.interp(t, [0, 0.13, 0.16, 0.5, dur], [0, 0, 1, 0.6, 0])
    x += hum
    return norm(S.fades(np.stack([x, x]), 0.0005, 0.1), 0.7)


def bow(seed=14, dur=0.6):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    rate = np.interp(t, [0, dur], [25.0, 75.0]) * (1 + 0.15 * S.smooth_noise(n, r, 6.0))
    ph = np.cumsum(rate) / S.SR
    tr = np.zeros(n)
    tr[np.nonzero(np.diff(np.floor(ph)) > 0)[0]] = 1.0
    x = S.reson(tr, 440, 9) + 0.6 * S.reson(tr, 1250, 7) + 0.3 * S.reson(tr, 190, 5)
    x *= np.sin(np.pi * t / dur) ** 0.8
    return norm(S.fades(np.stack([x, np.roll(x, 11)]), 0.01, 0.05), 0.7)


def arrow(seed=15, dur=0.3):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    sw = np.interp(t, [0, 0.27, dur], [0.08, 1.0, 0.0]) ** 1.6
    f = np.interp(t, [0, dur], [1500.0, 1150.0])
    x = S.bp(S.colored(n, r, 0.4), 1800, 7000) * 0.6 + np.sin(S.phase(f)) * 0.15
    x *= sw
    return norm(S.fades(np.stack([x * 0.9, x]), 0.005, 0.01), 0.7)


def thud(seed=16, dur=0.35):
    r = S.rng(seed)
    n = S.ns(dur)
    x = S.modal(dur, [(115, 1.0, 0.05), (240, 0.5, 0.03), (520, 0.2, 0.015)], r)
    x += S.lp(r.standard_normal(n), 600) * env_exp(n, 0.012, 0.0005) * 0.8
    return norm(S.fades(np.stack([x, x]), 0.0005, 0.08), 0.8)


def clunk(seed=17, dur=0.5):
    r = S.rng(seed)
    x = np.zeros(S.ns(dur))
    for tm, g in ((0.0, 1.0), (0.13, 0.4)):
        h = S.modal(0.3, [(920, 0.6, 0.04), (1730, 0.4, 0.03), (2900, 0.25, 0.02), (300, 0.8, 0.03)], r)
        h[: S.ns(0.015)] += S.lp(r.standard_normal(S.ns(0.015)), 2500) * env_exp(S.ns(0.015), 0.003) * 0.7
        put(x, h, tm, g)
    return norm(S.fades(np.stack([x, np.roll(x, 9)]), 0.0005, 0.08), 0.8)


def chatter(seed=18, dur=0.8):
    r = S.rng(seed)
    n = S.ns(dur)
    t = np.arange(n) / S.SR
    x = np.zeros(n)
    tm = 0.0
    while tm < dur - 0.02:
        c = click(r, 0.006, 1800, 0.0009) + S.modal(0.006, [(2400, 0.4, 0.003)], r)
        put(x, c, tm, r.uniform(0.6, 1.0))
        tm += 1 / 14 + r.uniform(-0.01, 0.01)
    x *= np.interp(t, [0, 0.05, dur - 0.2, dur], [0, 1, 1, 0])
    return norm(S.fades(np.stack([x, x]), 0.001, 0.02), 0.7)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (("wind", wind), ("storm", storm), ("heli", heli), ("crack", crack), ("knock", knock),
                     ("mystery", mystery), ("glint", glint), ("tick", tick), ("rustle", rustle), ("paper", paper),
                     ("slide", slide), ("xray", xray), ("lightbox", lightbox), ("bow", bow), ("arrow", arrow),
                     ("thud", thud), ("clunk", clunk), ("chatter", chatter)):
        p = os.path.join(OUT, f"{name}.wav")
        S.write_wav(p, fn(), bits=16)
        print("wrote", p)


if __name__ == "__main__":
    main()
