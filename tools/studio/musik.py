"""Egen musik till techfilmerna, synkad mot klippen: uppbyggnad -> drop (3,0 s) -> tystnad vid skämtet (10,5 s) -> slutträff (11,7 s).
spar(path, stil) där stil = natt | retro | trailer. Allt syntetiseras här, ingen extern musik."""
import os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; D = 14.0; N = int(SR * D); DROP, BRK, END = 3.0, 10.5, 11.7; CUTS = [3, 4, 5.5, 6.5, 8, 9]; B = .5
rng = np.random.default_rng(7)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
T = lambda s: np.arange(int(s * SR)) / SR
def f(x, kind, c, o=2): return sosfilt(butter(o, np.array(c) / (SR / 2), kind, output="sos"), x, axis=0)
def adsr(n, a, r):
    e = np.ones(n); a = max(1, int(a * SR)); r = min(n, int(r * SR)); e[:a] = np.linspace(0, 1, a)[:n]; e[-r:] *= np.linspace(1, 0, r) ** 1.6; return e
class Bus:
    def __init__(s): s.x = np.zeros((N, 2))
    def add(s, y, t, g=1., pan=0.):
        i = int(round(t * SR))
        if y.ndim == 1: y = np.stack([y * np.cos((pan + 1) * np.pi / 4), y * np.sin((pan + 1) * np.pi / 4)], 1) * 1.2
        y = y[:max(0, N - i)]; s.x[i:i + len(y)] += y * g
def rev(x, s=2.2, pre=.02, lo=250, hi=6500):
    n = int(s * SR); ir = rng.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR * 6.9 / s)[:, None]; ir = f(f(ir, "high", lo), "low", hi); ir /= np.sqrt((ir ** 2).sum(0)); p = int(pre * SR)
    y = np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1); return np.concatenate([np.zeros((p, 2)), y])[:N]
def delay(x, t=.375, fb=.45, k=6):
    y = np.zeros_like(x); s = f(x, "band", [400, 5000])
    for i in range(1, k + 1):
        d = int(t * i * SR)
        if d >= N: break
        z = s[:N - d] * fb ** i; y[d:] += z[:, ::-1] if i % 2 else z
    return y
def saws(m, s, voices=7, det=.14):  # bred, svävande stereoklang
    t = T(s); y = np.zeros((len(t), 2))
    for i in range(voices):
        u = i / (voices - 1) * 2 - 1; fr = hz(m + u * det); ph = rng.random(); w = 2 * ((t * fr + ph) % 1) - 1; y[:, 0] += w * (1 - .8 * max(0, u)); y[:, 1] += w * (1 + .8 * min(0, u))
    return y / voices
def sweep(x, c0, c1, k=24):  # filter som öppnar sig mjukt
    n = len(x); out = np.zeros_like(x); cs = np.geomspace(c0, c1, 6); F = [f(x, "low", c) for c in cs]; p = np.linspace(0, 4.999, n); i = p.astype(int); w = (p - i)[:, None]
    A = np.stack(F); r = np.arange(n); return A[i, r] * (1 - w) + A[i + 1, r] * w
def kick(l=.42, a=150, b=46): t = T(l); fr = b + a * np.exp(-t * 38); y = np.tanh(1.7 * np.sin(2 * np.pi * np.cumsum(fr) / SR)) * np.exp(-t * 7.5); y[:200] += rng.standard_normal(200) * np.linspace(.35, 0, 200); return y * adsr(len(t), .001, .05)
def clap(): t = T(.28); e = sum(np.where(t >= o, np.exp(-np.maximum(0, t - o) * k), 0) for o, k in ((0, 160), (.011, 160), (.022, 24))); return f(rng.standard_normal(len(t)) * e, "band", [900, 7500]) * .8
def snare(): t = T(.24); return f(rng.standard_normal(len(t)), "band", [500, 8000]) * np.exp(-t * 20) * .6 + np.sin(2 * np.pi * (175 + 70 * np.exp(-t * 60)) * t) * np.exp(-t * 22) * .7
def hat(d=60): t = T(.2); return f(rng.standard_normal(len(t)), "high", 7500, 4) * np.exp(-t * d) * .5
def boom(l=2.4): t = T(l); fr = 34 + 60 * np.exp(-t * 9); y = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(fr) / SR)) * np.exp(-t * 2.1); return y + f(rng.standard_normal(len(t)), "low", 1400) * np.exp(-t * 9) * .7
def riser(l): t = T(l); x = rng.standard_normal((len(t), 2)); return sweep(x, 250, 9000) * (np.linspace(0, 1, len(t)) ** 2.4)[:, None]
def whoosh(l=.36): t = T(l); e = np.sin(np.pi * np.linspace(0, 1, len(t)) ** 2.2) ** 2; return f(rng.standard_normal((len(t), 2)), "band", [500, 6000]) * e[:, None]
def keys(): t = T(.045); return f(rng.standard_normal(len(t)), "band", [1800, 6500]) * np.exp(-t * 130) + np.sin(2 * np.pi * 260 * t) * np.exp(-t * 110) * .5
def epiano(m, l): t = T(l); w = 2 * np.pi * hz(m); y = np.sin(w * t + 1.3 * np.exp(-t * 3.5) * np.sin(w * t) + .5 * np.exp(-t * 16) * np.sin(w * 14 * t)); y *= np.exp(-t * 1.1) * adsr(len(t), .004, .12); tr = .28 * np.sin(2 * np.pi * 4 * t); return np.stack([y * (1 + tr), y * (1 - tr)], 1)
def build(stil):
    dr, mu, wet, sub, fx = Bus(), Bus(), Bus(), Bus(), Bus()
    for i in range(22): fx.add(keys(), .15 + i / 15 + rng.uniform(-.012, .012), .16 + .08 * rng.random(), rng.uniform(-.3, .3))  # tangentbordet på skärmen
    fx.add(riser(1.8), DROP - 1.8, .13)
    for c in CUTS[1:]: fx.add(whoosh(), c - .3, .13)
    ch = {"natt": [(45, [57, 64, 67, 71, 72]), (41, [57, 60, 64, 67, 69]), (48, [55, 60, 64, 67, 71]), (43, [55, 59, 62, 66, 69])],
          "retro": [(38, [53, 57, 60, 64, 69]), (43, [53, 57, 59, 64, 69]), (36, [52, 55, 59, 62, 67]), (45, [52, 55, 60, 64, 67])], "trailer": [(38, [50, 57, 62])] * 4}[stil]
    bars = [(DROP + 2 * i, ch[i % 4]) for i in range(4)]; inside = lambda t: DROP - 1e-6 <= t < BRK - 1e-6
    kicks = []
    def pad(notes, t, l, g, c0, c1, rel=.4):
        x = sum(saws(m, l) for m in notes); x = sweep(x, c0, c1) * adsr(len(x), .03, rel)[:, None]; mu.add(x, t, g); wet.add(x, t, g * .5)
    if stil == "natt":
        pad(ch[3][1], 0, 3, .16, 220, 2600, .05)
        for t, (r, n) in bars:
            l = min(2., BRK - t); pad(n, t, l, .19, 1500, 3400, .06)
            for s in range(16):
                q = t + s * .125
                if not inside(q): break
                m = (n + [n[1] + 12])[[0, 2, 4, 1, 3, 5, 2, 4][s % 8]] + 12; x = T(.3); y = f(2 * ((x * hz(m)) % 1) - 1, "low", 2600) * np.exp(-x * 17); mu.add(y, q, .13, .5 * (-1) ** s); wet.add(y, q, .17, -.5 * (-1) ** s)
                if s % 4: x = T(.13); y = np.tanh(2.2 * f(2 * ((x * hz(r - 12 + 12 * (s % 4 == 2))) % 1) - 1, "low", 420, 4)) * adsr(len(x), .004, .04); sub.add(y, q, .3)
                dr.add(hat(26 if s % 4 == 2 else 85), q, .34 if s % 4 == 2 else .13 + .06 * (s % 2), .25)
                if s % 4 == 0: kicks.append(q); dr.add(kick(), q, .85)
                if s % 8 == 4: c = clap(); dr.add(c, q, .5); wet.add(c, q, .22)
    elif stil == "retro":
        for i, m in enumerate(ch[3][1]): e = epiano(m, 2.9); mu.add(e, .05 + i * .06, .12); wet.add(e, .05 + i * .06, .09)
        for t, (r, n) in bars:
            pad(n[1:], t, min(2., BRK - t), .085, 900, 1700, .1)
            for q, l in ((0, .7), (.75, .3), (1.25, .7)):
                if inside(t + q):
                    for i, m in enumerate(n): e = epiano(m, min(l, BRK - t - q)); mu.add(e, t + q + i * .008, .125); wet.add(e, t + q, .07)
            for q, m, l in ((0, r, .34), (.375, r, .1), (.625, r + 12, .1), (.75, r + 7, .22), (1.125, r, .24), (1.5, r + 10, .1), (1.625, r + 12, .1), (1.75, r + 7, .2)):
                if inside(t + q): x = T(l); y = np.tanh(1.8 * (np.sin(2 * np.pi * hz(m) * x) + .45 * f(2 * ((x * hz(m)) % 1) - 1, "low", 700))) * adsr(len(x), .004, .05) * np.exp(-x * 2); sub.add(y, t + q, .36)
            for s, k in enumerate("K-h-S-hkh-K-S-hh"):
                q = t + s * .125 + (.022 if s % 2 else 0)
                if not inside(q): break
                if k in "Kk": kicks.append(q); dr.add(kick(.3, 110, 54), q, .8 if k == "K" else .55)
                if k == "S": s_ = snare(); dr.add(s_, q, .62); wet.add(s_, q, .13)
                dr.add(hat(70), q, .2 if s % 2 == 0 else .1, -.3)
        for q, m in ((3.5, 76), (3.75, 74), (4., 72), (4.5, 69), (5.5, 71), (5.75, 72), (6., 74), (7., 79), (7.5, 76), (8., 74), (8.5, 72), (9., 76), (9.5, 72), (9.75, 71), (10., 69)):
            x = T(.6); vib = .12 * np.sin(2 * np.pi * 5.2 * x) * np.minimum(1, x / .25); fr = hz(m + vib - 1.2 * np.exp(-x * 45)); p = np.cumsum(fr) / SR; y = f(np.sign(np.sin(2 * np.pi * p)) * .5 + 2 * (p % 1) - 1, "low", 1900) * np.exp(-x * 4) * adsr(len(x), .01, .1); mu.add(y, q, .085, .15); wet.add(y, q, .12, -.2)
    else:
        x = saws(38, 3.) + saws(45, 3.); x = sweep(x, 120, 1500) * np.linspace(.2, 1, len(x))[:, None]; mu.add(x, 0, .32); wet.add(x, 0, .2)
        for i in range(12): k = hat(150); fx.add(k, i * .25, .16 if i % 2 else .3, .4 * (-1) ** i); wet.add(k, i * .25, .1)
        for i, c in enumerate(CUTS):
            dr.add(boom(1.6), c, .75); kicks.append(c); x = saws(38, 1.) + saws(50, 1.) + saws(57 + [0, 1, 0, 3, 1, 0][i], 1.); x = sweep(x, 5200, 260) * adsr(len(x), .003, .5)[:, None]; mu.add(x, c, .3); wet.add(x, c, .3); c_ = clap(); dr.add(c_, c, .4); wet.add(c_, c, .4)
        for i in range(60):
            q = DROP + i * .125
            if inside(q): x = T(.11); y = np.tanh(2 * f(2 * ((x * hz(38)) % 1) - 1, "low", 300 + 900 * (i / 60), 4)) * np.exp(-x * 14); sub.add(y, q, .34 if i % 4 else .16); dr.add(hat(110), q, .11 + .1 * (i % 4 == 2), .35 * (-1) ** i)
    # drop, tystnad och slutträff
    dr.add(boom(), DROP, .5); wet.add(boom(), DROP, .1); dr.add(boom(), END, .62); wet.add(boom(), END, .2)
    r, n = ch[0]; x = sum(saws(m, 2.3) for m in n + [r]); x = sweep(x, 3200, 420) * adsr(len(x), .004, 1.7)[:, None]; mu.add(x, END, .17); wet.add(x, END, .17)
    if stil == "retro":
        for m in n: e = epiano(m, 2.3); mu.add(e, END, .13); wet.add(e, END, .1)
    t = np.arange(N) / SR; duck = np.ones(N)
    for k in kicks: i = int(k * SR); e = 1 - (.62 if stil == "natt" else .35) * np.exp(-T(.4) * 11); e = e[:N - i]; duck[i:i + len(e)] = np.minimum(duck[i:i + len(e)], e)
    gate = np.where((t > BRK) & (t < END - .01), np.exp(-(t - BRK) * 60), 1)[:, None]
    w = wet.x + (delay(wet.x) * .55 if stil != "trailer" else 0); R_ = rev(f(w, "high", 200), 2.6 if stil == "trailer" else 1.9)
    y = (dr.x + (mu.x + sub.x) * duck[:, None]) * gate + fx.x + R_ * duck[:, None] * np.where(t < BRK, .8, np.where(t < END, .45, .8))[:, None]
    y = f(y, "high", 32); y /= np.percentile(np.abs(y), 99.7); y = np.tanh(y * .95); y[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None]; return y * .89 / np.abs(y).max()
def spar(path, stil):
    raw = (build(stil) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9", "-ar", str(SR), path], input=raw, check=True)
if __name__ == "__main__":
    for s in sys.argv[1:] or ["natt", "retro", "trailer"]: spar(f"/tmp/musik-{s}.wav", s)
