import json
import re
import requests
from bs4 import BeautifulSoup

BASE = "http://www.worldpowerliftingchina.com/themanagementteam/affiliatesclubs/"
ids = [36, 71, 64, 63, 62, 61, 51, 50, 49, 48]
out = []
for cid in ids:
    r = requests.get(BASE + str(cid), timeout=30)
    r.encoding = "utf-8"
    s = BeautifulSoup(r.text, "html.parser")
    title = s.title.get_text(strip=True) if s.title else ""
    body = s.get_text("\n", strip=True)
    # The address/wechat typically sit after the intro and before images.
    # Keep the page text for manual review plus image URLs.
    imgs = [u for u in (img.get("src") for img in s.find_all("img")) if u and "YMSystem/upload" in u]
    out.append({"id": cid, "title": title, "imgs": imgs, "text": body[:6000]})

with open(".tmp/wpchina-clubs.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("clubs", len(out))
for c in out:
    print(c["id"], c["title"], c["imgs"][:2])
