"""
Genererar inläggsbilder (1080x1350 JPEG) och posts/queue.json för Tech & Tech.
Kör:  python tools/generate_posts.py
Ändra texter i POSTS nedan och kör igen. Redan postade inlägg i queue.json behålls.
"""
import json
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(ROOT, "posts", "images")
QUEUE = os.path.join(ROOT, "posts", "queue.json")

W, H = 1080, 1350
PAD = 96
FONT_DIR = "/usr/share/fonts/opentype/inter/"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


THEMES = {
    # Klassiska (lugna)
    "light": dict(bg="#F4F1EA", ink="#111317", muted="#5B5F66", accent="#2F5BFF", chip_ink="#FFFFFF"),
    "dark": dict(bg="#0E1116", ink="#FFFFFF", muted="#A3A9B4", accent="#5B82FF", chip_ink="#FFFFFF"),
    "blue": dict(bg="#2F5BFF", ink="#FFFFFF", muted="#D6DFFF", accent="#FFFFFF", chip_ink="#2F5BFF"),
    # Roliga
    "coral": dict(bg="#FF6B5A", ink="#1B0E0B", muted="#5A2A22", accent="#FFFFFF", chip_ink="#FF6B5A"),
    "lime": dict(bg="#D7F75B", ink="#10140A", muted="#4A5A1E", accent="#10140A", chip_ink="#D7F75B"),
    "grape": dict(bg="#5B2EFF", ink="#FFFFFF", muted="#D8CCFF", accent="#FFD84D", chip_ink="#2A1380"),
    "bubblegum": dict(bg="#FF8FD1", ink="#2B0A1E", muted="#6E2A55", accent="#2B0A1E", chip_ink="#FF8FD1"),
    "mint": dict(bg="#7FF0C8", ink="#062A20", muted="#1F5E4A", accent="#062A20", chip_ink="#7FF0C8"),
    "sun": dict(bg="#FFD23F", ink="#1A1400", muted="#5C4A00", accent="#1A1400", chip_ink="#FFD23F"),
    "teal": dict(bg="#00A6A6", ink="#FFFFFF", muted="#CDF3F3", accent="#FFE66D", chip_ink="#00504F"),
    "cherry": dict(bg="#E63946", ink="#FFFFFF", muted="#FFD5D8", accent="#FFFFFF", chip_ink="#E63946"),
    "night": dict(bg="#1B1035", ink="#FFFFFF", muted="#B9A8E6", accent="#FF7AC6", chip_ink="#1B1035"),
    "peach": dict(bg="#FFD9C2", ink="#2A120A", muted="#7A4A36", accent="#FF5A36", chip_ink="#FFFFFF"),
    "sky": dict(bg="#9AD8FF", ink="#04243A", muted="#2E5D7D", accent="#04243A", chip_ink="#9AD8FF"),
    "orange": dict(bg="#FF7A1A", ink="#1A0A00", muted="#5E2A00", accent="#FFFFFF", chip_ink="#FF7A1A"),
}

# Färger per dag (4 inlägg/dag). Varierar varje dag – dag 3 är en lugnare "klassisk" dag.
# Byt gärna ordning/kombinationer varje ny vecka så att flödet inte upprepar sig.
DAY_THEMES = [
    ["coral", "night", "lime", "grape"],
    ["sun", "cherry", "mint", "night"],
    ["light", "dark", "blue", "dark"],
    ["bubblegum", "teal", "sun", "grape"],
    ["mint", "orange", "sky", "night"],
    ["peach", "grape", "lime", "cherry"],
    ["sky", "coral", "teal", "sun"],
]


def theme_for(i):
    day = DAY_THEMES[((i - 1) // 4) % len(DAY_THEMES)]
    return day[(i - 1) % 4]


# True = allt postas automatiskt. Sätt "approved": false på ett enskilt inlägg i queue.json för att stoppa just det.
AUTO_APPROVE = True

TAGS = "#hemsida #webbdesign #småföretag #företagare #göteborg #egenföretagare #webbyrå #techtech"
CTA = "👉 Beskriv din idé på techtech.se (länk i bio)"

# ---------------------------------------------------------------------------
# INNEHÅLL – 28 inlägg = 7 dagar x 4 inlägg
# ---------------------------------------------------------------------------
POSTS = [
    # Dag 1
    dict(kind="list", label="TIPS", title="3 tecken på att din hemsida kostar dig kunder",
         items=["Den laddar långsamt i mobilen", "Det syns inte direkt vad du gör", "Det är krångligt att kontakta dig"],
         caption="Känner du igen något av dessa? Då tappar du troligen besökare innan de ens hört av sig.\n\nSpara inlägget och kolla din egen sajt i kväll."),
    dict(kind="list", label="SÅ FUNKAR DET", title="Från idé till färdig hemsida i 4 steg", numbered=True,
         items=["Beskriv din idé i formuläret", "Vi går igenom mål och innehåll med dig", "Du får en betallänk", "Enklare sajter klara inom 48 h*"],
         note="*när text, bilder och material är klart",
         caption="Inget krångel, inga långa möten. Du beskriver vad du vill ha – vi bygger det."),
    dict(kind="offer", label="ERBJUDANDE", kicker="Premium hemsida", price="6 499 kr", sub="engångspris, exkl. moms",
         items=["Mobilanpassad design", "Kontaktformulär", "Domän & företagsmejl", "Publicering ingår"],
         caption="En komplett hemsida för ditt företag – till ett fast pris. Inga dolda kostnader, inga timdebiteringar."),
    # Dag 2
    dict(kind="statement", label="TANKE", title="Dina kunder googlar dig innan de ringer.", sub="Vad hittar de?",
         caption="Första intrycket sker ofta på din hemsida – inte i telefonen. Se till att det är ett bra intryck."),
    dict(kind="list", label="DET HÄR INGÅR", title="Allt du behöver för att synas", check=True,
         items=["Modern startsida", "Mobilanpassad design", "Kontaktformulär", "Domän (upp till 250 kr år 1)", "Grundläggande SEO-struktur", "Företagsmejl + publicering"],
         caption="Det här får du för 6 499 kr (exkl. moms). Plus enkel vägledning efter lansering."),
    dict(kind="statement", label="TECH & TECH", title="Ingen hemsida än? Vi bygger den åt dig.", sub="Beskriv din idé – vi gör resten.",
         caption="Du behöver inte kunna något om webb. Berätta vad ditt företag gör, så tar vi det därifrån."),
    # Dag 3
    dict(kind="list", label="TIPS", title="En bra startsida svarar på 3 frågor på 5 sekunder", numbered=True,
         items=["Vad gör du?", "För vem?", "Hur kontaktar man dig?"],
         caption="Om en besökare måste leta efter svaren går de vidare. Testa: visa din startsida för en vän i 5 sekunder och fråga vad du gör."),
    dict(kind="list", label="STILAR VI BYGGER", title="En hemsida för varje typ av företag", check=True,
         items=["Företagssida – bygg & hantverk", "Café & restaurang", "Salong & bokning", "E-handel", "Portfolio"],
         caption="Kika på exempelmallarna på techtech.se och se vilken stil som passar dig."),
    dict(kind="statement", label="FRÅGA & SVAR", title="Vad kostar det efteråt?", sub="Drift är valfritt: 249 kr/mån.\nHosting, teknisk förvaltning, mindre ändringar och support.",
         caption="Du väljer själv. Vill du slippa tänka på tekniken tar vi hand om den för 249 kr/mån (exkl. moms)."),
    # Dag 4
    dict(kind="statement", label="MYT", title="”En hemsida tar månader att bygga.”", sub="Enklare sajter levererar vi inom 48 timmar – när materialet är klart.",
         caption="Det som oftast tar tid är texter och bilder. Har du dem redo kan du vara live snabbare än du tror."),
    dict(kind="list", label="TIPS", title="Testa din hemsida i mobilen idag", check=True,
         items=["Går texten att läsa utan att zooma?", "Är knapparna lätta att trycka på?", "Laddar sidan snabbt på 4G?"],
         caption="Många av dina besökare kommer via mobilen. Om något av svaren blev nej – då vet du vad som behöver fixas."),
    dict(kind="statement", label="OM OSS", title="En riktig människa pratar med dig först.", sub="Innan vi bygger går vi igenom mål, innehåll och detaljer tillsammans.",
         caption="Ingen automatisk mall som spottas ut. Vi går igenom din idé innan något byggs."),
    # Dag 5
    dict(kind="list", label="TIPS", title="5 saker varje företagssida behöver", numbered=True,
         items=["En tydlig rubrik", "En synlig kontaktknapp", "Bilder på dig eller ditt jobb", "Område eller öppettider", "Länkar till sociala medier"],
         caption="Bocka av listan på din egen sajt. Saknas något?"),
    dict(kind="statement", label="FRÅGA & SVAR", title="Måste jag fixa domänen själv?", sub="Nej. Domän (upp till 250 kr) ingår första året – och vi sätter upp ditt företagsmejl.",
         caption="namn@dittforetag.se ser mer proffsigt ut än en gmail-adress. Det fixar vi."),
    dict(kind="statement", label="NYTT ÅR", title="Starta 2027 med en ny hemsida.", sub="6 499 kr – klart att visa upp för nya kunder.",
         caption="Nytt år, nya kunder. Gör det enkelt för dem att hitta dig från dag ett."),
    # Dag 6
    dict(kind="statement", label="TANKE", title="Instagram är inte din hemsida.", sub="Ett konto kan stängas eller tappa räckvidd. Din hemsida äger du.",
         caption="Sociala medier är grymt för att synas – men låt dem leda till en plats du själv kontrollerar."),
    dict(kind="list", label="SEO PÅ 30 SEK", title="Bli lättare att hitta på Google", check=True,
         items=["Ge varje sida en tydlig titel", "Skriv vad du gör + var, t.ex. ”frisör Göteborg”", "Håll sidorna snabba"],
         caption="Grundläggande SEO-struktur ingår när vi bygger din sajt."),
    dict(kind="statement", label="GÖTEBORG", title="Företagare i Göteborg?", sub="Vi finns här.\n070-510 27 47 · support@techtech.se",
         caption="Ring, mejla eller beskriv din idé direkt på techtech.se."),
    # Dag 7
    dict(kind="list", label="FÖRBERED", title="Det här behöver du innan vi börjar", check=True,
         items=["Logga", "Texter om ditt företag", "Bilder", "Kontaktuppgifter", "Önskad domän"],
         caption="Ju snabbare materialet är klart, desto snabbare är din sajt live. Spara inlägget som checklista."),
    dict(kind="list", label="TIPS", title="Kontaktformulär slår en mejladress", numbered=True,
         items=["Ett klick i stället för att öppna mejlen", "Du får rätt info direkt", "Fler hör faktiskt av sig"],
         caption="Gör det så enkelt som möjligt att bli din kund. Kontaktformulär ingår alltid hos oss."),
    dict(kind="offer", label="DIN TUR", kicker="Beskriv din idé.\nVi bygger den.", price="techtech.se", sub="Premium hemsidor från 6 499 kr exkl. moms",
         items=[], caption="Har du gått och tänkt på en ny hemsida? Det här är tecknet. Skicka in din idé idag."),
    # Extra inlägg (vecka 1 = 28 st vid 4/dag)
    dict(kind="statement", label="TANKE", title="Din hemsida jobbar medan du sover.", sub="Kontaktformuläret tar emot förfrågningar dygnet runt.",
         caption="Kunder letar på kvällar och helger också. Se till att de kan höra av sig då."),
    dict(kind="list", label="VANLIGA MISSTAG", title="3 misstag på småföretagares hemsidor", numbered=True,
         items=["Ingen tydlig kontaktknapp", "Gamla bilder och öppettider", "Ingen info om var du finns"],
         caption="Små saker som gör stor skillnad. Hur ser det ut på din sajt?"),
    dict(kind="statement", label="FRÅGA & SVAR", title="Hur snabbt kan jag vara live?", sub="Enklare sajter inom 48 timmar – när betalning och material är klart.",
         caption="Har du texter och bilder redo går det snabbt. Saknar du något hjälper vi dig att komma igång."),
    dict(kind="statement", label="TECH & TECH", title="Ett proffsigt intryck kostar mindre än du tror.", sub="Premium hemsida: 6 499 kr exkl. moms.",
         caption="Fast pris, modern design och allt det viktigaste ingår."),
    dict(kind="list", label="TIPS", title="Bilder som säljer", check=True,
         items=["Riktiga bilder på dig och ditt team", "Ditt jobb – gärna före och efter", "Ljusa, skarpa mobilbilder räcker långt"],
         caption="Du behöver ingen fotograf för att komma igång. Ärliga bilder bygger förtroende."),
    dict(kind="statement", label="FRÅGA & SVAR", title="Kan ni ändra saker efteråt?", sub="Ja. Med drift (249 kr/mån) ingår mindre ändringar och support.",
         caption="Nytt erbjudande, nya öppettider eller en ny bild? Skicka det till oss så fixar vi det."),
    dict(kind="offer", label="REDO?", kicker="Din nya hemsida\nkan vara live", price="inom 48 h", sub="enklare sajter, när materialet är klart",
         items=[], caption="Beskriv din idé idag – så kan du ha en ny hemsida innan veckan är slut."),
]


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------
def wrap(draw, text, fnt, max_w):
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(" "), ""
        for w in words:
            test = (cur + " " + w).strip()
            if draw.textlength(test, font=fnt) <= max_w:
                cur = test
            else:
                if cur:
                    lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def draw_lines(draw, lines, fnt, x, y, fill, lh):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def fit_title(draw, text, max_w, max_lines, start=104, min_size=64):
    size = start
    while size >= min_size:
        f = font("InterDisplay-ExtraBold.otf", size)
        lines = wrap(draw, text, f, max_w)
        if len(lines) <= max_lines:
            return f, lines, int(size * 1.08)
        size -= 4
    f = font("InterDisplay-ExtraBold.otf", min_size)
    return f, wrap(draw, text, f, max_w), int(min_size * 1.08)


def frame(draw, t, label, page):
    draw.text((PAD, PAD - 20), "TECH & TECH", font=font("Inter-Black.otf", 30), fill=t["ink"])
    lf = font("Inter-Bold.otf", 24)
    lw = draw.textlength(label, font=lf)
    draw.rounded_rectangle((W - PAD - lw - 44, PAD - 30, W - PAD, PAD + 22), radius=26, outline=t["ink"], width=3)
    draw.text((W - PAD - lw - 22, PAD - 18), label, font=lf, fill=t["ink"])
    ff = font("Inter-SemiBold.otf", 28)
    draw.text((PAD, H - PAD - 10), "techtech.se", font=ff, fill=t["ink"])
    hf = font("Inter-Medium.otf", 28)
    handle = "Länk i bio"
    draw.text((W - PAD - draw.textlength(handle, font=hf), H - PAD - 10), handle, font=hf, fill=t["muted"])
    draw.line((PAD, H - PAD - 40, W - PAD, H - PAD - 40), fill=t["muted"], width=2)


def render(p, theme_name, idx):
    t = THEMES[theme_name]
    img = Image.new("RGB", (W, H), t["bg"])
    d = ImageDraw.Draw(img)
    frame(d, t, p["label"], "")
    maxw = W - 2 * PAD
    top = 260

    if p["kind"] == "statement":
        tf, tl, tlh = fit_title(d, p["title"], maxw, 5, start=118)
        sf = font("Inter-Medium.otf", 40)
        sl = wrap(d, p["sub"], sf, maxw)
        block = len(tl) * tlh + 60 + len(sl) * 56
        y = max(top, (H - block) // 2 - 20)
        y = draw_lines(d, tl, tf, PAD, y, t["ink"], tlh)
        d.rectangle((PAD, y + 22, PAD + 120, y + 30), fill=t["accent"])
        draw_lines(d, sl, sf, PAD, y + 60, t["muted"], 56)

    elif p["kind"] == "list":
        tf, tl, tlh = fit_title(d, p["title"], maxw, 4, start=96)
        y = draw_lines(d, tl, tf, PAD, top, t["ink"], tlh) + 56
        itf = font("Inter-SemiBold.otf", 48)
        n = len(p["items"])
        gap = 150 if n <= 3 else (128 if n == 4 else 104)
        for i, it in enumerate(p["items"], 1):
            cx, cy = PAD + 32, y + 30
            d.ellipse((cx - 32, cy - 32, cx + 32, cy + 32), fill=t["accent"])
            mark = str(i) if p.get("numbered") else "✓"
            mf = font("Inter-Bold.otf", 30) if p.get("numbered") else font("Inter-Bold.otf", 30)
            if mark == "✓":
                d.line((cx - 13, cy + 1, cx - 3, cy + 11, cx + 14, cy - 10), fill=t["chip_ink"], width=6, joint="curve")
            else:
                mw = d.textlength(mark, font=mf)
                d.text((cx - mw / 2, cy - 19), mark, font=mf, fill=t["chip_ink"])
            lines = wrap(d, it, itf, maxw - 104)
            draw_lines(d, lines, itf, PAD + 100, y, t["ink"], 60)
            y += gap + (len(lines) - 1) * 60
        if p.get("note"):
            d.text((PAD, y + 10), p["note"], font=font("Inter-Medium.otf", 28), fill=t["muted"])

    elif p["kind"] == "offer":
        kf = font("InterDisplay-Bold.otf", 60)
        y = draw_lines(d, wrap(d, p["kicker"], kf, maxw), kf, PAD, top, t["ink"], 70) + 20
        pf = font("InterDisplay-Black.otf", 150 if len(p["price"]) < 10 else 128)
        d.text((PAD, y), p["price"], font=pf, fill=t["ink"])
        y += 175
        d.text((PAD, y), p["sub"], font=font("Inter-Medium.otf", 36), fill=t["muted"])
        y += 100
        itf = font("Inter-SemiBold.otf", 48)
        for it in p["items"]:
            d.line((PAD, y + 28, PAD + 14, y + 42, PAD + 42, y + 12), fill=t["accent"], width=8, joint="curve")
            d.text((PAD + 72, y), it, font=itf, fill=t["ink"])
            y += 96

    return img


def main():
    os.makedirs(IMG_DIR, exist_ok=True)
    old = {}
    if os.path.exists(QUEUE):
        with open(QUEUE, encoding="utf-8") as f:
            old = {p["id"]: p for p in json.load(f)}

    queue = []
    for i, p in enumerate(POSTS, 1):
        pid = f"v1-{i:02d}"
        theme = theme_for(i)
        img = render(p, theme, i)
        fname = f"{pid}.jpg"
        img.save(os.path.join(IMG_DIR, fname), "JPEG", quality=92)
        caption = f"{p['caption']}\n\n{CTA}\n\n{TAGS}"
        prev = old.get(pid, {})
        queue.append(dict(
            id=pid,
            day=(i - 1) // 4 + 1,
            slot=["08:00", "12:00", "16:00", "20:00"][(i - 1) % 4],
            image=f"posts/images/{fname}",
            caption=caption,
            approved=prev.get("approved", AUTO_APPROVE),
            posted_at=prev.get("posted_at"),
            media_id=prev.get("media_id"),
        ))
    with open(QUEUE, "w", encoding="utf-8") as f:
        json.dump(queue, f, ensure_ascii=False, indent=2)
    print(f"{len(queue)} inlägg genererade -> {QUEUE}")


if __name__ == "__main__":
    main()
