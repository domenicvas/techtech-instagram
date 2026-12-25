"""Säsongs- och högtidsinlägg för Tech & Tech (egna illustrationer + fast datum i kön).
Kör:  python tools/season_posts.py            -> renderar bilder och lägger till poster i posts/queue.json
      python tools/season_posts.py preview DIR -> bara bilder till DIR
Varje post har "date" (ÅÅÅÅ-MM-DD) och "slot". scripts/post.py postar den bara den dagen.
"""
import json
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate_posts as G
import season_art as A

W, H, PAD = G.W, G.H, G.PAD
BASE = H - PAD - 40  # sidfotens linje: illustrationerna står på den

T = {
    "tomte": dict(bg="#C8102E", ink="#FFFFFF", muted="#FFDADF", accent="#FFD84D", chip_ink="#7A0618"),
    "gran": dict(bg="#0B4D3A", ink="#FFF8E7", muted="#BFE0D0", accent="#FFC94D", chip_ink="#0B4D3A"),
    "pepparkaka": dict(bg="#F4B66A", ink="#3A1A0A", muted="#6B3A1A", accent="#C8102E", chip_ink="#FFFFFF"),
    "frost": dict(bg="#BFE6FF", ink="#0A2A4A", muted="#33597D", accent="#D3122E", chip_ink="#FFFFFF"),
    "vinternatt": dict(bg="#16205C", ink="#FFFFFF", muted="#C4CCFF", accent="#FFD84D", chip_ink="#16205C"),
    "polka": dict(bg="#FF5C8A", ink="#FFFFFF", muted="#FFE6EE", accent="#FFF35C", chip_ink="#7A0F35"),
    "neon": G.THEMES["neon"], "sun": G.THEMES["sun"], "grape": G.THEMES["grape"], "acid": G.THEMES["acid"],
    "teal": G.THEMES["teal"], "ocean": G.THEMES["ocean"], "coral": G.THEMES["coral"],
}
LIGHTS = ["#FFD84D", "#FF5C8A", "#7FE3FF", "#8CFF3F"]
PARTY = ["#FFD84D", "#FF5C8A", "#7FE3FF", "#8CFF3F", "#FFFFFF"]


# --- motiv: fn(ctx, tema)
def m_tree(c, t):
    A.snow(c, W, BASE, "#FFFFFF", seed=4, y0=620)
    A.tree(c, 540, BASE, 520, green="#1FA374" if t["bg"] == "#0B4D3A" else "#13805A", dark="#0E6447")
    A.gift(c, 150, BASE, 150, 130, "#FFD84D", "#C8102E" if t["bg"] != "#C8102E" else "#0B4D3A")
    A.gift(c, 790, BASE, 170, 170, "#7FE3FF", "#FFFFFF")


def m_gifts(c, t):
    A.gift(c, 130, BASE, 250, 220, "#FFD84D", "#C8102E")
    A.gift(c, 420, BASE, 210, 330, "#13805A", "#FFFFFF")
    A.gift(c, 680, BASE, 270, 180, "#D3122E", "#FFD84D")
    A.snow(c, W, BASE, "#FFFFFF", seed=9, n=36, y0=720)


def m_browserhat(c, t):
    A.snow(c, W, BASE, "#FFFFFF", seed=6, n=40, y0=700)
    A.browser(c, 230, BASE - 370, 640, 340, t["accent"] if t["accent"] != "#FFD84D" else "#13805A", hat=True)


def m_snowman(c, t):
    A.snow(c, W, BASE, "#FFFFFF", seed=8, n=60, a=0.9, y0=640)
    A.snowman(c, 760, BASE, 500)
    A.tree(c, 330, BASE, 330)


def m_candles(c, t):
    A.moon(c, 850, 830, 74)
    A.snow(c, W, BASE, "#FFFFFF", seed=5, n=40, y0=680)
    A.candles(c, 200, BASE, 460)


def m_mug(c, t):
    A.mug(c, 390, BASE, 270, "#FFFFFF" if t["bg"] != "#BFE6FF" else "#D3122E")
    A.star(c, 180, 1090, 62, t["accent"], rot=0.2)
    A.star(c, 870, 1010, 46, t["accent"], rot=-0.3)


def m_fire(c, t):
    A.firework(c, 270, 900, 170, "#FFD84D", "#FFFFFF")
    A.firework(c, 800, 850, 200, "#FF5C8A", "#FFD84D")
    A.firework(c, 540, 1080, 130, "#7FE3FF" if t["bg"] != "#0A0B0D" else "#8CFF3F")


def m_clock(c, t):
    A.confetti(c, W, 640, BASE - 10, PARTY, n=46)
    A.clock(c, 540, BASE - 270, 235)


def m_confetti(c, t):
    A.confetti(c, W, 700, BASE - 10, ["#5B2EFF", "#FF4F8B", "#00A6A6", "#FFFFFF"] if t["bg"] in ("#FFD23F", "#8CFF3F") else PARTY, n=70)
    A.browser(c, 230, BASE - 350, 620, 330, "#FF4F8B")


def m_garland(c, t):
    A.garland(c, W, 150, LIGHTS, t["ink"])
    A.gift(c, 640, BASE, 130, 100, "#13805A", "#FFFFFF")
    A.gift(c, 800, BASE, 150, 150, "#D3122E", "#FFD84D")


def m_lightsnow(c, t):
    A.garland(c, W, 150, LIGHTS, t["ink"])
    A.snow(c, W, H - 150, "#FFFFFF", seed=12, n=26, a=0.8, y0=960)
    A.tree(c, 850, BASE, 230)
    A.tree(c, 700, BASE, 160)


def m_partylist(c, t):
    A.confetti(c, W, 1010, BASE - 15, ["#5B2EFF", "#FF4F8B", "#00A6A6", "#FFFFFF"] if t["bg"] in ("#FFD23F", "#8CFF3F") else PARTY, n=40)


CTA = G.CTA
JUL = "#godjul #jul2026"
NY = "#gottnyttår #nyår #2027"

P = [
    # ---- 23 december
    dict(id="jul-01", date="2026-12-23", slot="08:00", theme="gran", art=m_candles, label="23 DECEMBER", title="Dan före dopparedan.", sub="Granen på plats? Bra. Resten löser sig.",
         caption="Dan före dopparedan! 🕯️\n\nHur ligger ni till – allt klart eller sista-minuten-panik? Skriv i kommentarerna.", tags=JUL),
    dict(id="jul-02", date="2026-12-23", slot="12:00", theme="frost", art=m_lightsnow, kind="list", label="CHECKLISTA", title="Innan du går på julledigt", items=["Rätt öppettider på hemsidan", "Autosvar på mejlen", "Uppdaterad info på Google"],
         caption="Tre snabba saker som gör att kunderna slipper undra om du har öppet i jul. ✅\n\nSpara inlägget och bocka av innan du stänger datorn.", tags=JUL),
    dict(id="jul-03", date="2026-12-23", slot="16:00", theme="polka", art=m_gifts, label="JULKLAPPSTIPS", title="En klapp till företaget?", sub="Ny hemsida: 6 499 kr exkl. moms.\nInget papper, inget snöre.",
         caption="Alla andra får julklappar. Varför inte företaget? 🎁\n\nPremium hemsida till fast pris: 6 499 kr exkl. moms.", cta=True, tags=JUL),
    dict(id="jul-04", date="2026-12-23", slot="20:00", theme="vinternatt", art=m_mug, label="UPPESITTARKVÄLL", title="Uppesittarkväll!", sub="Klappar, lack och något varmt i koppen.",
         caption="Uppesittarkväll! ✨\n\nVad står på bordet hos er i kväll – glögg, pepparkakor eller skinkmacka?", tags=JUL),
    # ---- Julafton (reel kl. 16)
    dict(id="jul-05", date="2026-12-24", slot="08:00", theme="tomte", art=m_tree, label="JULAFTON", title="God jul!", sub="Önskar vi på Tech & Tech.", big=True,
         caption="God jul från oss på Tech & Tech! 🎄\n\nVi hoppas att du får en riktigt fin dag med dem du tycker om.", tags=JUL),
    dict(id="jul-06", date="2026-12-24", slot="12:00", theme="pepparkaka", art=m_garland, kind="list", numbered=True, label="JULAFTON", title="Dagens enda att göra-lista", items=["Ät gott", "Vila", "Lägg undan jobbmobilen", "Ta en pepparkaka till"],
         caption="Alla andra listor kan vänta. 🍪\n\nVilken punkt börjar du med?", tags=JUL),
    dict(id="jul-07", date="2026-12-24", slot="20:00", theme="vinternatt", art=m_browserhat, label="JULAFTON", title="Tomten levererar på en natt.", sub="Vi bygger din hemsida på 48 timmar.*\n*Gäller enklare hemsidor, när vi har fått dina texter och bilder.",
         caption="Tomten levererar på en natt. Vi bygger din hemsida på 48 timmar.* 🎅\n\nGod jul från oss på Tech & Tech!\n\n*Gäller enklare hemsidor, när vi har fått dina texter och bilder.", tags=JUL),
    # ---- Juldagen
    dict(id="jul-08", date="2026-12-25", slot="08:00", theme="frost", art=m_snowman, label="JULDAGEN", title="God fortsättning!", sub="I dag gäller mjukisbyxor och rester.",
         caption="God fortsättning! ☃️\n\nTa det lugnt i dag. Det är du värd.", tags=JUL),
    dict(id="jul-09", date="2026-12-25", slot="12:00", theme="gran", art=m_gifts, label="JULDAGEN", title="Fick du det du önskade dig?", sub="Bästa klappen i år – berätta!",
         caption="Hård klapp eller mjuk klapp? 🎁\n\nSkriv årets bästa julklapp i kommentarerna.", tags=JUL),
    dict(id="jul-10", date="2026-12-25", slot="20:00", theme="polka", art=m_browserhat, label="TANKE", title="Din hemsida jobbar när du är ledig.", sub="Kunder kan höra av sig även i jul.",
         caption="När du är ledig kan kunderna ändå hitta dina tjänster, dina öppettider och ditt kontaktformulär på hemsidan. 🎄", cta=True, tags=JUL),
    # ---- Annandag jul
    dict(id="jul-11", date="2026-12-26", slot="12:00", theme="frost", art=m_garland, kind="list", check=True, label="ANNANDAG JUL", title="3 saker att kolla på din hemsida i dag", items=["Öppna hemsidan i mobilen", "Kolla att telefonnumret stämmer", "Byt ut en gammal bild"],
         caption="Har du tio minuter över i dag? Kolla de här tre sakerna på din hemsida. 📱", cta=True, tags=JUL),
    dict(id="jul-12", date="2026-12-26", slot="20:00", theme="pepparkaka", art=m_mug, label="ANNANDAG JUL", title="Ny hemsida till fast pris", sub="Premium hemsida för 6 499 kr exkl. moms.",
         caption="En premium hemsida kostar 6 499 kr exkl. moms. Det är ett fast pris, så du vet vad du betalar innan vi börjar.", cta=True, tags="#mellandagar"),
    # ---- Mellandagarna
    dict(id="nyar-01", date="2026-12-27", slot="12:00", theme="frost", art=m_snowman, label="MELLANDAGARNA", title="Vill du ha en ny hemsida 2027?", sub="Skriv ner vad den ska innehålla, så bygger vi den.",
         caption="Mellandagarna är ett bra tillfälle att planera en ny hemsida. ❄️\n\nSkriv några rader om vad ditt företag gör och vad hemsidan ska innehålla. Det räcker för att börja.", cta=True, tags="#mellandagar"),
    dict(id="nyar-02", date="2026-12-28", slot="12:00", theme="teal", art=m_partylist, kind="list", check=True, label="MELLANDAGARNA", title="Kolla din hemsida inför nyår", items=["Stämmer priser och tjänster?", "Fungerar kontaktformuläret?", "Är bilderna från i år?"],
         caption="Tre frågor som visar om din hemsida behöver uppdateras inför 2027. 📋\n\nSpara listan och gå igenom hemsidan innan nyår.", cta=True, tags="#mellandagar"),
    dict(id="nyar-03", date="2026-12-29", slot="12:00", theme="coral", art=m_confetti, label="TIPS", title="Vilket årtal står det på din hemsida?", sub="Byt 2026 mot 2027 längst ner på sidan.",
         caption="Ett gammalt årtal längst ner på hemsidan får den att se övergiven ut. 👀\n\nKolla din i dag och byt till 2027 på nyårsdagen.", cta=True, tags="#mellandagar"),
    dict(id="nyar-04", date="2026-12-30", slot="12:00", theme="sun", art=m_partylist, kind="list", numbered=True, label="SNART NYÅR", title="3 nyårslöften för ditt företag", items=["Svara kunder snabbare", "Visa upp fler jobb", "Bli lättare att hitta"],
         caption="Löften som faktiskt går att hålla. 💪\n\nVilket är ditt företags nyårslöfte?", cta=True, tags=NY),
    # ---- Nyårsafton (reel kl. 16)
    dict(id="nyar-05", date="2026-12-31", slot="08:00", theme="grape", art=m_clock, label="NYÅRSAFTON", title="Sista dagen på 2026.", sub="Vad är du och ditt företag mest stolta över?",
         caption="Sista dagen på året! ⏰\n\nBerätta: vad är du och ditt företag mest stolta över under 2026?", tags=NY),
    dict(id="nyar-06", date="2026-12-31", slot="12:00", theme="acid", art=m_partylist, kind="list", numbered=True, label="NYÅRSAFTON", title="3 saker att sluta med 2027", items=["Skjuta upp hemsidan", "Använda suddiga bilder", "Visa fel öppettider"],
         caption="Tre saker som ditt företag kan sluta med nästa år. 👋\n\nVad vill du sluta med?", tags=NY),
    dict(id="nyar-07", date="2026-12-31", slot="20:00", theme="neon", art=m_fire, label="NYÅRSAFTON", title="Gott nytt år!", sub="Vi ses 2027.", big=True,
         caption="Gott nytt år från oss på Tech & Tech! 🎆\n\nTack för att du följer oss. Vi ses 2027!", tags=NY),
    # ---- Nyårsdagen och januari
    dict(id="nyar-08", date="2027-01-01", slot="08:00", theme="ocean", art=m_fire, label="NYÅRSDAGEN", title="Hej 2027!", sub="Ett helt nytt år att fylla.", big=True,
         caption="Hej 2027! 🎉\n\nVad ser du mest fram emot i år?", tags=NY),
    dict(id="nyar-09", date="2027-01-01", slot="16:00", theme="vinternatt", art=m_mug, label="NYÅRSDAGEN", title="God fortsättning på 2027!", sub="Ta en kopp kaffe och njut av ledigheten.",
         caption="God fortsättning på det nya året! ☕", tags=NY),
    dict(id="nyar-10", date="2027-01-04", slot="08:00", theme="sun", art=m_confetti, label="NYTT ÅR", title="Dags för en ny hemsida i år?", sub="Vi bygger den åt dig för 6 499 kr exkl. moms.",
         caption="Nytt år och ny arbetsvecka. Behöver ditt företag en ny hemsida bygger vi den åt dig. 🚀\n\nPremium hemsida: 6 499 kr exkl. moms.", cta=True, tags="#nyttår #2027"),
    dict(id="nyar-11", date="2027-01-06", slot="12:00", theme="gran", art=m_candles, label="TRETTONDAGEN", title="Trevlig trettondag jul!", sub="Vi på Tech & Tech önskar dig en skön ledig dag.",
         caption="Trevlig trettondag jul från oss på Tech & Tech! 🌟", tags="#trettondagen"),
    dict(id="nyar-12", date="2027-01-13", slot="12:00", theme="tomte", art=m_tree, label="TJUGONDAG KNUT", title="Granen åker ut. Hemsidan också?", sub="Vi byter ut din gamla hemsida mot en ny.",
         caption="I dag är det tjugondag Knut och dags att slänga ut granen. 🎄\n\nHar du en gammal hemsida som också behöver bytas ut? Vi bygger en ny.", cta=True, tags="#tjugondagknut"),
]

REELS = [
    dict(id="reel-jul-01", date="2026-12-24", slot="16:00", tags=JUL + " #reels",
         caption="God jul! 🎄\n\nStäng datorn, ta en pepparkaka till och njut av ledigheten. Vi hörs när du är tillbaka."),
    dict(id="reel-nyar-01", date="2026-12-31", slot="16:00", tags=NY + " #reels",
         caption="5, 4, 3, 2, 1 … 🎆\n\nHej då 2026, hej 2027! Vad är ditt företags nyårslöfte?"),
]


def render(p):
    t = T[p["theme"]]
    G.THEMES["_season"] = t
    if p.get("kind") == "list":
        img = Image.new("RGB", (W, H), t["bg"])
        A.overlay(img, lambda c: p["art"](c, t))
        # återanvänd listlayouten: rendera på samma bakgrund och lägg motivet under texten
        txt = G.render(p, "_season", 0)
        diff = Image.new("RGB", (W, H), t["bg"])
        from PIL import ImageChops
        mask = ImageChops.difference(txt, diff).convert("L").point(lambda v: min(255, v * 6))
        img.paste(txt, (0, 0), mask)
        return img
    img = Image.new("RGB", (W, H), t["bg"])
    A.overlay(img, lambda c: p["art"](c, t))
    d = ImageDraw.Draw(img)
    G.frame(d, t, p["label"], "")
    maxw = W - 2 * PAD
    tf, tl, lh = G.fit_title(d, p["title"], maxw, 1 if p.get("big") else 3, start=190 if p.get("big") else 108)
    y = G.draw_lines(d, tl, tf, PAD, 210, t["ink"], lh)
    d.rectangle((PAD, y + 24, PAD + 120, y + 32), fill=t["accent"])
    sf = G.font("Inter-Medium.otf", 42)
    y = G.draw_lines(d, G.wrap(d, p["sub"], sf, maxw), sf, PAD, y + 58, t["muted"], 56)
    p["_bottom"] = y
    return img


def text(p):
    return "\n\n".join([p["caption"]] + ([CTA] if p.get("cta") else []) + [f"{G.TAGS} {p['tags']}"])


def main():
    with open(G.QUEUE, encoding="utf-8") as f:
        queue = json.load(f)
    have = {q["id"] for q in queue}
    n = 0
    for p in P + REELS:
        reel = p["id"].startswith("reel-")
        if not reel:
            render(p).save(os.path.join(G.IMG_DIR, p["id"] + ".jpg"), "JPEG", quality=92)
        if p["id"] in have:
            continue
        e = dict(id=p["id"], date=p["date"], slot=p["slot"], image=f"posts/images/{p['id']}.jpg")
        if reel:
            e["video"] = f"posts/videos/{p['id']}.mp4"
            assert os.path.exists(os.path.join(G.ROOT, e["video"])), e["video"]
        e.update(caption=text(p), approved=True, posted_at=None, media_id=None)
        queue.append(e)
        n += 1
    with open(G.QUEUE, "w", encoding="utf-8") as f:
        json.dump(queue, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(n, "säsongsinlägg tillagda")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "preview":
        for p in P:
            render(p).save(os.path.join(sys.argv[2], p["id"] + ".jpg"), quality=90)
            print(p["id"], p.get("_bottom", ""))
    else:
        main()
