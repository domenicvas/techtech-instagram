"""Reels: renderar v…/r-*.html bildruta för bildruta till MP4 (1080x1920, 30 fps) med eget beat.
Kör: python tools/studio/render_reel.py v2026-53 [r-namn ...] [--still 1.5,4,9]   (kräver playwright, ffmpeg, numpy, scipy)"""
import glob, os, subprocess, sys, tempfile, zlib
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(H, "..", "..", "posts")
sys.path.insert(0, os.path.join(H, "..", "reel")); from make_audio_v2 import make_beat
a = sys.argv[1:]; still = None
if "--still" in a: i = a.index("--still"); still = [float(x) for x in a[i + 1].split(",")]; del a[i:i + 2]
week, only = a[0], a[1:]; FPS = 30
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    for f in sorted(glob.glob(f"{H}/{week}/r-*.html")):
        n = os.path.basename(f)[:-5]
        if only and n not in only: continue
        pg.goto("file://" + f); pg.evaluate("document.fonts.ready"); pg.evaluate("window.ready && window.ready.then(()=>1)")
        d = pg.evaluate("({...document.querySelector('.reel').dataset})"); dur = float(d["dur"])
        shot = lambda t, **k: (pg.evaluate("t=>window.seek(t)", t), pg.screenshot(type="jpeg", quality=92, **k))[1]
        if still:
            for t in still: shot(t, path=f"/tmp/{n}-{t:04.1f}.jpg")
            continue
        cuts = pg.evaluate("[...document.querySelectorAll('.sc')].map(e=>+e.dataset.s).filter(x=>x>0)")
        wav = tempfile.mktemp(suffix=".wav")
        if d.get("musik"):
            sys.path.insert(0, H); from musik import spar; spar(wav, d["musik"])
        else: make_beat(wav, dur, cuts, float(d["ding"]), bpm=int(d["bpm"]), seed=zlib.crc32(n.encode()) % 9999, chords=d["chords"], style=d["style"], lead=d["lead"])
        out = f"{P}/videos/{week}-{n}.mp4"
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-t", str(dur), "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        for i in range(int(dur * FPS)): ff.stdin.write(shot(i / FPS))
        ff.stdin.close(); assert ff.wait() == 0; os.remove(wav)
        shot(float(d.get("cover", 1)), path=f"{P}/images/{week}-{n}.jpg")
        print(n, os.path.getsize(out) // 1024, "kB", flush=True)
    b.close()
