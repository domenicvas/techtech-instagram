"""Sparar antal gillningar och kommentarer per inlägg i posts/stats.json, så att veckopåfyllningen ser vad som funkar."""
import json, os
from post import ROOT, api, load_queue

if os.environ.get("IG_USER_ID") and os.environ.get("IG_ACCESS_TOKEN"):
    token = os.environ["IG_ACCESS_TOKEN"]
    ids = {str(p["media_id"]): p["id"] for p in load_queue() if p.get("media_id")}
    data = api("GET", f"{os.environ['IG_USER_ID']}/media", fields="id,like_count,comments_count", limit=60, access_token=token)
    out = {ids[m["id"]]: {"likes": m.get("like_count"), "comments": m.get("comments_count")} for m in data.get("data", []) if m["id"] in ids}
    with open(os.path.join(ROOT, "posts", "stats.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
