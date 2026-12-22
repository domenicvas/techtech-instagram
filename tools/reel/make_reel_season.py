"""Säsongsreels (jul + nyår): samma scener som make_reel_v2.py med egna illustrationer ovanpå.
Kör:  python tools/reel/make_reel_season.py <jul|nyar> [stills]"""
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import make_audio_v2
import make_reel_v2 as R
import season_art as A

W, H, C = R.W, R.H, R.C
PARTY = ["#FFD84D", "#FF5C8A", "#7FE3FF", "#8CFF3F", "#FFFFFF"]
LIGHTS = PARTY[:4]


def rise(t, s=0.15, d=0.7):
    return (1 - R.ease_out(R.prog(t, s, d))) * 700


def o_tree(c, t):
    A.snow(c, W, H, "#FFFFFF", t, seed=2, n=70)
    A.garland(c, W, 215, LIGHTS, "#FFFFFF", t + 0.01)
    A.tree(c, 540, 1800, 800, t + 0.01)
    A.gift(c, 90, 1800, 190, 170, "#FFD84D", "#0B4D3A")
    A.gift(c, 800, 1800, 200, 220, "#7FE3FF", "#FFFFFF")


def o_garland(c, t):
    A.garland(c, W, 215, LIGHTS, "#3A1A0A", t + 0.01)
    y = 1840 + rise(t, 1.6)
    A.gift(c, 120, y, 240, 200, "#C8102E", "#FFD84D")
    A.gift(c, 410, y, 200, 280, "#13805A", "#FFFFFF")
    A.gift(c, 660, y, 270, 170, "#5B2EFF", "#FFD84D")


def o_mug(c, t):
    A.moon(c, 850, 330, 90)
    A.snow(c, W, H, "#FFFFFF", t, seed=7, n=70)
    A.mug(c, 330, 1640 + rise(t), 360, "#D3122E", t)


def o_snowman(c, t):
    A.snow(c, W, H, "#FFFFFF", t, seed=9, n=70)
    y = 1890 + rise(t, 0.3)
    A.snowman(c, 850, y, 310)
    A.tree(c, 230, y, 330, t + 0.01)


def bursts(c, t, items):
    for x, y, r, a, b, t0 in items:
        k = t - t0
        if k > 0:
            A.firework(c, x, y, r, a, b, (k % 1.9) / 0.75)


def o_fire(c, t):
    if t < 0.03:  # omslag
        t = 0.62
    bursts(c, t, [(260, 1230, 190, "#FFD84D", "#FFFFFF", -0.05), (790, 1330, 230, "#FF5C8A", "#FFD84D", 0.0), (470, 1610, 200, "#8CFF3F", "#7FE3FF", 0.15), (820, 290, 110, "#7FE3FF", "#FFFFFF", 0.1)])


def o_conf(c, t):
    A.confetti(c, W, 1560, H, ["#5B2EFF", "#FF4F8B", "#00A6A6", "#FFFFFF"], t=t, n=60)


def o_count(c, t):
    if t > 3.5:
        bursts(c, t - 3.5 + 0.1, [(200, 760, 150, "#5B2EFF", "#FF4F8B", 0), (900, 820, 150, "#FF4F8B", "#5B2EFF", 0.05), (850, 1560, 130, "#00A6A6", "#5B2EFF", 0.1)])


def o_end(c, t):
    bursts(c, t, [(200, 330, 130, "#FFD84D", "#FFFFFF", 0.1), (870, 330, 160, "#FF5C8A", "#FFD84D", 0.5), (300, 1690, 170, "#7FE3FF", "#8CFF3F", 0.9), (800, 1700, 170, "#FFD84D", "#FF5C8A", 0.3)])


REELS = {
    "jul": dict(
        P=dict(a=C("#C8102E"), b=C("#F4B66A"), n=C("#16205C"), g=C("#0B4D3A"), y=C("#FFD84D"), dark=C("#3A1A0A"), white=C("#FFFFFF"), pale=C("#D22A45")),
        scenes=[
            dict(kind="hook", dur=3.2, bg="a", brand="white", blob="pale", line="y", seed=1, y=400, art=o_tree,
                 lines=[("Från oss till dig:", "white", 90), ("God jul!", "y", 200)]),
            dict(kind="list", dur=3.6, bg="b", ink="dark", pill="white", mark_bg="a", mark_fg="white", item_ink="dark", y=400, art=o_garland,
                 title=["Önskelista för", "företagare:"], items=["Lugna dagar", "God mat", "Noll krångel"]),
            dict(kind="hook", dur=3.2, bg="n", brand="white", blob="n", line="y", seed=3, y=480, art=o_mug,
                 lines=[("Stäng datorn.", "white", 140), ("Njut av julen.", "y", 140)]),
            dict(kind="cta", dur=4.0, bg="g", ink="white", btn="y", btn_ink="dark", art=o_snowman, y=430,
                 head=[("God jul", "y"), ("& god fortsättning!", "white")], sub="önskar Tech & Tech"),
        ],
        audio=dict(bpm=112, seed=2412, chords="C-Am-F-G", style="funk", lead="bell")),
    "nyar": dict(
        P=dict(a=C("#0A0B0D"), b=C("#FFD23F"), v=C("#5B2EFF"), g=C("#8CFF3F"), dark=C("#1A1400"), white=C("#FFFFFF"), pink=C("#FF4F8B")),
        scenes=[
            dict(kind="hook", dur=3.0, bg="a", brand="g", blob="a", line="g", seed=1, y=500, art=o_fire,
                 lines=[("Hej då 2026.", "white", 140), ("Hej 2027!", "g", 180)]),
            dict(kind="countdown", dur=4.4, bg="b", ink="dark", ring="v", art=o_count,
                 title=["Är ditt företag", "redo för nästa år?"], foot="Snart smäller det!"),
            dict(kind="list", dur=3.6, bg="g", ink="a", pill="white", mark_bg="v", mark_fg="white", item_ink="a", mark="num", art=o_conf,
                 title=["Nyårslöften", "för företaget:"], items=["Svara snabbare", "Visa fler jobb", "Synas bättre"]),
            dict(kind="cta", dur=4.2, bg="v", ink="white", btn="b", btn_ink="dark", art=o_end, y=560,
                 head=[("Gott nytt år!", "b"), ("Vi ses 2027.", "white")], hsize=120, sub="önskar Tech & Tech"),
        ],
        audio=dict(bpm=126, seed=3112, chords="F-G-Am-C", style="house", lead="square")),
}


def fns(r):
    out = []
    for (fn, dur), sp in zip(R.scene_fns(r), r["scenes"]):
        out.append((lambda t, fn=fn, art=sp["art"]: A.overlay(fn(t), lambda c: art(c, t)), dur))
    return out


def build(name, stills=False):
    r, tag = REELS[name], f"reel-{name}-01"
    os.makedirs(R.TMP, exist_ok=True)
    fs = fns(r)
    if stills:
        for k, (fn, dur) in enumerate(fs):
            for j, tt in enumerate((0.0, dur * 0.45, dur - 0.05)):
                fn(tt).save(os.path.join(R.TMP, f"{tag}_s{k}{j}.jpg"), quality=85)
        return
    fs[0][0](0.0).save(os.path.join(R.ROOT, "posts", "images", f"{tag}.jpg"), "JPEG", quality=90)
    total = sum(s["dur"] for s in r["scenes"])
    wav, out = os.path.join(R.TMP, tag + ".wav"), os.path.join(R.ROOT, "posts", "videos", tag + ".mp4")
    make_audio_v2.make_beat(wav, dur=total, cuts=R.cuts(r), ding_at=total - r["scenes"][-1]["dur"] + 1.6, **r["audio"])
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(R.FPS), "-i", "-", "-i", wav,
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for fn, dur in fs:
        for i in range(round(dur * R.FPS)):
            pr.stdin.write(fn(i / R.FPS).tobytes())
    pr.stdin.close()
    assert pr.wait() == 0
    print("klar:", out, f"{total:.1f} s")


if __name__ == "__main__":
    build(sys.argv[1], len(sys.argv) > 2)
