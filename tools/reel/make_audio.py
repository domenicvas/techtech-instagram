"""Eget, upphovsrättsfritt beat till reelen (14.6 s, 120 BPM) + whoosh vid scenbyten + pling vid priset."""
import numpy as np
import wave

SR = 44100
DUR = 14.6
N = int(SR * DUR)
t_all = np.arange(N) / SR
mix = np.zeros((N, 2))
BEAT = 0.5  # 120 BPM
rng = np.random.default_rng(7)


def add(sig, start, gain=1.0, pan=0.0):
    i = int(start * SR)
    if i >= N:
        return
    sig = sig[: N - i]
    l, r = gain * (1 - max(0, pan)), gain * (1 + min(0, pan))
    mix[i:i + len(sig), 0] += sig * l
    mix[i:i + len(sig), 1] += sig * r


def env(n, a=0.005, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def kick():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    f = 50 + 110 * np.exp(-t * 30)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 9)


def hat(open_=False):
    n = int((0.18 if open_ else 0.05) * SR)
    x = rng.standard_normal(n)
    x = np.diff(np.concatenate([[0], x]))  # enkel högpass
    return x * env(n, 0.001, 0.06 if open_ else 0.015) * 0.35


def clap():
    n = int(0.2 * SR)
    x = rng.standard_normal(n)
    e = np.zeros(n)
    for o in (0, 0.012, 0.024):
        k = int(o * SR)
        e[k:] += np.exp(-np.arange(n - k) / SR / 0.05)
    return x * e * 0.25


def saw(freq, n):
    t = np.arange(n) / SR
    return 2 * ((t * freq) % 1) - 1


def lowpass(x, a):
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc)
        y[i] = acc
    return y


def note(freq, length, kind="bass"):
    n = int(length * SR)
    if kind == "bass":
        x = lowpass(saw(freq, n) + 0.5 * saw(freq * 1.005, n), 0.08)
        return x * env(n, 0.005, length * 0.9) * 0.6
    if kind == "pad":
        x = sum(np.sin(2 * np.pi * freq * m * np.arange(n) / SR) / m for m in (1, 2, 3))
        e = np.minimum(1, np.arange(n) / SR / 0.25) * np.minimum(1, (n - np.arange(n)) / SR / 0.3)
        return x * e * 0.08
    if kind == "pluck":
        x = lowpass(saw(freq, n), 0.25)
        return x * env(n, 0.002, 0.12) * 0.22


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


# Ackordföljd (Am – F – C – G), 2 takter per ackord = 4 s
chords = [(57, [69, 72, 76]), (53, [65, 69, 72]), (60, [67, 72, 76]), (55, [67, 71, 74])]
bars = int(DUR / (4 * BEAT)) + 1

intro = 1.0  # första sekunden: bara pad + hats, sen droppar trummorna
for bar in range(bars):
    t0 = bar * 4 * BEAT
    root, pad = chords[(bar // 1) % 4]
    for b in range(4):
        tb = t0 + b * BEAT
        if tb >= intro:
            add(kick(), tb, 0.9)
            if b in (1, 3):
                add(clap(), tb, 0.8)
        add(hat(), tb + BEAT / 2, 0.8, pan=0.3)
        add(hat(), tb + BEAT / 4 * 3, 0.4, pan=-0.3)
        # bas: åttondelar
        if tb >= intro:
            for e8 in range(2):
                add(note(hz(root - 12), BEAT / 2 * 0.9, "bass"), tb + e8 * BEAT / 2, 0.7)
    for m in pad:
        add(note(hz(m), 4 * BEAT, "pad"), t0, 1.0)
    # pluck-melodi
    mel = [pad[2], pad[1], pad[0] + 12, pad[1]]
    for k, m in enumerate(mel):
        if t0 + k * BEAT >= intro:
            add(note(hz(m), 0.3, "pluck"), t0 + k * BEAT + BEAT / 2, 0.9, pan=(-0.4 if k % 2 else 0.4))


def whoosh(length=0.6):
    n = int(length * SR)
    x = rng.standard_normal(n)
    out = np.zeros(n)
    acc = 0.0
    for i in range(n):
        a = 0.02 + 0.4 * (i / n) ** 2
        acc += a * (x[i] - acc)
        out[i] = acc
    e = np.sin(np.pi * np.arange(n) / n) ** 2
    return out * e * 0.9


for ts in (3.2, 6.6, 10.2):
    add(whoosh(), ts - 0.35, 0.8)


def ding():
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 1318.5 * t) + 0.5 * np.sin(2 * np.pi * 1975.5 * t) + 0.25 * np.sin(2 * np.pi * 2637 * t)
    return x * np.exp(-t * 4) * 0.25


add(ding(), 10.2 + 1.5, 1.0)          # när priset landat
add(ding(), 10.2 + 1.9, 0.7, pan=0.2)  # CTA-knappen

# fade out sista 0.8 s, normalisera
fo = int(0.8 * SR)
mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix /= np.max(np.abs(mix)) / 0.89
pcm = (np.tanh(mix * 1.1) * 32767 * 0.95).astype(np.int16)
with wave.open("/home/claude/reel/beat.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("ok")
