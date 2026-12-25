# Tech & Tech – automatisk Instagram-postning (4 inlägg/dag)

## REGEL: texten ska gå att förstå direkt (Domenic, 24 december 2026)
Gäller ALLA inlägg, även humor och högtider. En ny besökare ska förstå bilden och bildtexten på några sekunder, utan förklaring.
- Säg rakt ut vad det handlar om. Handlar det om en hemsida ska ordet "hemsida" stå i bilden.
- Inga ordlekar, interna skämt eller halva meningar som kräver att man redan fattat poängen (exempel på fel: "Där fick vi storstryk", "Vi behöver 48 timmar").
- Bildtextens första mening ska gå att förstå utan bilden, och bilden utan bildtexten.
- Villkor skrivs i klartext, till exempel "Gäller enklare hemsidor, när vi har fått dina texter och bilder".
- Läs varje inlägg som en främling innan det läggs i kön. Kan det missförstås: skriv om eller ta bort det.

Ett schema i GitHub Actions kör `scripts/post.py` kl. **08, 12, 16 och 20** (svensk vintertid).
Varje körning publicerar **nästa** inlägg i `posts/queue.json`. Allt är förgodkänt.
Vill du stoppa ett enskilt inlägg: ändra dess `"approved": true` till `false`.

```
posts/queue.json        ← kön: bild, bildtext, approved, posted_at
posts/images/*.jpg      ← färdiga bilder (1080x1350, JPEG)
scripts/post.py         ← publicerar via Instagrams API
scripts/refresh_token.py← förnyar åtkomstnyckeln (var ~50:e dag)
tools/generate_posts.py ← skapar bilder + kö från texterna
.github/workflows/post.yml ← schemat
```

---

## Steg 1 – Gör Instagram-kontot professionellt (2 min)
I Instagram-appen: **Inställningar → Kontotyp och verktyg → Byt till professionellt konto → Företag**.
Ingen Facebook-sida behövs med den här lösningen.

## Steg 2 – Skapa en Meta-app och hämta nyckel (ca 15 min)
1. Gå till **developers.facebook.com** → *Mina appar* → *Skapa app*.
2. Välj användningsfallet för att hantera meddelanden och innehåll på **Instagram** (Instagram API).
3. Under **API-konfiguration med Instagram-inloggning**: lägg till ditt Tech & Tech-konto
   (du kan behöva lägga in kontot som *Instagram-testare* under Appens roller och godkänna inbjudan i Instagram).
4. Klicka **Generera token** för kontot. Kopiera:
   - **åtkomstnyckeln** (access token) → blir `IG_ACCESS_TOKEN`
   - **Instagram-användar-ID** (siffrorna som visas vid kontot) → blir `IG_USER_ID`
5. Se till att behörigheten `instagram_business_content_publish` är med.

Appen kan stå kvar i utvecklingsläge – du postar till ditt eget konto, så ingen app-granskning från Meta behövs.

## Steg 3 – Lägg upp repot på GitHub
1. Skapa ett nytt **publikt** repo, t.ex. `techtech-instagram`.
   (Publikt för att Instagram ska kunna hämta bilderna. Inläggen blir ju ändå publika.
   Nycklarna ligger säkert i Secrets och syns aldrig.)
2. Ladda upp alla filer i den här mappen (dra och släpp på GitHub fungerar, inklusive mappen `.github`).

## Steg 4 – Lägg in nycklarna
Repo → **Settings → Secrets and variables → Actions → New repository secret**:
- `IG_USER_ID`
- `IG_ACCESS_TOKEN`

## Steg 5 – Testa
Repo → **Actions → Posta på Instagram → Run workflow** (dry_run = `true`).
Loggen visar vilket inlägg som skulle postas. Kör sedan igen med `false` för en riktig första post.

## Steg 6 – Klart
Inget mer att göra. Schemat tar inläggen i ordning, fyra per dag (28 inlägg = 7 dagar).
För att pausa allt: Actions → Posta på Instagram → "..." → Disable workflow.

---

## Bra att veta
- **Nyckeln går ut efter ca 60 dagar.** Förnya den runt dag 50: `IG_ACCESS_TOKEN=... python scripts/refresh_token.py`
  och klistra in den nya i Secrets. Om postningen slutar fungera är det oftast detta. Felet syns i Actions-loggen.
- **Sommartid:** GitHub kör i UTC, så tiderna blir en timme senare på sommaren. Se kommentaren i `post.yml`.
- GitHub kan fördröja schemalagda körningar med några minuter, ibland mer. Det är normalt.
- **Nya inlägg:** ändra texterna i `tools/generate_posts.py` och kör `python tools/generate_posts.py`
  (kräver `pip install pillow` och typsnittet Inter). Eller be Claude göra nästa vecka.
- Om kön tar slut gör skriptet ingenting och skriver bara ut att inget godkänt inlägg finns.

---

## Högtider och säsong
- Ett inlägg med `"date": "ÅÅÅÅ-MM-DD"` i `posts/queue.json` postas **bara den dagen**, tidigast vid sin `slot` (svensk tid), och går före de vanliga inläggen. Har dagen passerat hoppas det över.
- Inlägg utan `date` fyller resten av tiderna i köordning.
- Skapa nya: lägg till poster i `P` i `tools/season_posts.py` (illustrationer i `tools/season_art.py`) och kör `python tools/season_posts.py`. Kräver `pip install pillow cairocffi`.
- Säsongsreels: `python tools/reel/make_reel_season.py <namn>`.

---

## Nya formatet: studion (från 26 december 2026)
Mål: inlägg som folk stannar vid, sparar och skickar vidare. Spel, igenkänning, humor och riktiga tips först, sälj sist.
- `tools/studio/vÅÅÅÅ-VV/` innehåller en vecka: `k-*.html` karuseller, `b-*.html` bilder, `r-*.html` reels och `vecka.json` med datum, tid och bildtext.
- `python tools/studio/render_slides.py v2026-53` gör bilder. `python tools/studio/render_reel.py v2026-53` gör reels med eget beat.
- `python tools/studio/add_week.py v2026-53` lägger veckan i kön. `--pausa-fran DATUM` stoppar gamla opostade inlägg.
- Karuseller i kön har `"images": [...]` (2–10 bilder). `posts/stats.json` samlar gillningar och kommentarer.
- Techfilmer (`r-tech-*.html`): mörkt rum, skärm och 3D. Föremålen ritas i `tools/studio/tech/obj.html` och renderas med `python tools/studio/tech/obj.py ror tak korv` (kräver `npm i three` i /tmp/npm). Kör det före `render_reel.py`.
