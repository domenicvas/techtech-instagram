"""
Förnyar en långlivad Instagram-åtkomstnyckel (gäller ~60 dagar, måste vara minst 24 h gammal).
Kör lokalt:  IG_ACCESS_TOKEN=din_nyckel python scripts/refresh_token.py
Kopiera sedan den nya nyckeln till GitHub-secreten IG_ACCESS_TOKEN.
"""
import os
import sys

import requests

token = os.environ.get("IG_ACCESS_TOKEN")
if not token:
    sys.exit("Sätt IG_ACCESS_TOKEN först.")

r = requests.get("https://graph.instagram.com/refresh_access_token",
                 params={"grant_type": "ig_refresh_token", "access_token": token}, timeout=30)
data = r.json()
if "access_token" not in data:
    sys.exit(f"Misslyckades: {data}")
days = int(data.get("expires_in", 0)) // 86400
print(f"Ny nyckel (gäller ca {days} dagar):\n{data['access_token']}")
