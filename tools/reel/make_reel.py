"""Demo-reel för Tech & Tech: 1080x1920, 30 fps, ~15 s. Varje scen renderas till egen mp4."""
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FD = "/usr/share/fonts/opentype/inter/"
OUT = os.path.dirname(os.path.abspath(__file__))


def F(name, size):
    return ImageFont.truetype(FD + name, size)


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(lerp(x, y, t)) for x, y in zip(c1, c2))


def clamp(t):
    return max(0.0, min(1.0, t))


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_back(t):
    t = clamp(t)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def prog(t, start, dur):
    return clamp((t - start) / dur)


BLACK = hexrgb("#0A0B0D")
NEON = hexrgb("#8CFF3F")
WHITE = (255, 255, 255)
CORAL = hexrgb("#FF6B5A")
INK = hexrgb("#1B0E0B")
GRAPE = hexrgb("#5B2EFF")
SUN = hexrgb("#FFD84D")
MUTED = hexrgb("#9AA0A8")


def brand(d, bg, fg):
    d.text((90, 110), "TECH & TECH", font=F("Inter-Black.otf", 40), fill=fg)


def text_in(d, xy, txt, font, color, bg, p, dy=60):
    """Text som glider upp och tonar in (färg-lerp mot enfärgad bakgrund)."""
    e = ease_out(p)
    x, y = xy
    d.text((x, y + (1 - e) * dy), txt, font=font, fill=mix(bg, color, e))


# ------------------------------------------------------------------ Scen 1 (0–3.2 s)
def scene1(t):
    img = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(img)
    brand(d, BLACK, mix(BLACK, NEON, ease_out(prog(t, 0, 0.4))))
    big = F("InterDisplay-Black.otf", 150)
    text_in(d, (90, 640), "Din", big, WHITE, BLACK, prog(t, 0.15, 0.5))
    text_in(d, (90, 800), "hemsida", big, WHITE, BLACK, prog(t, 0.35, 0.5))
    # "kostar dig kunder?" poppar i neon
    p = prog(t, 0.9, 0.45)
    if p > 0:
        s = 0.6 + 0.4 * ease_back(p)
        f = F("InterDisplay-Black.otf", int(118 * s))
        d.text((90, 1000), "kostar dig", font=f, fill=mix(BLACK, NEON, ease_out(p)))
        d.text((90, 1000 + int(130 * s)), "kunder?", font=f, fill=mix(BLACK, NEON, ease_out(p)))
    # understrykning som ritas
    p2 = ease_out(prog(t, 1.5, 0.6))
    if p2 > 0:
        d.rectangle((90, 1290, 90 + int(560 * p2), 1304), fill=NEON)
    return img


# ------------------------------------------------------------------ Scen 2 (3.2 s)
def scene2(t):
    # wipe in: koralltäcke glider in från höger under första 0.35 s
    img = Image.new("RGB", (W, H), CORAL)
    d = ImageDraw.Draw(img)
    wp = ease_out(prog(t, 0, 0.35))
    if wp < 1:
        d.rectangle((int(W * wp), 0, W, H), fill=BLACK)
    brand(d, CORAL, INK)
    title = F("InterDisplay-ExtraBold.otf", 96)
    text_in(d, (90, 420), "3 vanliga", title, INK, CORAL, prog(t, 0.3, 0.4))
    text_in(d, (90, 530), "misstag:", title, INK, CORAL, prog(t, 0.4, 0.4))
    items = ["Laddar långsamt", "Otydligt vad du gör", "Svårt att kontakta dig"]
    itf = F("Inter-Bold.otf", 64)
    for i, it in enumerate(items):
        p = prog(t, 0.9 + i * 0.55, 0.45)
        if p <= 0:
            continue
        e = ease_back(p)
        y = 820 + i * 220
        x0 = 90 - (1 - ease_out(p)) * 120
        # vit pill
        d.rounded_rectangle((x0, y - 30, x0 + 900, y + 120), radius=75, fill=mix(CORAL, WHITE, ease_out(p)))
        # rött kryss-cirkel
        cx, cy, r = x0 + 75, y + 45, int(42 * max(0.01, e))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=INK)
        k = r * 0.45
        d.line((cx - k, cy - k, cx + k, cy + k), fill=CORAL, width=10)
        d.line((cx - k, cy + k, cx + k, cy - k), fill=CORAL, width=10)
        d.text((x0 + 150, y + 6), it, font=itf, fill=mix(WHITE, INK, ease_out(p)))
    return img


# ------------------------------------------------------------------ Scen 3 (3.6 s)
def phone(d, x, y, p_scroll):
    """Telefonmockup med enkel sajt som scrollar."""
    pw, ph = 520, 1000
    d.rounded_rectangle((x, y, x + pw, y + ph), radius=70, fill=BLACK)
    sx0, sy0, sx1, sy1 = x + 22, y + 22, x + pw - 22, y + ph - 22
    d.rounded_rectangle((sx0, sy0, sx1, sy1), radius=52, fill=WHITE)
    off = int(ease_out(p_scroll) * 380)
    # innehåll (klippt manuellt till skärmen)
    blocks = [
        (0, 260, NEON, "hero"),
        (290, 330, hexrgb("#EDEFF3"), "text"),
        (360, 330, hexrgb("#EDEFF3"), "text2"),
        (420, 600, hexrgb("#F4F1EA"), "card"),
        (630, 810, hexrgb("#F4F1EA"), "card"),
        (840, 900, GRAPE, "btn"),
        (940, 1200, hexrgb("#EDEFF3"), "foot"),
    ]
    for top, bot, col, kind in blocks:
        t0 = sy0 + 70 + top - off
        t1 = sy0 + 70 + bot - off
        if kind in ("text", "text2"):
            t1 = t0 + 26
        if t1 < sy0 + 60 or t0 > sy1 - 30:
            continue
        t0c, t1c = max(t0, sy0 + 60), min(t1, sy1 - 30)
        if kind == "hero":
            d.rounded_rectangle((sx0 + 26, t0c, sx1 - 26, t1c), radius=24, fill=col)
            if t0 > sy0 + 40:
                d.text((sx0 + 56, t0 + 70), "Din nya", font=F("InterDisplay-Black.otf", 46), fill=BLACK)
                d.text((sx0 + 56, t0 + 125), "hemsida.", font=F("InterDisplay-Black.otf", 46), fill=BLACK)
        elif kind == "text":
            d.rounded_rectangle((sx0 + 40, t0c, sx1 - 80, t1c), radius=13, fill=col)
        elif kind == "text2":
            d.rounded_rectangle((sx0 + 40, t0c, sx1 - 180, t1c), radius=13, fill=col)
        elif kind == "btn":
            d.rounded_rectangle((sx0 + 40, t0c, sx0 + 300, t1c), radius=30, fill=col)
            if t0 >= sy0 + 60 and t1 <= sy1 - 30:
                d.text((sx0 + 78, t0 + 14), "Kontakta oss", font=F("Inter-Bold.otf", 28), fill=WHITE)
        else:
            d.rounded_rectangle((sx0 + 26, t0c, sx1 - 26, t1c), radius=24, fill=col)
    # statusbar + notch
    d.rectangle((sx0 + 30, sy0, sx1 - 30, sy0 + 58), fill=WHITE)
    d.rounded_rectangle((x + pw / 2 - 70, y + 34, x + pw / 2 + 70, y + 72), radius=19, fill=BLACK)


def scene3(t):
    img = Image.new("RGB", (W, H), GRAPE)
    d = ImageDraw.Draw(img)
    brand(d, GRAPE, WHITE)
    title = F("InterDisplay-Black.otf", 120)
    text_in(d, (90, 260), "Vi fixar", title, WHITE, GRAPE, prog(t, 0.05, 0.45))
    text_in(d, (90, 400), "det.", title, SUN, GRAPE, prog(t, 0.25, 0.45))
    pp = ease_out(prog(t, 0.35, 0.7))
    py = int(lerp(H + 50, 700, pp))
    # skugga
    d.rounded_rectangle((290 + 18, py + 24, 810 + 18, py + 1024), radius=70, fill=hexrgb("#3E1CC0"))
    phone(d, 280, py, prog(t, 1.4, 1.8))
    # badges
    for i, (txt, delay) in enumerate([("Mobilanpassad", 1.1), ("SEO-grund", 1.5), ("Klar på 48 h*", 1.9)]):
        p = prog(t, delay, 0.35)
        if p <= 0:
            continue
        e = ease_back(p)
        f = F("Inter-Bold.otf", int(40 * max(0.3, e)))
        bx = [60, 700, 640][i]
        by = [980, 1240, 1520][i]
        tw = d.textlength(txt, font=f)
        d.rounded_rectangle((bx, by, bx + tw + 56, by + 80 * max(0.3, e)), radius=40, fill=SUN)
        d.text((bx + 28, by + 16 * max(0.3, e)), txt, font=f, fill=INK)
    d.text((90, 560), "*enklare sajter, när materialet är klart", font=F("Inter-Medium.otf", 30),
           fill=mix(GRAPE, hexrgb("#D8CCFF"), prog(t, 1.9, 0.4)))
    return img


# ------------------------------------------------------------------ Scen 4 (4.4 s)
def scene4(t):
    img = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(img)
    brand(d, BLACK, NEON)
    text_in(d, (90, 520), "Premium hemsida", F("InterDisplay-Bold.otf", 84), WHITE, BLACK, prog(t, 0.1, 0.45))
    # pris räknar upp
    pc = ease_out(prog(t, 0.4, 1.1))
    if pc > 0:
        val = int(round(lerp(29999, 6499, pc)))
        s = f"{val:,}".replace(",", " ") + " kr"
        d.text((90, 650), s, font=F("InterDisplay-Black.otf", 196), fill=mix(BLACK, NEON, ease_out(prog(t, 0.4, 0.3))))
    text_in(d, (90, 920), "engångspris, exkl. moms", F("Inter-Medium.otf", 48), MUTED, BLACK, prog(t, 1.3, 0.4), dy=30)
    # CTA-knapp
    p = prog(t, 1.9, 0.45)
    if p > 0:
        e = ease_back(p)
        bw, bh = 900 * (0.85 + 0.15 * e), 170 * (0.85 + 0.15 * e)
        cx, cy = W / 2, 1330
        d.rounded_rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), radius=bh / 2,
                            fill=mix(BLACK, NEON, ease_out(p)))
        f = F("InterDisplay-Black.otf", 76)
        txt = "techtech.se"
        tw = d.textlength(txt, font=f)
        d.text((cx - tw / 2, cy - 46), txt, font=f, fill=mix(NEON, BLACK, ease_out(p)))
    # pulserande "Länk i bio"
    p2 = prog(t, 2.5, 0.4)
    if p2 > 0:
        pulse = 0.75 + 0.25 * math.sin((t - 2.5) * 6)
        f = F("Inter-SemiBold.otf", 46)
        txt = "Beskriv din idé – länk i bio"
        tw = d.textlength(txt, font=f)
        d.text((W / 2 - tw / 2, 1480), txt, font=f, fill=mix(BLACK, WHITE, ease_out(p2) * pulse))
    return img


SCENES = [("s1", scene1, 3.2), ("s2", scene2, 3.4), ("s3", scene3, 3.6), ("s4", scene4, 4.4)]


def render(name, fn, dur):
    n = int(round(dur * FPS))
    tmp = os.path.join(OUT, f"{name}.tmp.mp4")
    final = os.path.join(OUT, f"{name}.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
           "-pix_fmt", "yuv420p", "-r", str(FPS), tmp]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        pr.stdin.write(fn(i / FPS).tobytes())
    pr.stdin.close()
    if pr.wait() == 0:
        os.replace(tmp, final)
    return final


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for name, fn, dur in SCENES:
            for tt in (dur * 0.35, dur - 0.05):
                fn(tt).save(os.path.join(OUT, f"still_{name}_{tt:.2f}.jpg"), quality=88)
        sys.exit()
    files = [render(*s) for s in SCENES]
    with open(os.path.join(OUT, "list.txt"), "w") as f:
        for p in files:
            f.write(f"file '{p}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i",
                    os.path.join(OUT, "list.txt"), "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-shortest",
                    "-movflags", "+faststart", os.path.join(OUT, "techtech-reel-demo.mp4")], check=True)
    print("klar")
