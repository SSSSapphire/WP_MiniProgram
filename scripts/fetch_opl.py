import json
import re
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

BASE = "https://www.openpowerlifting.org"
OUT = Path(".tmp/opl")
OUT.mkdir(parents=True, exist_ok=True)
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) WPChinaApp/1.0"})


def get(url, tries=3):
    for i in range(tries):
        try:
            r = S.get(url, timeout=45)
            if r.status_code == 200:
                return r.text
            print("HTTP", r.status_code, url)
        except Exception as exc:
            print("ERR", exc, url)
        time.sleep(1 + i)
    return None


def parse_meet(html, url):
    s = BeautifulSoup(html, "html.parser")
    h1 = s.find("h1")
    title = h1.get_text(" ", strip=True) if h1 else ""
    meta = ""
    for p in s.find_all("p"):
        tx = p.get_text(" ", strip=True)
        if re.search(r"\d{4}-\d{2}-\d{2}, China-", tx):
            meta = tx
            break
    m = re.search(r"(\d{4}-\d{2}-\d{2}), China-([A-Z]+), (.*)", meta)
    date, province, city = (m.group(1), m.group(2), m.group(3).strip()) if m else ("", "", "")
    name = re.sub(r"^\d{4} WP-China\s*", "", title).strip()

    rows = []
    table = s.find("table")
    if table:
        for tr in table.find_all("tr")[1:]:
            cells = [td.get_text(" ", strip=True) for td in tr.find_all(["td", "th"])]
            if len(cells) < 21:
                continue
            def num(x):
                try:
                    return float(x)
                except Exception:
                    return None
            attempts = cells[7:19]
            best = []
            for i in range(0, 12, 4):
                vals = [num(v) for v in attempts[i:i+4]]
                vals = [v for v in vals if v is not None and v > 0]
                best.append(max(vals) if vals else None)
            total = num(cells[19])
            if total is None and all(v is not None for v in best):
                total = sum(best)
            rows.append({
                "rank": int(cells[0]) if cells[0].isdigit() else None,
                "name": cells[1],
                "sex": cells[2],
                "age": cells[3],
                "equip": cells[4],
                "class": cells[5],
                "bodyweight": num(cells[6]),
                "squat": best[0],
                "bench": best[1],
                "deadlift": best[2],
                "total": total,
                "wilks2020": num(cells[20]),
            })
    return {"url": url, "title": title, "name": name, "date": date, "province": province, "city": city, "results": rows}


index_html = get(BASE + "/mlist/wp-china")
soup = BeautifulSoup(index_html, "html.parser")
meets = []
for a in soup.select("a[href^='/m/wp-china/']"):
    href = a.get("href")
    if not href or href in [m["url"] for m in meets]:
        continue
    tr = a.find_parent("tr")
    cells = [td.get_text(" ", strip=True) for td in tr.find_all("td")] if tr else []
    meets.append({"url": BASE + href, "date": cells[1] if len(cells) > 1 else "", "location": cells[2] if len(cells) > 2 else "", "name": a.get_text(" ", strip=True), "lifters": cells[4] if len(cells) > 4 else ""})
print("meets", len(meets))
with open(OUT / "index.json", "w", encoding="utf-8") as f:
    json.dump(meets, f, ensure_ascii=False, indent=2)

all_meets = []
for i, m in enumerate(meets, 1):
    cache = OUT / (m["url"].rsplit("/", 1)[-1] + ".json")
    if cache.exists():
        data = json.loads(cache.read_text(encoding="utf-8"))
    else:
        html = get(m["url"])
        if not html:
            continue
        data = parse_meet(html, m["url"])
        cache.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        time.sleep(0.15)
    data.update({k: m[k] for k in ("date", "location", "name", "lifters") if not data.get(k)})
    all_meets.append(data)
    print(i, data["date"], data["province"], data["name"], len(data["results"]))

# WP "China Strength Summit" is a WP federation event in China, not listed under
# WP-China. Include it in the ranking dataset while leaving the 2026 WP-China
# event calendar unchanged.
EXTRA_MEETS = [
    {"url": BASE + "/m/wp/2601", "series": "WP China Strength Summit", "name": "China Strength Summit", "date": "2026-06-28", "location": "China-SH"},
    {"url": BASE + "/m/wp/2504", "series": "WP China Strength Summit", "name": "China Strength Summit", "date": "2025-06-29", "location": "China-SH"},
    # WP Asia Pacific Open is a WP federation meet in Shanghai, not part of the
    # WP-China series. Include all published editions in the ranking dataset.
    {"url": BASE + "/m/wp/1801", "series": "WP Asia Pacific Open", "name": "WP Asia Pacific Open", "date": "2018-08-16", "location": "China-SH", "city": "上海", "province": "SH"},
    {"url": BASE + "/m/wp/1904", "series": "WP Asia Pacific Open", "name": "WP Asia Pacific Open", "date": "2019-08-22", "location": "China-SH", "city": "上海", "province": "SH"},
    {"url": BASE + "/m/wp/2101", "series": "WP Asia Pacific Open", "name": "WP Asia Pacific Open", "date": "2021-03-21", "location": "China-SH", "city": "上海", "province": "SH"},
]
for i, m in enumerate(EXTRA_MEETS, 1):
    cache = OUT / ("wp-" + m["url"].rsplit("/", 1)[-1] + ".json")
    if cache.exists():
        data = json.loads(cache.read_text(encoding="utf-8"))
    else:
        html = get(m["url"])
        if not html:
            continue
        data = parse_meet(html, m["url"])
        cache.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        time.sleep(0.15)
    data["name"] = m["name"]
    data["series"] = m["series"]
    data["federation"] = "WP"
    data["date"] = m["date"]
    data["location"] = m["location"]
    for key in ("city", "province"):
        if m.get(key):
            data[key] = m[key]
    all_meets.append(data)
    print("EXTRA", i, data["date"], data["province"], data["name"], len(data["results"]))

with open(OUT / "all.json", "w", encoding="utf-8") as f:
    json.dump(all_meets, f, ensure_ascii=False, indent=2)
print("total results", sum(len(m["results"]) for m in all_meets))
