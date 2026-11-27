import json
import time
import re
import requests

VENUES = [
    ("sh-chuxin", "上海初心馆", "上海市浦东新区民雨路356号", "289"),
    ("sh-baolizi", "宝力姿健身", "上海市杨浦区国霞路299号", "289"),
    ("jx-lixing", "嘉兴砺行综合力量训练中心", "浙江省嘉兴市南湖区万朵城12-103", "296"),
    ("jz-tansu", "锦州碳素健身", "辽宁省锦州市凌河区吉庆里将军苑6-46号", "199"),
    ("xc-yihao", "西昌一号铁馆", "四川省凉山州西昌市建昌东路尤家屯村四组城中安置小区15栋3楼", "107"),
    ("nt-etc", "南通ETC综合训练中心", "江苏省南通市崇川区五一路苏建花园城商业步行街9号楼01室", "217"),
    ("cd-jingang", "成都金刚馆", "四川省成都市高新区锦晖西一街99号布鲁明顿广场1栋1单元负1楼104", "75"),
    ("sx-gymfun", "GYMFUN力量举", "浙江省绍兴市越城区解放南路1361号铭康大厦3楼", "303"),
    ("cz-guaiguai", "怪怪力量", "江苏省常州市武进区湖塘镇新时代家俱广场1号楼A101四楼D25", "218"),
    ("tj-youyang", "天津佑扬健身", "天津市河北区江都路1号金鸡鸣园4号楼2层2-10号", "332"),
    ("xj-smt", "乌鲁木齐思迈泰健身", "新疆乌鲁木齐市新市区博雅文轩小区G17号楼负一层", "293"),
    ("hf-1est", "合肥1%est健身", "安徽省合肥市庐阳区北一环与肥西路交口金龙国际B座4楼", "127"),
    ("cq-zoe", "重庆Zoe训练馆", "重庆市大学城龙湖U城9组团2栋3楼", "132"),
    ("nc-binchen", "南昌斌辰力量举", "江西省南昌市青山湖区洪都中大道鸿雁电子市场H区H栋", "236"),
]

s = requests.Session()
s.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36",
    "Referer": "https://map.baidu.com/",
})
try:
    s.get("https://map.baidu.com/", timeout=30)
except Exception:
    pass

out = []
for vid, name, address, city in VENUES:
    keyword = f"{name} {address}"
    rows = []
    for attempt in range(3):
        try:
            r = s.get("https://map.baidu.com/", params={
                "qt": "s", "wd": keyword, "c": city, "ie": "utf-8", "pn": 0, "rn": 8, "l": "12"
            }, timeout=40)
            if r.status_code != 200 or not r.content:
                print("HTTP", vid, r.status_code, len(r.content))
                time.sleep(5)
                continue
            d = r.json()
            content = d.get("content") if isinstance(d, dict) else None
            if not isinstance(content, list):
                print("NO_CONTENT", vid, str(d)[:150])
                time.sleep(5)
                continue
            for it in content:
                if not isinstance(it, dict):
                    continue
                rows.append({k: it.get(k) for k in ("name", "addr", "geo", "uid", "city_name", "area_name")})
            break
        except Exception as exc:
            print("ERR", vid, attempt, exc)
            time.sleep(5)
    out.append({"id": vid, "name": name, "address": address, "candidates": rows})
    print("---", vid, name)
    for row in rows[:3]:
        print(row["name"], "|", row["addr"], "|", row["geo"])
    time.sleep(3)

with open(".tmp/baidu-venues.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("saved", len(out))
