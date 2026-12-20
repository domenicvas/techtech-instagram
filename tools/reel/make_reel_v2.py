"""Reels vecka 2 för Tech & Tech: 1080x1920, 30 fps, 12–16 s.
Samma stil som make_reel.py (krok -> problem/tips -> lösning -> CTA), men varje reel har eget ämne och egna färger.
Kör:  python tools/reel/make_reel_v2.py <nr 1-7> [stills]
Videon blir posts/videos/reel-v2-0N.mp4 (med beat från make_audio_v2.py) och omslaget posts/images/reel-v2-0N.jpg.
Säkra zoner: ingen text under y=1540 (Instagrams knappar/bildtext) eller till höger om x=930.
"""
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
X0, XMAX, YMAX = 90, 930, 1540
FD = "/usr/share/fonts/opentype/inter/"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TMP = os.path.join(HERE, "_build")


def F(name, size):
    return ImageFont.truetype(FD + name, int(size))


def C(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def clamp(t):
    return max(0.0, min(1.0, t))


def mix(c1, c2, t):
    t = clamp(t)
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_back(t):
    t = clamp(t)
    return 1 + 2.70158 * (t - 1) ** 3 + 1.70158 * (t - 1) ** 2


def prog(t, s, d):
    return clamp((t - s) / d)


def fit(d, text, name, size, maxw=XMAX - X0, min_size=40):
    while size > min_size and d.textlength(text, font=F(name, size)) > maxw:
        size -= 4
    return F(name, size)


def text_in(d, xy, txt, font, color, bg, p, dy=60):
    e = ease_out(p)
    d.text((xy[0], xy[1] + (1 - e) * dy), txt, font=font, fill=mix(bg, color, e))


def brand(d, fg):
    d.text((X0, 110), "TECH & TECH", font=F("Inter-Black.otf", 40), fill=fg)


def wipe(d, t, prev, direction):
    wp = ease_out(prog(t, 0, 0.35))
    if wp >= 1 or prev is None:
        return
    if direction == "right":
        d.rectangle((int(W * wp), 0, W, H), fill=prev)
    else:  # "up"
        d.rectangle((0, 0, W, int(H * (1 - wp))), fill=prev)


def blobs(d, t, col, seed):
    """Mjuka cirklar i bakgrunden som rör sig lite (dekor, ingen text)."""
    for k in range(3):
        a = seed * 1.7 + k * 2.1
        cx = W * (0.15 + 0.35 * k) + 40 * math.sin(t * 1.3 + a)
        cy = H * (0.22 + 0.3 * ((k * 7 + seed) % 3)) + 50 * math.cos(t * 1.1 + a)
        r = 150 + 60 * k
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)


# ---------------------------------------------------------------- scentyper
def s_hook(t, sp, P, prev):
    """Kroken: syns fullt redan i första bildrutan (= omslag), sen pop + understrykning."""
    bg = P[sp["bg"]]
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    blobs(d, t, P.get(sp.get("blob", ""), mix(bg, (255, 255, 255), 0.07)), sp.get("seed", 1))
    brand(d, P[sp["brand"]])
    y = sp.get("y", 560)
    for i, (txt, ck, size) in enumerate(sp["lines"]):
        f = fit(d, txt, "InterDisplay-Black.otf", size)
        last = i == len(sp["lines"]) - 1
        if last:
            # pulserande pop på sista raden
            s = 1 + 0.06 * math.sin(t * 7) * math.exp(-t * 0.8) + 0.04 * ease_back(prog(t, 0.2, 0.4))
            f = fit(d, txt, "InterDisplay-Black.otf", size * s, maxw=(XMAX - X0) * 1.04)
        else:
            dx = 8 * math.sin(t * 3 + i)
        d.text((X0 + (0 if last else dx), y), txt, font=f, fill=P[ck])
        y += int(f.size * 1.12)
    p2 = ease_out(prog(t, 0.6, 0.7))
    if p2 > 0:
        d.rounded_rectangle((X0, y + 20, X0 + int(520 * p2), y + 38), radius=9, fill=P[sp["line"]])
    return img


def s_list(t, sp, P, prev):
    bg = P[sp["bg"]]
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    brand(d, P[sp["ink"]])
    y = sp.get("y", 380)
    for i, ln in enumerate(sp["title"]):
        f = fit(d, ln, "InterDisplay-ExtraBold.otf", sp.get("tsize", 96))
        text_in(d, (X0, y), ln, f, P[sp["ink"]], bg, prog(t, 0.3 + 0.1 * i, 0.4))
        y += int(f.size * 1.12)
    y += 90
    n = len(sp["items"])
    ph = 150 if n <= 4 else 118
    gap = 210 if n <= 3 else (180 if n == 4 else 140)
    pill, mark_bg, mark_fg = P[sp["pill"]], P[sp["mark_bg"]], P[sp["mark_fg"]]
    for i, it in enumerate(sp["items"]):
        p = prog(t, 0.9 + i * sp.get("stagger", 0.5), 0.45)
        if p <= 0:
            continue
        e = ease_back(p)
        yy = y + i * gap
        x0 = X0 - (1 - ease_out(p)) * 120
        d.rounded_rectangle((x0, yy, x0 + XMAX - X0, yy + ph), radius=ph // 2, fill=mix(bg, pill, ease_out(p)))
        cx, cy, r = x0 + ph // 2, yy + ph // 2, int(ph * 0.29 * max(0.01, e))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=mark_bg)
        k = r * 0.45
        mk = sp.get("mark", "check")
        if mk == "cross":
            d.line((cx - k, cy - k, cx + k, cy + k), fill=mark_fg, width=10)
            d.line((cx - k, cy + k, cx + k, cy - k), fill=mark_fg, width=10)
        elif mk == "num":
            nf = F("Inter-Black.otf", max(8, r * 1.1))
            s = str(i + 1)
            d.text((cx - d.textlength(s, font=nf) / 2, cy - nf.size * 0.6), s, font=nf, fill=mark_fg)
        else:
            d.line((cx - k, cy + 2, cx - k * 0.2, cy + k * 0.8, cx + k, cy - k * 0.7), fill=mark_fg, width=9, joint="curve")
        itf = fit(d, it, "Inter-Bold.otf", 64 if n <= 4 else 54, maxw=XMAX - X0 - ph - 50)
        d.text((x0 + ph + 10, yy + ph / 2 - itf.size * 0.62), it, font=itf, fill=mix(pill, P[sp["item_ink"]], ease_out(p)))
    if sp.get("note"):
        nf = F("Inter-Medium.otf", 34)
        d.text((X0, y + n * gap + 10), sp["note"], font=nf, fill=mix(bg, P[sp["ink"]], prog(t, 2.6, 0.4)))
    return img


def phone(d, x, y, P, sp, ps, t):
    """Telefonmockup (440x860) med enkel sajt som scrollar."""
    pw, ph = 440, 860
    BL, WH = (12, 12, 14), (255, 255, 255)
    d.rounded_rectangle((x, y, x + pw, y + ph), radius=62, fill=BL)
    sx0, sy0, sx1, sy1 = x + 18, y + 18, x + pw - 18, y + ph - 18
    d.rounded_rectangle((sx0, sy0, sx1, sy1), radius=46, fill=WH)
    off = int(ease_out(ps) * 300)
    hero, btn = P[sp["hero"]], P[sp["btn"]]
    grey, cream = C("#EDEFF3"), C("#F4F1EA")
    blocks = [(0, 230, hero, "hero"), (255, 280, grey, "t1"), (300, 325, grey, "t2"),
              (360, 520, cream, "card"), (545, 705, cream, "card"), (735, 795, btn, "btn"), (830, 1100, grey, "foot")]
    top_lim, bot_lim = sy0 + 60, sy1 - 28
    for top, bot, col, kind in blocks:
        a, b = sy0 + 64 + top - off, sy0 + 64 + bot - off
        if b < top_lim or a > bot_lim:
            continue
        ac, bc = max(a, top_lim), min(b, bot_lim)
        if kind == "hero":
            d.rounded_rectangle((sx0 + 22, ac, sx1 - 22, bc), radius=22, fill=col)
            if a > sy0 + 40:
                hf = F("InterDisplay-Black.otf", 40)
                for j, ln in enumerate(sp.get("hero_text", ["Din nya", "hemsida."])):
                    d.text((sx0 + 48, a + 58 + j * 48), ln, font=hf, fill=P[sp.get("hero_ink", "dark")])
        elif kind in ("t1", "t2"):
            d.rounded_rectangle((sx0 + 34, ac, sx1 - (70 if kind == "t1" else 150), bc), radius=12, fill=col)
        elif kind == "btn":
            d.rounded_rectangle((sx0 + 34, ac, sx0 + 270, bc), radius=30, fill=col)
            if a >= top_lim and b <= bot_lim:
                d.text((sx0 + 64, a + 14), sp.get("btn_text", "Kontakta oss"), font=F("Inter-Bold.otf", 25), fill=P[sp.get("btn_ink", "white")])
        else:
            d.rounded_rectangle((sx0 + 22, ac, sx1 - 22, bc), radius=22, fill=col)
    d.rectangle((sx0 + 28, sy0, sx1 - 28, sy0 + 54), fill=WH)
    d.rounded_rectangle((x + pw / 2 - 60, y + 30, x + pw / 2 + 60, y + 64), radius=17, fill=BL)


def s_phone(t, sp, P, prev):
    bg = P[sp["bg"]]
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    brand(d, P[sp["ink"]])
    y = 250
    for i, (ln, ck) in enumerate(sp["title"]):
        f = fit(d, ln, "InterDisplay-Black.otf", sp.get("tsize", 112))
        text_in(d, (X0, y), ln, f, P[ck], bg, prog(t, 0.05 + 0.2 * i, 0.45))
        y += int(f.size * 1.1)
    if sp.get("note"):
        d.text((X0, y + 6), sp["note"], font=F("Inter-Medium.otf", 30), fill=mix(bg, P[sp["ink"]], prog(t, 1.6, 0.4) * 0.8))
    pp = ease_out(prog(t, 0.35, 0.7))
    py = int(H + 50 + (640 - H - 50) * pp)
    px = 560
    d.rounded_rectangle((px + 16, py + 22, px + 456, py + 882), radius=62, fill=mix(bg, (0, 0, 0), 0.25))
    phone(d, px, py, P, sp, prog(t, 1.4, 1.8), t)
    # badges till vänster om telefonen (x < 600) och ovanför y=1540
    for i, txt in enumerate(sp["badges"]):
        p = prog(t, 1.0 + i * 0.4, 0.35)
        if p <= 0:
            continue
        e = max(0.3, ease_back(p))
        f = F("Inter-Bold.otf", 40 * e)
        bx, by = X0 - 10 + (i % 2) * 30, 820 + i * 190
        tw = d.textlength(txt, font=f)
        d.rounded_rectangle((bx, by, bx + tw + 56, by + 84 * e), radius=42 * e, fill=P[sp["badge"]])
        d.text((bx + 28, by + 18 * e), txt, font=f, fill=P[sp["badge_ink"]])
    return img


def s_countdown(t, sp, P, prev):
    bg = P[sp["bg"]]
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    brand(d, P[sp["ink"]])
    y = 330
    for i, ln in enumerate(sp["title"]):
        f = fit(d, ln, "InterDisplay-ExtraBold.otf", 88)
        text_in(d, (X0, y), ln, f, P[sp["ink"]], bg, prog(t, 0.25 + 0.1 * i, 0.4))
        y += int(f.size * 1.12)
    cx, cy, R = W / 2 - 40, 1060, 280
    tt = clamp((t - 0.5) / 3.0)
    n = max(1, 5 - int(tt * 5)) if t < 3.5 else 0
    d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=mix(bg, P[sp["ink"]], 0.2), width=26)
    if t > 0.5:
        d.arc((cx - R, cy - R, cx + R, cy + R), -90, -90 + 360 * (1 - tt), fill=P[sp["ring"]], width=26)
    frac = (tt * 5) % 1
    s = 1 + 0.25 * (1 - ease_out(frac * 3))
    f = F("InterDisplay-Black.otf", 300 * s)
    txt = str(n) if n else "0"
    d.text((cx - d.textlength(txt, font=f) / 2, cy - f.size * 0.62), txt, font=f, fill=P[sp["ink"]])
    if sp.get("foot"):
        ff = fit(d, sp["foot"], "Inter-Bold.otf", 56)
        text_in(d, (X0, 1420), sp["foot"], ff, P[sp["ink"]], bg, prog(t, 2.6, 0.4), dy=30)
    return img


def s_steps(t, sp, P, prev):
    bg = P[sp["bg"]]
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    brand(d, P[sp["ink"]])
    f = fit(d, sp["title"], "InterDisplay-ExtraBold.otf", 96)
    text_in(d, (X0, 330), sp["title"], f, P[sp["ink"]], bg, prog(t, 0.3, 0.4))
    top, gap = 560, 230
    n = len(sp["steps"])
    lx = X0 + 50
    full = (n - 1) * gap
    pl = ease_out(prog(t, 0.8, 0.8 * n))
    d.line((lx, top + 50, lx, top + 50 + full), fill=mix(bg, P[sp["ink"]], 0.15), width=10)
    d.line((lx, top + 50, lx, top + 50 + full * pl), fill=P[sp["dot"]], width=10)
    for i, st in enumerate(sp["steps"]):
        p = prog(t, 0.8 + i * 0.75, 0.4)
        yy = top + i * gap
        r = 50 * (0.5 + 0.5 * ease_back(p)) if p > 0 else 34
        d.ellipse((lx - r, yy + 50 - r, lx + r, yy + 50 + r), fill=P[sp["dot"]] if p > 0 else mix(bg, P[sp["ink"]], 0.15))
        nf = F("Inter-Black.otf", 44)
        s = str(i + 1)
        d.text((lx - d.textlength(s, font=nf) / 2, yy + 22), s, font=nf, fill=P[sp["dot_ink"]] if p > 0 else bg)
        sf = fit(d, st, "Inter-Bold.otf", 58, maxw=XMAX - lx - 90)
        text_in(d, (lx + 90, yy + 18), st, sf, P[sp["ink"]], bg, p, dy=30)
    return img


def s_cta(t, sp, P, prev):
    bg = P[sp["bg"]]
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    brand(d, P[sp["ink"]])
    y = sp.get("y", 470)
    for i, (ln, ck) in enumerate(sp["head"]):
        f = fit(d, ln, "InterDisplay-Black.otf", sp.get("hsize", 104))
        text_in(d, (X0, y), ln, f, P[ck], bg, prog(t, 0.1 + 0.15 * i, 0.45))
        y += int(f.size * 1.1)
    if sp.get("price"):
        p = prog(t, 0.5, 0.45)
        if p > 0:
            s = 0.7 + 0.3 * ease_back(p)
            f = fit(d, sp["price"], "InterDisplay-Black.otf", 180 * s)
            d.text((X0, y + 10), sp["price"], font=f, fill=mix(bg, P[sp["price_col"]], ease_out(p)))
        y += 220
    if sp.get("sub"):
        y += 30
        sf = fit(d, sp["sub"], "Inter-Medium.otf", 46)
        text_in(d, (X0, y), sp["sub"], sf, P[sp["ink"]], bg, prog(t, 1.0, 0.4), dy=30)
    p = prog(t, 1.5, 0.45)
    if p > 0:
        e = ease_back(p)
        bw, bh = 840 * (0.85 + 0.15 * e), 160 * (0.85 + 0.15 * e)
        cx, cy = X0 + 420, 1270
        d.rounded_rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), radius=bh / 2, fill=mix(bg, P[sp["btn"]], ease_out(p)))
        f = F("InterDisplay-Black.otf", 74)
        tw = d.textlength("techtech.se", font=f)
        d.text((cx - tw / 2, cy - 46), "techtech.se", font=f, fill=mix(P[sp["btn"]], P[sp["btn_ink"]], ease_out(p)))
    p2 = prog(t, 2.1, 0.4)
    if p2 > 0:
        pulse = 0.75 + 0.25 * math.sin((t - 2.1) * 6)
        f = F("Inter-SemiBold.otf", 44)
        txt = "Beskriv din idé – länk i bio"
        tw = d.textlength(txt, font=f)
        d.text((X0 + 420 - tw / 2, 1420), txt, font=f, fill=mix(bg, P[sp["ink"]], ease_out(p2) * pulse))
    return img


KINDS = dict(hook=s_hook, list=s_list, phone=s_phone, countdown=s_countdown, steps=s_steps, cta=s_cta)

# ---------------------------------------------------------------- de 7 reelsen
REELS = {
    1: dict(  # 48 timmar – flamingo/citron
        P=dict(a=C("#FF4F8B"), b=C("#FFF35C"), dark=C("#2A0A1E"), white=C("#FFFFFF"), pale=C("#FF79A6")),
        scenes=[
            dict(kind="hook", dur=3.0, bg="a", brand="white", blob="pale", line="b", seed=1,
                 lines=[("Ny hemsida", "white", 150), ("på 48", "b", 170), ("timmar?", "b", 170)]),
            dict(kind="list", dur=3.6, bg="b", ink="dark", pill="white", mark_bg="a", mark_fg="white", item_ink="dark", mark="num",
                 title=["Det som brukar", "ta tid:"], items=["Texterna", "Bilderna", "Loggan"]),
            dict(kind="phone", dur=3.6, bg="dark", ink="white", badge="b", badge_ink="dark", hero="a", btn="dark",
                 hero_text=["Klar på", "48 h."], hero_ink="white",
                 title=[("Har du dem klara?", "white"), ("Då går det fort.", "b")], tsize=96,
                 badges=["Mobilanpassad", "Kontaktformulär", "Publicering"]),
            dict(kind="cta", dur=4.2, bg="a", ink="white", btn="b", btn_ink="dark", price_col="b",
                 head=[("Enklare sajter", "white"), ("inom 48 h*", "b")],
                 sub="*när materialet är klart"),
        ],
        audio=dict(bpm=124, seed=11, chords="Am-F-C-G", style="house", lead="pluck"),
    ),
    2: dict(  # 5-sekunderstestet – ocean/mint
        P=dict(a=C("#0B3D91"), b=C("#7FF0C8"), dark=C("#062A20"), white=C("#FFFFFF"), cream=C("#F4F1EA"), pale=C("#16509F")),
        scenes=[
            dict(kind="hook", dur=2.8, bg="a", brand="b", blob="pale", line="b", seed=2,
                 lines=[("Vad gör ditt", "white", 140), ("företag?", "white", 140), ("Du har 5 sek.", "b", 130)]),
            dict(kind="countdown", dur=3.6, bg="b", ink="dark", ring="a",
                 title=["Så länge har du", "på dig att förklara."], foot="Hinner besökaren fatta?"),
            dict(kind="list", dur=3.6, bg="cream", ink="a", pill="white", mark_bg="b", mark_fg="dark", item_ink="a",
                 title=["Tydlig på", "5 sekunder:"], items=["Rubrik: vad du gör", "Bild på ditt jobb", "Knapp: Kontakta oss"]),
            dict(kind="cta", dur=4.2, bg="a", ink="white", btn="b", btn_ink="dark", price_col="b",
                 head=[("Vi bygger den", "white"), ("tydliga sajten.", "b")], sub="Premium hemsida 6 499 kr exkl. moms"),
        ],
        audio=dict(bpm=100, seed=22, chords="Dm-Bb-F-C", style="halftime", lead="bell", tick=True),
    ),
    3: dict(  # Mobilen – varumärkesfärger neon/svart
        P=dict(a=C("#0A0B0D"), b=C("#8CFF3F"), white=C("#FFFFFF"), dark=C("#0A0B0D"), red=C("#FF4D4D"), grey=C("#1C1F24"), cream=C("#F4F1EA")),
        scenes=[
            dict(kind="hook", dur=3.0, bg="a", brand="b", blob="grey", line="b", seed=3,
                 lines=[("Har du kollat", "white", 140), ("din sajt i", "white", 140), ("mobilen?", "b", 170)]),
            dict(kind="list", dur=3.6, bg="cream", ink="dark", pill="white", mark_bg="red", mark_fg="white", item_ink="dark", mark="cross",
                 title=["Vanliga", "mobilproblem:"], items=["Pyttesmå texter", "Knappar som missas", "Sidan måste zoomas"]),
            dict(kind="phone", dur=3.6, bg="b", ink="dark", badge="dark", badge_ink="b", hero="dark", btn="dark", hero_ink="b",
                 hero_text=["Byggd för", "mobilen."],
                 title=[("Mobilanpassat", "dark"), ("från start.", "dark")],
                 badges=["Läsbar text", "Stora knappar", "Ring med ett tryck"]),
            dict(kind="cta", dur=4.2, bg="a", ink="white", btn="b", btn_ink="dark", price_col="b",
                 head=[("Premium hemsida", "white")], hsize=96, price="6 499 kr", sub="engångspris, exkl. moms"),
        ],
        audio=dict(bpm=128, seed=33, chords="Em-C-G-D", style="house", lead="square"),
    ),
    4: dict(  # Vad ingår – grape/sol
        P=dict(a=C("#5B2EFF"), b=C("#FFD84D"), dark=C("#1A1400"), white=C("#FFFFFF"), pale=C("#6E45FF")),
        scenes=[
            dict(kind="hook", dur=2.8, bg="a", brand="b", blob="pale", line="b", seed=4,
                 lines=[("Vad får man", "white", 150), ("för", "white", 150), ("6 499 kr?", "b", 180)]),
            dict(kind="list", dur=4.4, bg="b", ink="dark", pill="white", mark_bg="a", mark_fg="white", item_ink="dark", stagger=0.42,
                 title=["Det här ingår:"], y=340,
                 items=["Mobilanpassad design", "Kontaktformulär", "Domän år 1*", "Grundläggande SEO", "Företagsmejl", "Publicering"],
                 note="*domän upp till 250 kr"),
            dict(kind="phone", dur=3.4, bg="white", ink="a", badge="a", badge_ink="white", hero="b", btn="a",
                 title=[("Fast pris.", "a"), ("Inga timmar.", "dark")],
                 badges=["Engångspris", "Exkl. moms", "Betallänk"]),
            dict(kind="cta", dur=4.0, bg="a", ink="white", btn="b", btn_ink="dark", price_col="b",
                 head=[("Beskriv din idé.", "white")], hsize=96, price="6 499 kr", sub="engångspris, exkl. moms"),
        ],
        audio=dict(bpm=110, seed=44, chords="C-Am-F-G", style="funk", lead="pluck"),
    ),
    5: dict(  # Drift – teal/persika
        P=dict(a=C("#00A6A6"), b=C("#FFD9C2"), dark=C("#00302F"), white=C("#FFFFFF"), y=C("#FFE66D"), pale=C("#13B5B5"), coral=C("#FF5A36")),
        scenes=[
            dict(kind="hook", dur=3.0, bg="a", brand="white", blob="pale", line="y", seed=5,
                 lines=[("Vem fixar", "white", 150), ("sajten när", "white", 150), ("något ändras?", "y", 130)]),
            dict(kind="list", dur=3.8, bg="b", ink="dark", pill="white", mark_bg="a", mark_fg="white", item_ink="dark", stagger=0.45,
                 title=["Valfri drift", "ger dig:"], items=["Hosting", "Teknisk förvaltning", "Mindre ändringar", "Support"]),
            dict(kind="phone", dur=3.4, bg="dark", ink="white", badge="y", badge_ink="dark", hero="coral", btn="a", hero_ink="white",
                 hero_text=["Nya", "öppettider!"],
                 title=[("Skicka ändringen.", "white"), ("Vi fixar den.", "y")], tsize=100,
                 badges=["Nya öppettider", "Ny bild", "Nytt erbjudande"]),
            dict(kind="cta", dur=4.2, bg="a", ink="white", btn="y", btn_ink="dark", price_col="y",
                 head=[("Drift", "white")], price="249 kr/mån", sub="valfritt, exkl. moms"),
        ],
        audio=dict(bpm=96, seed=55, chords="Fmaj7-Em7-Dm7-C", style="lofi", lead="rhodes"),
    ),
    6: dict(  # Instagram -> egen sajt – bubblegum/natt
        P=dict(a=C("#1B1035"), b=C("#FF8FD1"), pink=C("#FF7AC6"), white=C("#FFFFFF"), dark=C("#2B0A1E"), pale=C("#2A1A4F")),
        scenes=[
            dict(kind="hook", dur=3.0, bg="a", brand="pink", blob="pale", line="pink", seed=6,
                 lines=[("Kunderna hittar", "white", 130), ("dig på Insta.", "white", 130), ("Sen då?", "pink", 190)]),
            dict(kind="list", dur=3.6, bg="b", ink="dark", pill="white", mark_bg="a", mark_fg="white", item_ink="dark", mark="num",
                 title=["Länken i bio", "ska leda till:"], items=["Dina tjänster", "Priser och info", "Ett sätt att nå dig"]),
            dict(kind="phone", dur=3.6, bg="a", ink="white", badge="pink", badge_ink="a", hero="b", btn="a",
                 title=[("En egen sajt", "white"), ("som du äger.", "pink")],
                 badges=["Egen domän", "Företagsmejl", "Kontaktformulär"]),
            dict(kind="cta", dur=4.2, bg="b", ink="dark", btn="a", btn_ink="white", price_col="a",
                 head=[("Vi bygger den", "dark"), ("åt dig.", "a")], sub="Premium hemsida 6 499 kr exkl. moms"),
        ],
        audio=dict(bpm=140, seed=66, chords="Gm-Eb-Bb-F", style="trap", lead="bell"),
    ),
    7: dict(  # 4 steg – körsbär/grädde
        P=dict(a=C("#E63946"), b=C("#F4F1EA"), dark=C("#111317"), white=C("#FFFFFF"), y=C("#FFD23F"), pale=C("#EE5560")),
        scenes=[
            dict(kind="hook", dur=2.8, bg="a", brand="white", blob="pale", line="y", seed=7,
                 lines=[("Från idé till", "white", 140), ("hemsida", "white", 170), ("i 4 steg.", "y", 170)]),
            dict(kind="steps", dur=4.4, bg="b", ink="dark", dot="a", dot_ink="white",
                 title="Så går det till:", steps=["Beskriv din idé", "Vi går igenom mål & innehåll", "Du får en betallänk", "Vi bygger & publicerar"]),
            dict(kind="phone", dur=3.4, bg="dark", ink="white", badge="y", badge_ink="dark", hero="a", btn="dark", hero_ink="white",
                 title=[("Enklare sajter", "white"), ("inom 48 h*", "y")],
                 note="*när materialet är klart", badges=["Mobilanpassad", "SEO-grund", "Företagsmejl"]),
            dict(kind="cta", dur=4.0, bg="a", ink="white", btn="y", btn_ink="dark", price_col="y",
                 head=[("Steg 1?", "y"), ("Beskriv din idé.", "white")], sub="Premium hemsida 6 499 kr exkl. moms"),
        ],
        audio=dict(bpm=118, seed=77, chords="Bm-G-D-A", style="disco", lead="square"),
    ),
}


def with_wipe(fn, sp, P, prev, direction):
    def f(t):
        img = fn(t, sp, P, prev)
        if prev is not None:
            wipe(ImageDraw.Draw(img), t, prev, direction)  # förra scenens färg glider undan ovanpå
        return img
    return f


def scene_fns(r):
    out, prev = [], None
    for sp in r["scenes"]:
        fn = KINDS[sp["kind"]]
        pv = prev
        out.append((with_wipe(fn, sp, r["P"], pv, sp.get("wipe", "up" if sp["kind"] == "phone" else "right")), sp["dur"]))
        prev = r["P"][sp["bg"]]
    return out


def cuts(r):
    c, acc = [], 0.0
    for sp in r["scenes"][:-1]:
        acc += sp["dur"]
        c.append(acc)
    return c


def render_scene(fn, dur, path):
    n = int(round(dur * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
           "-pix_fmt", "yuv420p", "-r", str(FPS), path]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        pr.stdin.write(fn(i / FPS).tobytes())
    pr.stdin.close()
    assert pr.wait() == 0


def build(nr, stills_only=False):
    r = REELS[nr]
    os.makedirs(TMP, exist_ok=True)
    fns = scene_fns(r)
    tag = f"reel-v2-{nr:02d}"
    if stills_only:
        for k, (fn, dur) in enumerate(fns):
            for tt in (0.0, dur * 0.4, dur - 0.05):
                fn(tt).save(os.path.join(TMP, f"{tag}_s{k + 1}_{tt:.2f}.jpg"), quality=85)
        return
    # omslag = första bildrutan (kroken syns fullt redan där)
    fns[0][0](0.0).save(os.path.join(ROOT, "posts", "images", f"{tag}.jpg"), "JPEG", quality=90)
    parts = []
    for k, (fn, dur) in enumerate(fns):
        p = os.path.join(TMP, f"{tag}_s{k}.mp4")
        render_scene(fn, dur, p)
        parts.append(p)
    lst = os.path.join(TMP, f"{tag}_list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{p}'\n" for p in parts)
    total = sum(s["dur"] for s in r["scenes"])
    wav = os.path.join(TMP, f"{tag}.wav")
    sys.path.insert(0, HERE)
    import make_audio_v2
    a = r["audio"]
    make_audio_v2.make_beat(wav, dur=total, cuts=cuts(r), ding_at=total - r["scenes"][-1]["dur"] + 1.6, **a)
    out = os.path.join(ROOT, "posts", "videos", f"{tag}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest",
                    "-movflags", "+faststart", out], check=True)
    print("klar:", out, f"{total:.1f} s")


if __name__ == "__main__":
    nrs = [int(sys.argv[1])] if len(sys.argv) > 1 and sys.argv[1] != "all" else list(REELS)
    for nr in nrs:
        build(nr, stills_only=len(sys.argv) > 2 and sys.argv[2] == "stills")
