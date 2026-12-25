"""Lägger veckans inlägg (v…/vecka.json) sist i posts/queue.json. Går att köra flera gånger.
Kör: python tools/studio/add_week.py v2026-53 [--pausa-fran 2026-12-26]
--pausa-fran stoppar gamla opostade inlägg: alla utan datum och alla daterade från den dagen."""
import json, os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); Q = f"{R}/posts/queue.json"
week = sys.argv[1]; q = json.load(open(Q, encoding="utf-8"))
new = json.load(open(f"{R}/tools/studio/{week}/vecka.json", encoding="utf-8")); ids = {p["id"] for p in q}
if "--pausa-fran" in sys.argv:
    d = sys.argv[sys.argv.index("--pausa-fran") + 1]
    for p in q:
        if not p["posted_at"] and not p["id"].startswith(week) and p.get("date", "9999") >= d: p["approved"] = False
for n in new:
    name = n["name"]; pid = f"{week}-{name}"; kind = name[0]
    if pid in ids: continue
    e = {"id": pid, "date": n["date"], "slot": n["slot"], "image": f"posts/images/{pid}" + (".jpg" if kind == "r" else "-1.jpg")}
    if kind == "k":
        e["images"] = []
        while os.path.exists(f"{R}/posts/images/{pid}-{len(e['images'])+1}.jpg"): e["images"].append(f"posts/images/{pid}-{len(e['images'])+1}.jpg")
        assert 2 <= len(e["images"]) <= 10, pid
    if kind == "r": e["video"] = f"posts/videos/{pid}.mp4"
    for f in [e["image"], e.get("video")]: assert not f or os.path.exists(f"{R}/{f}"), f
    q.append({**e, "caption": n["caption"], "approved": True, "posted_at": None, "media_id": None}); print("+", pid, n["date"], n["slot"])
with open(Q, "w", encoding="utf-8") as f: json.dump(q, f, ensure_ascii=False, indent=2); f.write("\n")
