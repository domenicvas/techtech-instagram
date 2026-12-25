"""
Publicerar NÄSTA godkända inlägg i posts/queue.json till Instagram.
Inlägg med "date": "ÅÅÅÅ-MM-DD" postas bara den dagen (högtider/säsong), se next_post().

Använder Instagram API med Instagram-inloggning (graph.instagram.com),
som kräver ett Business- eller Creator-konto men ingen Facebook-sida.

Miljövariabler (läggs som GitHub Secrets):
  IG_USER_ID        – ditt Instagram-användar-ID från Meta-appen
  IG_ACCESS_TOKEN   – långlivad åtkomstnyckel (gäller ~60 dagar)
Valfria:
  IMAGE_BASE_URL    – publik bas-URL för bilderna. Standard: raw.githubusercontent.com för repot
  GRAPH_HOST        – standard https://graph.instagram.com (sätt https://graph.facebook.com
                      om du använder Facebook-inloggning i stället)
  GRAPH_VERSION     – standard v25.0
  DRY_RUN=1         – visar vad som skulle postas utan att posta
"""
import json
import os
import sys
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(ROOT, "posts", "queue.json")

_TOKEN = os.environ.get("IG_ACCESS_TOKEN", "")
# Instagram-inloggningsnycklar börjar med "IG", Facebook/Unified-nycklar ("EAA...") går via graph.facebook.com
_DEFAULT_HOST = "https://graph.instagram.com" if _TOKEN.startswith("IG") else "https://graph.facebook.com"
GRAPH_HOST = (os.environ.get("GRAPH_HOST") or _DEFAULT_HOST).rstrip("/")
GRAPH_VERSION = os.environ.get("GRAPH_VERSION", "v25.0")
API = f"{GRAPH_HOST}/{GRAPH_VERSION}"
DRY_RUN = os.environ.get("DRY_RUN", "").lower() in ("1", "true", "yes")


def image_base_url():
    base = os.environ.get("IMAGE_BASE_URL")
    if base:
        return base.rstrip("/")
    repo = os.environ.get("GITHUB_REPOSITORY")
    branch = os.environ.get("GITHUB_REF_NAME", "main")
    if not repo:
        sys.exit("Sätt IMAGE_BASE_URL (eller kör i GitHub Actions).")
    return f"https://raw.githubusercontent.com/{repo}/{branch}"


def load_queue():
    with open(QUEUE, encoding="utf-8") as f:
        return json.load(f)


def save_queue(queue):
    with open(QUEUE, "w", encoding="utf-8") as f:
        json.dump(queue, f, ensure_ascii=False, indent=2)
        f.write("\n")


def next_post(queue, now=None):
    """Väljer nästa inlägg (svensk tid).

    Inlägg MED "date" (högtider, säsong) postas bara just den dagen, från sin "slot" och framåt.
    Har dagen passerat hoppas de över, så att inget julinlägg dyker upp i januari.
    Finns inget daterat inlägg för stunden tas nästa vanliga inlägg UTAN "date", i köordning.
    """
    now = now or datetime.now(ZoneInfo("Europe/Stockholm"))
    today, clock = now.strftime("%Y-%m-%d"), now.strftime("%H:%M")
    ready = [p for p in queue if p.get("approved") and not p.get("posted_at")]
    due = [p for p in ready if p.get("date") == today and p.get("slot", "00:00") <= clock]
    if due:
        return max(due, key=lambda p: p.get("slot", "00:00"))  # senaste passerade tiden först
    return next((p for p in ready if not p.get("date")), None)


def api(method, path, **params):
    r = requests.request(method, f"{API}/{path}", params=params, timeout=60)
    data = r.json() if r.content else {}
    if r.status_code >= 400 or "error" in data:
        sys.exit(f"API-fel ({r.status_code}) på {path}: {json.dumps(data, ensure_ascii=False)}")
    return data


def wait_ready(cid, token, what, tries=30):
    """Väntar tills Instagram har hämtat och bearbetat mediet."""
    for _ in range(tries):
        status = api("GET", cid, fields="status_code", access_token=token).get("status_code")
        if status == "FINISHED":
            return
        if status in ("ERROR", "EXPIRED"):
            sys.exit(f"Containern misslyckades: {status} (kolla att {what} är publik och har rätt format)")
        time.sleep(5)
    sys.exit(f"Timeout: Instagram blev inte klar med {what}.")


def publish(post):
    user_id = os.environ["IG_USER_ID"]
    token = os.environ["IG_ACCESS_TOKEN"]
    if post.get("images"):  # karusell: 2–10 bilder som sveps
        media_url = f"{image_base_url()}/{post['images'][0]}"
        children = []
        for path in post["images"]:
            c = api("POST", f"{user_id}/media", image_url=f"{image_base_url()}/{path}",
                    is_carousel_item="true", access_token=token)["id"]
            wait_ready(c, token, path)
            children.append(c)
        container = api("POST", f"{user_id}/media", media_type="CAROUSEL", children=",".join(children),
                        caption=post["caption"], access_token=token)
        tries = 30
    elif post.get("video"):
        media_url = f"{image_base_url()}/{post['video']}"
        container = api("POST", f"{user_id}/media", media_type="REELS", video_url=media_url,
                        share_to_feed="true", caption=post["caption"], access_token=token)
        tries = 72  # video tar längre tid (upp till 6 min)
    else:
        media_url = f"{image_base_url()}/{post['image']}"
        container = api("POST", f"{user_id}/media", image_url=media_url,
                        caption=post["caption"], access_token=token)
        tries = 30
    cid = container["id"]

    # 2. Vänta tills Instagram har hämtat och bearbetat mediet
    wait_ready(cid, token, media_url, tries)

    # 3. Publicera
    result = api("POST", f"{user_id}/media_publish", creation_id=cid, access_token=token)
    return result["id"]


def main():
    queue = load_queue()
    post = next_post(queue)
    if not post:
        waiting = sum(1 for p in queue if not p.get("posted_at"))
        print(f"Inget godkänt inlägg i kön. ({waiting} opostade väntar på godkännande.)")
        return

    print(f"Nästa inlägg: {post['id']} ({post.get('video') or post['image']})")
    if DRY_RUN:
        print("DRY_RUN – postar inte. Bild-URL skulle bli:",
              f"{image_base_url()}/{post.get('video') or post['image']}" if (os.environ.get("IMAGE_BASE_URL") or os.environ.get("GITHUB_REPOSITORY")) else "(okänd lokalt)")
        print("Bildtext:\n" + post["caption"])
        return

    if not os.environ.get("IG_USER_ID") or not os.environ.get("IG_ACCESS_TOKEN"):
        print("IG_USER_ID/IG_ACCESS_TOKEN saknas ännu – hoppar över (lägg in dem under Settings → Secrets).")
        return

    media_id = publish(post)
    post["posted_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    post["media_id"] = media_id
    save_queue(queue)
    print(f"Publicerat! media_id={media_id}")


if __name__ == "__main__":
    main()
