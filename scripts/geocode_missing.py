import json, time, random, requests
from pathlib import Path

queries = {
    "xichang": ["西昌市建昌东路尤家屯村四组", "西昌 一号铁馆", "西昌 建昌东路 安置小区"],
    "shaoxing": ["绍兴市越城区解放南路1361号铭康大厦", "绍兴 铭康大厦"],
    "tianjin": ["天津市河北区江都路1号金鸡鸣园", "天津 金鸡鸣园"],
    "urumqi": ["乌鲁木齐市新市区博雅文轩小区G17号楼", "乌鲁木齐 博雅文轩"],
    "nanchang": ["南昌市青山湖区洪都中大道鸿雁电子市场", "南昌 鸿雁电子市场"],
}

s = requests.Session()
s.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125 Safari/537.36",
    "Referer": "https://map.baidu.com/",
    "Accept": "application/json, text/plain, */*",
})
s.get("https://map.baidu.com/", timeout=30)
out = {}
for key, qs in queries.items():
    out[key] = []
    for q in qs:
        time.sleep(5)
        try:
            r = s.get("https://map.baidu.com/", params={
                "qt": "s", "wd": q, "ie": "utf-8", "pn": 0, "rn": 6, "l": 12,
            }, timeout=40)
            if r.status_code != 200:
                print(key, q, "status", r.status_code)
                time.sleep(12)
                continue
            try:
                data = r.json()
            except Exception:
                print(key, q, "not json", r.text[:80].replace("\n", " "))
                time.sleep(12)
                continue
            content = data.get("content") or []
            if isinstance(content, dict):
                content = [content]
            for item in content[:6]:
                if isinstance(item, dict):
                    out[key].append({
                        "q": q,
                        "name": item.get("name"),
                        "addr": item.get("addr"),
                        "geo": item.get("geo"),
                        "uid": item.get("uid"),
                        "city": item.get("city"),
                    })
            print(key, q, "->", len(content))
        except Exception as e:
            print(key, q, "ERR", e)
            time.sleep(12)
    time.sleep(6)

Path(".tmp/baidu-missing.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
for k, arr in out.items():
    print("\n##", k)
    for x in arr[:8]:
        print(" ", x["name"], "|", x["addr"], "|", x["geo"])
