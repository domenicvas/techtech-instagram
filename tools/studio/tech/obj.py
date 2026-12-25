"""3D-föremål (three.js) -> 120 genomskinliga bildrutor per föremål i tech/frames/. Kräver: npm i three i /tmp/npm"""
import base64, os, sys
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__))
with sync_playwright() as p:
    b = p.chromium.launch(args=["--allow-file-access-from-files", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    for n in sys.argv[1:] or ["ror", "tak", "korv"]:
        pg = b.new_page(viewport={"width": 760, "height": 760}); pg.on("console", lambda m: m.type == "error" and print(m.text)); pg.on("pageerror", lambda e: print(e))
        pg.goto(f"file://{H}/obj.html#{n}"); pg.wait_for_function("window.ok", timeout=60000); os.makedirs(f"{H}/frames/{n}", exist_ok=True)
        for i in range(120): open(f"{H}/frames/{n}/{i:03d}.webp", "wb").write(base64.b64decode(pg.evaluate("i=>window.frame(i/120)", i).split(",")[1]))
        print(n, flush=True); pg.close()
