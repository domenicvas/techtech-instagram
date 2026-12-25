"""Bilder och karuseller: varje <section> i en HTML-fil blir en JPEG (1080x1350).
Kör: python tools/studio/render_slides.py v2026-53 [filnamn ...]   (kräver playwright)"""
import glob, os, sys
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "..", "..", "posts", "images")
week, only = sys.argv[1], sys.argv[2:]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1350})
    for f in sorted(glob.glob(f"{H}/{week}/[kb]-*.html")):
        n = os.path.basename(f)[:-5]
        if only and n not in only: continue
        pg.goto("file://" + f); pg.evaluate("document.fonts.ready")
        # varna om något sticker utanför sin bild
        for w in pg.evaluate("""()=>[...document.querySelectorAll('section')].flatMap((s,i)=>{const R=s.getBoundingClientRect(),o=[];
          s.querySelectorAll('h1,h2,h3,p,li,.card,.foot,.m,.k,.q,.a').forEach(e=>{const r=e.getBoundingClientRect();if(!r.width)return;
          if(r.left<R.left+20||r.right>R.right-20||r.top<R.top+30||r.bottom>R.bottom-30||e.scrollWidth>e.clientWidth+4)o.push((i+1)+': '+e.textContent.trim().slice(0,40))});return o})"""):
            print("  VARNING", n, w)
        ss = pg.locator("section")
        for i in range(ss.count()):
            ss.nth(i).screenshot(path=f"{OUT}/{week}-{n}-{i+1}.jpg", type="jpeg", quality=92)
        print(n, ss.count())
    b.close()
