"""Egna, nykomponerade beats till reelsen (vecka 2). Allt ljud syntetiseras här – ingen extern musik.
Mall: make_audio.py. Varierar tempo, ackord, trumstil och melodiljud; whoosh vid scenbyten och pling vid CTA.
Används av make_reel_v2.py:  make_beat(path, dur, cuts, ding_at, bpm, seed, chords, style, lead)
"""
import wave

import numpy as np
from scipy.signal import lfilter

SR = 44100
NOTES = {"C": 0, "C#": 1, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}


def parse_chord(name):
    root = name[:2] if len(name) > 1 and name[1] in "#b" else name[:1]
    q = name[len(root):]
    r = 48 + NOTES[root]  # bas-oktav
    if q == "m":
        iv = [0, 3, 7]
    elif q == "m7":
        iv = [0, 3, 7, 10]
    elif q == "maj7":
        iv = [0, 4, 7, 11]
    else:
        iv = [0, 4, 7]
    return r, [r + 12 + i for i in iv]


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def lp(x, a):
    return lfilter([a], [1, -(1 - a)], x)


def make_beat(path, dur, cuts, ding_at, bpm=120, seed=1, chords="Am-F-C-G", style="house", lead="pluck", tick=False):
    rng = np.random.default_rng(seed)
    N = int(SR * dur)
    mix = np.zeros((N, 2))
    B = 60.0 / bpm

    def add(sig, start, gain=1.0, pan=0.0):
        i = int(start * SR)
        if i >= N or i < 0:
            return
        sig = sig[: N - i]
        mix[i:i + len(sig), 0] += sig * gain * (1 - max(0, pan))
        mix[i:i + len(sig), 1] += sig * gain * (1 + min(0, pan))

    def env(n, a=0.005, d=0.2):
        t = np.arange(n) / SR
        return np.minimum(1, t / a) * np.exp(-t / d)

    def kick(deep=False):
        n = int((0.6 if deep else 0.35) * SR)
        t = np.arange(n) / SR
        f = (42 if deep else 50) + 120 * np.exp(-t * 28)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (3.5 if deep else 9))

    def hat(open_=False, g=0.35):
        n = int((0.2 if open_ else 0.045) * SR)
        x = np.diff(np.concatenate([[0], rng.standard_normal(n)]))
        return x * env(n, 0.001, 0.07 if open_ else 0.014) * g

    def snare(soft=False):
        n = int(0.22 * SR)
        t = np.arange(n) / SR
        x = rng.standard_normal(n) * np.exp(-t / 0.06) * 0.3 + np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.04) * 0.4
        return lp(x, 0.3) if soft else x

    def clap():
        n = int(0.2 * SR)
        e = np.zeros(n)
        for o in (0, 0.011, 0.023):
            k = int(o * SR)
            e[k:] += np.exp(-np.arange(n - k) / SR / 0.05)
        return rng.standard_normal(n) * e * 0.25

    def saw(f, n):
        return 2 * ((np.arange(n) / SR * f) % 1) - 1

    def sq(f, n):
        return np.sign(np.sin(2 * np.pi * f * np.arange(n) / SR))

    def tone(f, length, kind):
        n = int(length * SR)
        t = np.arange(n) / SR
        if kind == "bass":
            return lp(saw(f, n) + 0.5 * saw(f * 1.005, n), 0.08) * env(n, 0.005, length * 0.9) * 0.6
        if kind == "808":
            return np.tanh(2 * np.sin(2 * np.pi * f * t)) * np.exp(-t / 0.5) * 0.55
        if kind == "pad":
            x = sum(np.sin(2 * np.pi * f * m * t) / m for m in (1, 2, 3))
            e = np.minimum(1, t / 0.25) * np.minimum(1, (length - t) / 0.3)
            return x * e * 0.07
        if kind == "pluck":
            return lp(saw(f, n), 0.25) * env(n, 0.002, 0.12) * 0.22
        if kind == "square":
            return lp(sq(f, n), 0.18) * env(n, 0.003, 0.1) * 0.16
        if kind == "bell":
            x = np.sin(2 * np.pi * f * t + 2.0 * np.exp(-t * 6) * np.sin(2 * np.pi * f * 3.5 * t))
            return x * env(n, 0.002, 0.35) * 0.2
        if kind == "rhodes":
            x = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 8)) * (1 + 0.25 * np.sin(2 * np.pi * 5 * t))
            return x * env(n, 0.004, 0.5) * 0.17

    prog_ = [parse_chord(c) for c in chords.split("-")]
    intro = 1.0 if style != "lofi" else 0.5
    bars = int(dur / (4 * B)) + 1
    mel_patterns = {
        "pluck": [(0.5, 2), (1.5, 1), (2.5, 0, 12), (3.5, 1)],
        "square": [(0, 2), (0.75, 1), (1.5, 2), (2.5, 0, 12), (3, 1), (3.5, 2)],
        "bell": [(0, 0, 12), (1.5, 2), (3, 1)],
        "rhodes": [(0, 0), (0, 1), (0, 2), (2.5, 1), (2.5, 2)],
    }
    for bar in range(bars):
        t0 = bar * 4 * B
        root, ch = prog_[bar % len(prog_)]
        drums = t0 + 0.01 >= intro
        # --- trummor
        for s16 in range(16):
            tb = t0 + s16 * B / 4
            beat, sub = divmod(s16, 4)
            swing = (B / 4 * 0.18) if (style == "lofi" and sub % 2 == 1) else 0
            if style in ("house", "disco"):
                if drums and sub == 0:
                    add(kick(), tb, 0.9)
                if drums and sub == 0 and beat in (1, 3):
                    add(clap(), tb, 0.8)
                if sub == 2:
                    add(hat(open_=(style == "disco")), tb, 0.8, 0.3)
                if style == "house" and sub == 3:
                    add(hat(g=0.2), tb, 0.6, -0.3)
            elif style == "halftime":
                if drums and s16 in (0, 10):
                    add(kick(), tb, 0.9)
                if drums and s16 == 8:
                    add(snare(), tb, 0.7)
                if sub in (0, 2):
                    add(hat(g=0.25), tb, 0.7, 0.25)
            elif style == "funk":
                if drums and s16 in (0, 7, 10):
                    add(kick(), tb, 0.9)
                if drums and s16 in (4, 12):
                    add(snare(), tb, 0.6)
                add(hat(g=0.18 if sub % 2 else 0.3), tb, 0.7, 0.2)
            elif style == "lofi":
                if drums and s16 in (0, 6, 10):
                    add(kick(), tb, 0.75)
                if drums and s16 in (4, 12):
                    add(snare(soft=True), tb, 0.8)
                if sub % 2 == 0:
                    add(hat(g=0.16), tb + swing, 0.7, 0.3)
            elif style == "trap":
                if drums and s16 in (0, 3, 11):
                    add(kick(deep=True), tb, 0.8)
                if drums and s16 == 8:
                    add(clap(), tb, 1.0)
                    add(snare(), tb, 0.5)
                if s16 in (14, 15):  # hi-hat-roll
                    for k in range(3):
                        add(hat(g=0.22), tb + k * B / 12, 0.7, -0.2)
                else:
                    add(hat(g=0.25), tb, 0.7, 0.2)
        # --- bas
        if drums:
            if style in ("house", "disco"):
                for e8 in range(8):
                    m = root - 12 + (12 if (style == "disco" and e8 % 2) else 0)
                    if style == "house" and e8 % 2 == 0:
                        continue
                    add(tone(hz(m), B / 2 * 0.9, "bass"), t0 + e8 * B / 2, 0.7)
            elif style == "trap":
                add(tone(hz(root - 12), 4 * B * 0.95, "808"), t0, 0.8)
            elif style == "funk":
                for pos in (0, 0.75, 1.5, 2.5, 3.25):
                    add(tone(hz(root - 12 + (12 if pos == 3.25 else 0)), B * 0.4, "bass"), t0 + pos * B, 0.7)
            else:
                for pos in (0, 2):
                    add(tone(hz(root - 12), B * 1.8, "bass"), t0 + pos * B, 0.55)
        # --- pad + melodi
        for m in ch[:3]:
            add(tone(hz(m), 4 * B, "pad"), t0, 0.8 if style == "lofi" else 1.0)
        for item in mel_patterns[lead]:
            pos, idx = item[0], item[1]
            m = ch[idx] + (item[2] if len(item) > 2 else 0) + (12 if lead in ("bell", "pluck") else 0)
            if t0 + pos * B >= intro * 0.5:
                add(tone(hz(m), 0.6 if lead in ("bell", "rhodes") else 0.3, lead), t0 + pos * B, 0.9, -0.35 if int(pos) % 2 else 0.35)

    if style == "lofi":  # vinylknaster
        crackle = (rng.random(N) > 0.9993) * rng.standard_normal(N) * 0.25
        mix[:, 0] += crackle
        mix[:, 1] += crackle
        mix[:] = np.column_stack([lp(mix[:, 0], 0.35), lp(mix[:, 1], 0.35)])

    if tick and len(cuts) >= 2:  # klock-tick under nedräkningen
        n = int(0.03 * SR)
        tk = np.sin(2 * np.pi * 2400 * np.arange(n) / SR) * np.exp(-np.arange(n) / SR / 0.006) * 0.4
        tt = cuts[0] + 0.5
        while tt < cuts[1] - 0.1:
            add(tk, tt, 1.0)
            tt += 0.6

    def whoosh(length=0.6):
        n = int(length * SR)
        x = rng.standard_normal(n)
        a = 0.02 + 0.4 * (np.arange(n) / n) ** 2
        out = np.zeros(n)
        acc = 0.0
        for i in range(n):
            acc += a[i] * (x[i] - acc)
            out[i] = acc
        return out * np.sin(np.pi * np.arange(n) / n) ** 2 * 0.9

    for c in cuts:
        add(whoosh(), c - 0.35, 0.8)

    def ding(f0):
        n = int(1.2 * SR)
        t = np.arange(n) / SR
        x = np.sin(2 * np.pi * f0 * t) + 0.5 * np.sin(2 * np.pi * f0 * 1.5 * t) + 0.25 * np.sin(2 * np.pi * f0 * 2 * t)
        return x * np.exp(-t * 4) * 0.25

    top = hz(prog_[0][1][0] + 24)
    add(ding(top), ding_at, 1.0)
    add(ding(top * 1.5), ding_at + 0.35, 0.7, 0.2)

    fo = int(0.8 * SR)
    mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
    mix /= np.max(np.abs(mix)) / 0.89
    pcm = (np.tanh(mix * 1.1) * 32767 * 0.95).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
