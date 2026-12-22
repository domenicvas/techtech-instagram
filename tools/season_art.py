"""Egna säsongsillustrationer (cairo). Används av season_posts.py och reel/make_reel_season.py.
Alla funktioner ritar i en cairo-kontext; t = sekunder för animation (0 för stillbild)."""
import math
import random

import cairocffi as cairo
from PIL import Image


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def overlay(img, fn):
    """Ritar fn(ctx) ovanpå en PIL-bild."""
    w, h = img.size
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    fn(cairo.Context(s))
    s.flush()
    layer = Image.frombuffer("RGBA", (w, h), bytes(s.get_data()), "raw", "BGRa", s.get_stride(), 1)
    img.paste(layer, (0, 0), layer)
    return img


def fill(c, col, a=1.0):
    c.set_source_rgba(*rgb(col), a)
    c.fill()


def circ(c, x, y, r, col, a=1.0):
    c.new_path()
    c.arc(x, y, max(r, 0.01), 0, 2 * math.pi)
    fill(c, col, a)


def rrect(c, x, y, w, h, r, col, a=1.0):
    c.new_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()
    fill(c, col, a)


def poly(c, pts, col, a=1.0):
    c.new_path()
    for p in pts:
        c.line_to(*p)
    c.close_path()
    fill(c, col, a)


def line(c, pts, col, w, a=1.0):
    c.new_path()
    for p in pts:
        c.line_to(*p)
    c.set_line_width(w)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*rgb(col), a)
    c.stroke()


def star(c, x, y, r, col, points=5, inner=0.45, rot=0.0):
    poly(c, [(x + (r if i % 2 == 0 else r * inner) * math.sin(rot + i * math.pi / points),
              y - (r if i % 2 == 0 else r * inner) * math.cos(rot + i * math.pi / points)) for i in range(points * 2)], col)


def flake(c, x, y, r, col, a=1.0, rot=0.0):
    for k in range(6):
        g = rot + k * math.pi / 3
        ex, ey = x + r * math.cos(g), y + r * math.sin(g)
        line(c, [(x, y), (ex, ey)], col, r * 0.12, a)
        mx, my = x + r * 0.6 * math.cos(g), y + r * 0.6 * math.sin(g)
        for s in (-0.7, 0.7):
            line(c, [(mx, my), (mx + r * 0.32 * math.cos(g + s), my + r * 0.32 * math.sin(g + s))], col, r * 0.12, a)


def snow(c, w, h, col, t=0.0, seed=1, n=46, a=0.55, y0=0):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y, r, v = rnd.random() * w, rnd.random() * h, rnd.uniform(3, 9), rnd.uniform(60, 150)
        yy = (y + v * t) % h
        if yy > y0:
            circ(c, x + 14 * math.sin(t * 1.4 + y), yy, r, col, a)


def garland(c, w, y, cols, wire, t=0.0, sag=46, spans=3):
    span = w / spans
    pts = [(x, y + sag * (1 - (2 * ((x % span) / span) - 1) ** 2)) for x in range(-10, w + 20, 6)]
    line(c, pts, wire, 5)
    n = spans * 5
    for i in range(n):
        x = (i + 0.5) * w / n
        yy = y + sag * (1 - (2 * ((x % span) / span) - 1) ** 2)
        col = cols[i % len(cols)]
        on = 1.0 if t == 0 else 0.55 + 0.45 * math.sin(t * 5 + i * 2.1)
        circ(c, x, yy + 26, 34, col, 0.22 * on)
        rrect(c, x - 7, yy - 3, 14, 14, 3, wire)
        c.save(); c.translate(x, yy + 27); c.scale(1, 1.35)
        circ(c, 0, 0, 14, col); c.restore()


def tree(c, cx, base, h, t=0.0, green="#13805A", dark="#0E6447", lights=("#FFD84D", "#FF5C8A", "#7FE3FF", "#FFFFFF"), trunk="#7A4A2A", top="#FFD84D"):
    rrect(c, cx - h * 0.05, base - h * 0.12, h * 0.1, h * 0.12, 4, trunk)
    tiers = [(0.10, 0.36, 0.62), (0.32, 0.29, 0.44 + 0.42), (0.54, 0.21, 1.0)]
    for i, (b, hw, tp) in enumerate(tiers):
        yb, yt = base - h * b, base - h * tp * 0.93
        poly(c, [(cx, yt), (cx + h * hw, yb), (cx - h * hw, yb)], green)
        poly(c, [(cx, yt), (cx + h * hw, yb), (cx + h * 0.02, yb)], dark, 0.55)
    k = 0
    for (b, hw, tp) in tiers:
        yb = base - h * b - h * 0.035
        m = max(3, int(hw * 14))
        for j in range(m):
            x = cx + (j / (m - 1) * 2 - 1) * h * hw * 0.80
            col = lights[k % len(lights)]
            on = 1.0 if t == 0 else 0.6 + 0.4 * math.sin(t * 5 + k * 1.9)
            yy = yb - h * 0.012 * (j % 2)
            circ(c, x, yy, h * 0.036, col, 0.25 * on)
            circ(c, x, yy, h * 0.02, col, on)
            k += 1
    star(c, cx, base - h * 0.94, h * 0.075 * (1 + (0.08 * math.sin(t * 4))), top)


def gift(c, x, base, w, h, col, rib):
    rrect(c, x, base - h, w, h, 10, col)
    rrect(c, x - w * 0.04, base - h, w * 1.08, h * 0.22, 8, col)
    c.rectangle(x - w * 0.04, base - h * 0.78, w * 1.08, 5); fill(c, "#000000", 0.15)
    c.rectangle(x + w * 0.42, base - h, w * 0.16, h); fill(c, rib)
    for s in (-1, 1):
        c.save(); c.translate(x + w / 2 + s * w * 0.15, base - h - w * 0.09); c.rotate(s * -0.45); c.scale(1.5, 1)
        c.new_path(); c.arc(0, 0, w * 0.085, 0, 2 * math.pi); c.set_line_width(w * 0.05); c.set_source_rgb(*rgb(rib)); c.stroke(); c.restore()
    circ(c, x + w / 2, base - h - w * 0.03, w * 0.055, rib)


def santa_hat(c, x, y, w, rot=0.0, red="#D3122E", white="#FFFFFF"):
    """x,y = mitten av brättet."""
    c.save(); c.translate(x, y); c.rotate(rot)
    c.new_path(); c.move_to(-w * 0.42, 0)
    c.curve_to(-w * 0.32, -w * 0.55, w * 0.05, -w * 0.78, w * 0.62, -w * 0.38)
    c.curve_to(w * 0.35, -w * 0.42, w * 0.40, -w * 0.18, w * 0.42, 0); c.close_path(); fill(c, red)
    rrect(c, -w * 0.5, -w * 0.09, w, w * 0.2, w * 0.1, white)
    circ(c, w * 0.63, -w * 0.33, w * 0.11, white)
    c.restore()


def browser(c, x, y, w, h, accent, page="#FFFFFF", hat=False, bar="#111317"):
    rrect(c, x + 12, y + 14, w, h, 26, "#000000", 0.18)
    rrect(c, x, y, w, h, 26, page)
    rrect(c, x, y, w, 60, 26, bar); c.rectangle(x, y + 34, w, 26); fill(c, bar)
    for i, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        circ(c, x + 34 + i * 30, y + 30, 9, col)
    rrect(c, x + 140, y + 16, w - 180, 28, 14, "#FFFFFF", 0.22)
    rrect(c, x + 34, y + 92, w * 0.52, 34, 10, bar)
    rrect(c, x + 34, y + 142, w * 0.38, 20, 8, bar, 0.25)
    rrect(c, x + 34, y + 176, w * 0.44, 20, 8, bar, 0.25)
    if h > 270:
        rrect(c, x + 34, y + 218, w * 0.3, 48, 24, accent)
    rrect(c, x + w * 0.64, y + 92, w * 0.36 - 34, h - 126, 18, accent)
    if hat:
        santa_hat(c, x + 50, y + 6, 190, -0.35)


def snowman(c, cx, base, h, scarf="#D3122E"):
    w1, w2, w3 = h * 0.26, h * 0.19, h * 0.135
    ys = [base - w1 * 0.95, base - w1 * 1.8 - w2 * 0.6, base - w1 * 1.8 - w2 * 1.95 - w3 * 0.25]
    for r, y in zip((w1, w2, w3), ys):
        circ(c, cx, y, r, "#FFFFFF"); 
    for s in (-1, 1):
        line(c, [(cx + s * w2 * 0.8, ys[1] - 10), (cx + s * w2 * 1.9, ys[1] - w2 * 0.8)], "#6B3F22", h * 0.018)
        circ(c, cx + s * w3 * 0.36, ys[2] - w3 * 0.15, h * 0.014, "#111317")
    poly(c, [(cx, ys[2]), (cx + w3 * 1.15, ys[2] + w3 * 0.22), (cx, ys[2] + w3 * 0.3)], "#FF7A1A")
    for k in (-0.4, 0.05, 0.5):
        circ(c, cx, ys[1] + k * w2, h * 0.014, "#111317")
    rrect(c, cx - w3 * 0.98, ys[2] + w3 * 0.68, w3 * 1.96, w3 * 0.42, w3 * 0.2, scarf)
    rrect(c, cx + w3 * 0.3, ys[2] + w3 * 0.8, w3 * 0.42, w3 * 1.5, w3 * 0.12, scarf)
    rrect(c, cx - w3 * 1.05, ys[2] - w3 * 0.86, w3 * 2.1, h * 0.03, 6, "#111317")
    rrect(c, cx - w3 * 0.68, ys[2] - w3 * 1.95, w3 * 1.36, w3 * 1.15, 8, "#111317")


def mug(c, x, base, w, col, t=0.0, steam="#FFFFFF"):
    h = w * 0.95
    c.new_path(); c.arc(x + w, base - h * 0.5, w * 0.24, -math.pi / 2, math.pi / 2); c.set_line_width(w * 0.11); c.set_source_rgb(*rgb(col)); c.stroke()
    rrect(c, x, base - h, w, h, w * 0.14, col)
    c.save(); c.translate(x + w / 2, base - h + 6); c.scale(1, 0.18); circ(c, 0, 0, w * 0.46, "#5A2E17"); c.restore()
    flake(c, x + w / 2, base - h * 0.45, w * 0.22, "#FFFFFF", 0.9)
    for k in (-1, 0, 1):
        pts = [(x + w / 2 + k * w * 0.24 + 11 * math.sin(i * 0.55 + t * 3 + k), base - h - 26 - i * w * 0.05) for i in range(12)]
        line(c, pts, steam, w * 0.045, 0.65)


def candles(c, x, base, w, lit=4, t=0.0, col="#FFFFFF", tray="#8A4B22"):
    g = w / 4
    for i in range(4):
        h = 250 - i * 38
        cx = x + g * (i + 0.5)
        rrect(c, cx - 27, base - 40 - h, 54, h + 10, 8, col)
        line(c, [(cx, base - 40 - h), (cx, base - 58 - h)], "#111317", 5)
        if i < lit:
            f = 1 + 0.08 * math.sin(t * 9 + i * 2)
            circ(c, cx, base - 88 - h, 58 * f, "#FFD84D", 0.22)
            c.save(); c.translate(cx, base - 84 - h); c.scale(0.62 * f, 1.25 * f); circ(c, 0, 0, 24, "#FFB02E"); circ(c, 0, 7, 12, "#FFF3B0"); c.restore()
    rrect(c, x - 16, base - 48, w + 32, 48, 16, tray)


def firework(c, cx, cy, R, col, col2="#FFFFFF", p=1.0, rays=16):
    """p 0..1 = hur långt smällen hunnit."""
    if p <= 0:
        return
    e = 1 - (1 - min(p, 1)) ** 3
    a = 1.0 if p <= 1 else max(0.0, 1 - (p - 1) * 1.6)
    if a <= 0:
        return
    for k in range(rays):
        g = 2 * math.pi * k / rays
        L = R * (1.0 if k % 2 == 0 else 0.72) * e
        s = L * 0.38
        cc = col if k % 2 == 0 else col2
        line(c, [(cx + s * math.cos(g), cy + s * math.sin(g)), (cx + L * math.cos(g), cy + L * math.sin(g))], cc, R * 0.045, a)
        circ(c, cx + (L + R * 0.1) * math.cos(g), cy + (L + R * 0.1) * math.sin(g), R * 0.038, cc, a)


def clock(c, cx, cy, r, face="#FFFFFF", ink="#111317", accent="#FF4F8B", minute=-0.52, hour=-0.045):
    circ(c, cx, cy, r, ink); circ(c, cx, cy, r * 0.9, face)
    for k in range(12):
        g = k * math.pi / 6
        line(c, [(cx + r * 0.74 * math.sin(g), cy - r * 0.74 * math.cos(g)), (cx + r * 0.82 * math.sin(g), cy - r * 0.82 * math.cos(g))], ink, r * (0.05 if k % 3 == 0 else 0.025))
    line(c, [(cx, cy), (cx + r * 0.42 * math.sin(hour), cy - r * 0.42 * math.cos(hour))], ink, r * 0.08)
    line(c, [(cx, cy), (cx + r * 0.66 * math.sin(minute), cy - r * 0.66 * math.cos(minute))], accent, r * 0.05)
    circ(c, cx, cy, r * 0.07, ink)


def confetti(c, w, y0, y1, cols, seed=3, n=60, t=0.0, a=1.0):
    rnd = random.Random(seed)
    for i in range(n):
        x, y, s, g, v = rnd.random() * w, rnd.uniform(y0, y1), rnd.uniform(9, 20), rnd.random() * 6.28, rnd.uniform(70, 190)
        yy = y0 + ((y - y0 + v * t) % (y1 - y0))
        c.save(); c.translate(x, yy); c.rotate(g + t * 2 * (1 if i % 2 else -1))
        c.rectangle(-s / 2, -s / 4, s, s / 2); fill(c, cols[i % len(cols)], a); c.restore()


def bauble(c, x, y0, y, r, col, band="#FFFFFF", wire="#FFFFFF"):
    line(c, [(x, y0), (x, y - r)], wire, 4, 0.8)
    rrect(c, x - r * 0.2, y - r * 1.16, r * 0.4, r * 0.24, 4, "#FFD84D")
    circ(c, x, y, r, col)
    c.save(); c.arc(x, y, r, 0, 2 * math.pi); c.clip()
    c.rectangle(x - r, y - r * 0.16, 2 * r, r * 0.32); fill(c, band, 0.9); c.restore()
    circ(c, x - r * 0.38, y - r * 0.45, r * 0.13, "#FFFFFF", 0.7)


def moon(c, x, y, r, col="#FFE9A8"):
    circ(c, x, y, r, col)
    for dx, dy, k in ((-0.3, -0.2, 0.18), (0.25, 0.3, 0.13), (0.3, -0.35, 0.09)):
        circ(c, x + dx * r, y + dy * r, k * r, "#E8C978", 0.7)
