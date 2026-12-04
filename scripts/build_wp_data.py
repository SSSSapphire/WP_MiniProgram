"""Build the real 2026 WP China venue/event and all-time ranking data.

Sources:
  .tmp/opl/all.json        OpenPowerlifting WP-China scrape (110 meets)
                           + WP China Strength Summit 2025/2026 (2 meets)
  WP-RULES-1-JAN-2026-PDF  RuleBook 3.3/3.4 classes and age groups
  WP China affiliate pages + Baidu POI coordinates (GCJ-02)
"""
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".vendor"))
from pypinyin import lazy_pinyin  # noqa: E402

DATA = ROOT / "miniprogram" / "data"
OPL = json.loads((ROOT / ".tmp" / "opl" / "all.json").read_text(encoding="utf-8"))

CLASSES = {
    "men": [
        {"key": "62", "label": "62 KG", "max": 62.0},
        {"key": "69", "label": "69 KG", "max": 69.0},
        {"key": "77", "label": "77 KG", "max": 77.0},
        {"key": "85", "label": "85 KG", "max": 85.0},
        {"key": "94", "label": "94 KG", "max": 94.0},
        {"key": "105", "label": "105 KG", "max": 105.0},
        {"key": "120", "label": "120 KG", "max": 120.0},
        {"key": "120+", "label": "120+ KG", "max": 999.0},
    ],
    "women": [
        {"key": "48", "label": "48 KG", "max": 48.0},
        {"key": "53", "label": "53 KG", "max": 53.0},
        {"key": "58", "label": "58 KG", "max": 58.0},
        {"key": "64", "label": "64 KG", "max": 64.0},
        {"key": "72", "label": "72 KG", "max": 72.0},
        {"key": "84", "label": "84 KG", "max": 84.0},
        {"key": "100", "label": "100 KG", "max": 100.0},
        {"key": "100+", "label": "100+ KG", "max": 999.0},
    ],
}

VENUES = [
    {
        "id": "jiaxing-lixing", "name": "嘉兴砺行", "en": "LIXING STRENGTH",
        "city": "嘉兴", "province": "浙江", "district": "南湖区",
        "address": "浙江省嘉兴市南湖区万兴路万朵城 12-103",
        "lat": 30.717555, "lng": 120.778508,
        "tag": "2026 承办场馆", "club": "WP CHINA 认证场馆",
        "intro": [
            "嘉兴砺行的综合力量训练空间，位于南湖区万兴路万朵城。2026 年 9 月，WP 中国 2026 赛季收官站嘉兴砺行力量举赛在这里举行。",
            "场馆以力量举训练与赛事承办为核心，是浙北地区 WP 认证赛事的重要站点。",
        ],
        "wechat": "", "meets": [],
    },
    {
        "id": "jinzhou-carbon", "name": "锦州碳素", "en": "CARBON STRENGTH",
        "city": "锦州", "province": "辽宁", "district": "凌河区",
        "address": "辽宁省锦州市凌河区吉庆里将军苑 6-46 号",
        "lat": 41.118055, "lng": 121.141949,
        "tag": "2026 承办场馆", "club": "WP CHINA 认证场馆",
        "intro": [
            "碳素健身位于锦州市凌河区吉庆里将军苑，是辽西地区的力量举训练与赛事场馆。2026 年 4 月与 9 月，锦州首届力量举赛、锦州碳素健身力量举赛先后在这里举行。",
            "一年两站，锦州碳素成为 2026 赛季东北赛区最重要的比赛场地之一。",
        ],
        "wechat": "", "meets": [],
    },
    {
        "id": "shanghai-proritz", "name": "上海宝力姿", "en": "PRORITZ",
        "city": "上海", "province": "上海", "district": "杨浦区",
        "address": "上海市杨浦区翔殷路 1088 号凯迪新都汇 2 楼 206 室",
        "lat": 31.301528, "lng": 121.519200,
        "tag": "2026 双赛场馆", "club": "WP CHINA 认证场馆",
        "intro": [
            "ProRitz 宝力姿健身位于杨浦区翔殷路凯迪新都汇，是上海重要的力量举训练与比赛空间。2026 年 3 月与 8 月，宝力姿上海公开赛、上海第二届 WP 宝力姿在这里举行。",
            "一个赛季两场认证赛，宝力姿见证了 2026 上海力量举的两次高峰。",
        ],
        "wechat": "", "meets": [],
    },
    {
        "id": "xichang-no1", "name": "西昌一号铁馆", "en": "NO.1 IRON GYM",
        "city": "西昌", "province": "四川", "district": "凉山州",
        "address": "四川省凉山州西昌市大石板路 61 号 19 栋 4 楼",
        "lat": 27.882735, "lng": 102.285201,
        "tag": "2026 承办场馆", "club": "WP CHINA 认证场馆",
        "intro": [
            "西昌市壹号铁馆健身中心，位于大石板路 61 号，是攀西地区最早的力量举训练据点之一。2026 年 8 月 8 日，西昌一号铁馆力量举赛在这里举行。",
            "16 名选手、7 个级别，川西南的力量举在这一站被记录。",
        ],
        "wechat": "", "meets": [],
    },
    {
        "id": "nantong-etc", "name": "南通 ETC", "en": "NANTONG ETC",
        "city": "南通", "province": "江苏", "district": "崇川区",
        "address": "江苏省南通市崇川区五一路苏建花园城商业步行街 9 号楼 01 室",
        "lat": 32.020241, "lng": 120.895205,
        "tag": "2026 承办场馆", "club": "WP CHINA 认证场馆",
        "intro": [
            "ETC 综合训练中心位于南通崇川区五一路苏建花园城商业步行街，是苏中地区的力量举训练场馆。2026 年 8 月 1 日，南通 ETC 力量举公开赛在这里举行。",
            "19 名选手同场竞技，南通成为 2026 江苏赛区的重要一站。",
        ],
        "wechat": "", "meets": [],
    },
    {
        "id": "chengdu-diamond", "name": "成都金刚馆", "en": "DIAMOND STRENGTH",
        "city": "成都", "province": "四川", "district": "高新区",
        "address": "四川省成都市高新区锦晖西一街 99 号布鲁明顿广场 1 栋 1 单元负 1 楼 104",
        "lat": 30.584917, "lng": 104.060678,
        "tag": "WP 联盟俱乐部", "club": "WP CHINA 联盟俱乐部",
        "intro": [
            "金刚馆位于成都高新区布鲁明顿广场，是一家纯粹的力量举训练馆，也是 WP 中国联盟俱乐部之一。馆主朱弈辰同时担任 WP 中国区负责人。",
            "场馆以科学、严谨的力量举训练体系为核心，教练团队包括杨溋溢、谭曦等国内顶尖选手。2026 年 7 月 19 日，金刚馆力量举赛在这里举行。",
        ],
        "wechat": "diamondstrength", "meets": [],
    },
    {
        "id": "shaoxing-gymfun", "name": "绍兴 GYMFUN", "en": "GYMFUN",
        "city": "绍兴", "province": "浙江", "district": "越城区",
        "address": "浙江省绍兴市越城区解放南路 1361 号铭康大厦 3 楼",
        "lat": 29.975444, "lng": 120.579742,
        "tag": "2026 承办场馆", "club": "WP CHINA 认证场馆",
        "intro": [
            "GYMFUN 位于绍兴越城区解放南路铭康大厦，是绍兴地区的力量举训练空间。2026 年 6 月 13 日，GYMFUN 力量举公开赛在这里举行。",
            "20 名选手、8 个级别，绍兴站把 2026 浙江赛季推向中段。",
        ],
        "wechat": "", "meets": [],
    },
    {
        "id": "changzhou-guai", "name": "常州怪怪力量", "en": "GUAI GUAI POWER",
        "city": "常州", "province": "江苏", "district": "武进区",
        "address": "江苏省常州市武进区夏城北路 1 号新时代家居生活广场 1 号楼 A101 四楼 D25",
        "lat": 31.704307, "lng": 119.974425,
        "tag": "2026 承办场馆", "club": "WP CHINA 认证场馆",
        "intro": [
            "怪怪力量综合训练馆位于常州武进区新时代家居生活广场，是常州力量举社群的核心训练点。2026 年 6 月 7 日，怪怪力量力量举赛在这里举行。",
            "21 名选手参赛，苏南赛区在常州完成交接。",
        ],
        "wechat": "", "meets": [],
    },
    {
        "id": "tianjin-youyang", "name": "天津佑扬", "en": "TIANJIN YOUYANG",
        "city": "天津", "province": "天津", "district": "河北区",
        "address": "天津市河北区江都路 1 号金鸡鸣园 4 号楼 2 层 2-10 号",
        "lat": 39.158174, "lng": 117.241957,
        "tag": "2026 承办场馆", "club": "WP CHINA 认证场馆",
        "intro": [
            "佑扬力量举位于天津河北区金鸡鸣园，是天津地区的重要力量举训练场馆。2026 年 5 月 30 日，天津佑扬力量举公开赛在这里举行。",
            "26 名选手参赛，天津站成为 2026 华北赛区规模最大的一站。",
        ],
        "wechat": "", "meets": [],
    },
    {
        "id": "urumqi-smt", "name": "乌鲁木齐力场健身", "en": "URUMQI LICHANG FITNESS",
        "city": "乌鲁木齐", "province": "新疆", "district": "新市区",
        "address": "新疆乌鲁木齐市高新区桂林路 236 号万科公园里 3 号楼底商 202",
        "lat": 43.833765, "lng": 87.611131,
        "tag": "WP 联盟俱乐部", "club": "WP CHINA 联盟俱乐部",
        "intro": [
            "力场健身位于乌鲁木齐高新区桂林路万科公园里，是新疆地区最早加入 WP 中国联盟的场馆之一，前身为思迈泰 SMT。",
            "2026 年 5 月 24 日，新疆力量举公开赛在这里举行，22 名选手完成比赛。",
        ],
        "wechat": "", "meets": [],
    },
    {
        "id": "hefei-1est", "name": "合肥 1%est", "en": "HEFEI 1%EST",
        "city": "合肥", "province": "安徽", "district": "庐阳区",
        "address": "安徽省合肥市庐阳区北一环与肥西路交口金龙国际 B 座 4 楼",
        "lat": 31.881117, "lng": 117.254087,
        "tag": "2026 最大分站", "club": "WP CHINA 认证场馆",
        "intro": [
            "1%est 馆位于合肥庐阳区金龙国际 B 座，是安徽力量举社群的核心场馆。2026 年 5 月 17 日，合肥 1%est 馆赛在这里举行。",
            "52 名选手完赛，是 2026 赛季参赛人数最多的一站；合肥也由此成为本赛季最热闹的比赛城市。",
        ],
        "wechat": "", "meets": [],
    },
    {
        "id": "chongqing-zoe", "name": "重庆 Zoe", "en": "CHONGQING ZOE",
        "city": "重庆", "province": "重庆", "district": "沙坪坝区",
        "address": "重庆市沙坪坝区大学城龙湖 U 城 9 组团 2 栋 3 楼",
        "lat": 29.602594, "lng": 106.292620,
        "tag": "WP 联盟俱乐部", "club": "WP CHINA 联盟俱乐部",
        "intro": [
            "ZOE Training 训练馆位于重庆大学城龙湖 U 城 9 组团，是重庆力量举训练与赛事的重要据点，也是 WP 中国联盟俱乐部。",
            "2026 年 4 月 26 日，重庆 Zoe 力量举赛在这里举行，13 名选手参赛。",
        ],
        "wechat": "OOOO7777OOO", "meets": [],
    },
    {
        "id": "nanchang-binchen", "name": "南昌斌辰", "en": "NANCHANG BINCHEN",
        "city": "南昌", "province": "江西", "district": "青山湖区",
        "address": "江西省南昌市青山湖区洪都中大道鸿雁电子市场 H 区 H 栋",
        "lat": 28.666562, "lng": 115.927223,
        "tag": "WP 联盟俱乐部", "club": "WP CHINA 联盟俱乐部",
        "intro": [
            "斌辰力量举位于南昌青山湖区洪都中大道鸿雁电子市场 H 区，是江西力量举的代表性场馆，也是 WP 中国联盟俱乐部。",
            "2026 年 4 月 18 日，斌辰力量举赛在这里举行，20 名选手完赛。",
        ],
        "wechat": "h1076983407", "meets": [],
    },
    {
        "id": "shanghai-chuxin", "name": "上海初心", "en": "SHANGHAI CHUXIN",
        "city": "上海", "province": "上海", "district": "浦东新区",
        "address": "上海市浦东新区曹路镇民雨路 356 号",
        "lat": 31.275588, "lng": 121.663338,
        "tag": "WP 联盟俱乐部", "club": "WP CHINA 联盟俱乐部",
        "intro": [
            "初心健身工作室成立于 2018 年 6 月，位于浦东曹路民雨路，2019 年 1 月成为 WP 中国首批签约场馆。",
            "场馆以一对一私教、拳击防卫与力量举备赛指导为主。2026 年 1 月 10 日，初心馆力量举赛在这里举行，37 名选手完赛，为新赛季揭幕。",
        ],
        "wechat": "xujojo_126", "meets": [],
    },
]

# OPL meet date -> venue, validated against the 2026 WP-China meet table.
MEET_VENUE = {
    "2026-01-10": "shanghai-chuxin",
    "2026-03-28": "shanghai-proritz",
    "2026-04-12": "jinzhou-carbon",
    "2026-04-18": "nanchang-binchen",
    "2026-04-26": "chongqing-zoe",
    "2026-05-17": "hefei-1est",
    "2026-05-24": "urumqi-smt",
    "2026-05-30": "tianjin-youyang",
    "2026-06-07": "changzhou-guai",
    "2026-06-13": "shaoxing-gymfun",
    "2026-07-19": "chengdu-diamond",
    "2026-08-01": "nantong-etc",
    "2026-08-08": "xichang-no1",
    "2026-08-23": "shanghai-proritz",
    "2026-09-06": "jinzhou-carbon",
    "2026-09-12": "jiaxing-lixing",
}

DISPLAY_NAME = {
    "2026-01-10": "初心馆力量举赛",
    "2026-03-28": "宝力姿上海公开赛",
    "2026-04-12": "锦州首届力量举赛",
    "2026-04-18": "斌辰力量举赛",
    "2026-04-26": "重庆 Zoe 力量举赛",
    "2026-05-17": "合肥 1%est 馆赛",
    "2026-05-24": "新疆力量举公开赛",
    "2026-05-30": "天津佑扬力量举公开赛",
    "2026-06-07": "怪怪力量力量举赛",
    "2026-06-13": "GYMFUN 力量举公开赛",
    "2026-07-19": "成都金刚馆力量举赛",
    "2026-08-01": "南通 ETC 力量举公开赛",
    "2026-08-08": "西昌一号铁馆力量举赛",
    "2026-08-23": "上海第二届 WP 宝力姿",
    "2026-09-06": "锦州碳素健身力量举赛",
    "2026-09-12": "嘉兴砺行力量举赛",
}

UPCOMING = [
    {
        "id": "2026-12-06-urumqi",
        "date": "2026-12-06",
        "dateLabel": "12.06",
        "year": "2026",
        "month": "12",
        "name": "新疆乌鲁木齐力场健身力量举赛",
        "sourceName": "新疆乌鲁木齐力场健身力量举赛",
        "city": "乌鲁木齐",
        "province": "新疆",
        "region": "西北",
        "venueId": "urumqi-smt",
        "venueName": "乌鲁木齐力场健身",
        "venueAddress": "新疆乌鲁木齐市高新区桂林路 236 号万科公园里 3 号楼底商 202",
        "cover": "/assets/venues/urumqi-smt.jpg",
        "lifters": 48,
        "limit": 48,
        "results": [],
        "bestTotal": 0,
        "sourceUrl": "https://www.xiaohongshu.com/discovery/item/69c638e2000000001e00e71c",
        "status": "未开始",
        "registrationDeadline": "2026-11-15",
        "intro": "2026 年 12 月 6 日在乌鲁木齐力场健身举行。按 WP CHINA 规则，比赛日前 21 天内不再接受报名；本场报名已截止，赛事尚未开始。",
    },
    {
        "id": "2026-12-13-chengdu",
        "date": "2026-12-13",
        "dateLabel": "12.13",
        "year": "2026",
        "month": "12",
        "name": "成都金刚馆力量举赛",
        "sourceName": "成都金刚馆力量举赛",
        "city": "成都",
        "province": "四川",
        "region": "西南",
        "venueId": "chengdu-diamond",
        "venueName": "成都金刚馆",
        "venueAddress": "四川省成都市高新区锦晖西一街 99 号布鲁明顿广场 1 栋 1 单元负 1 楼 104",
        "cover": "/assets/venues/chengdu-diamond.jpg",
        "lifters": 48,
        "limit": 48,
        "results": [],
        "bestTotal": 0,
        "sourceUrl": "https://www.xiaohongshu.com/discovery/item/69c638e2000000001e00e71c",
        "status": "未开始",
        "registrationDeadline": "2026-11-22",
        "intro": "2026 年 12 月 13 日在成都金刚馆举行。比赛日前 21 天内不再接受报名；本场报名已截止，赛事尚未开始。",
    },
    {
        "id": "2026-12-19-nanchang",
        "date": "2026-12-19",
        "dateLabel": "12.19",
        "year": "2026",
        "month": "12",
        "name": "南昌斌辰力量举赛",
        "sourceName": "南昌斌辰力量举赛",
        "city": "南昌",
        "province": "江西",
        "region": "华东",
        "venueId": "nanchang-binchen",
        "venueName": "南昌斌辰",
        "venueAddress": "江西省南昌市青山湖区洪都中大道鸿雁电子市场 H 区 H 栋",
        "cover": "/assets/venues/nanchang-binchen.jpg",
        "lifters": 48,
        "limit": 48,
        "results": [],
        "bestTotal": 0,
        "sourceUrl": "https://www.xiaohongshu.com/discovery/item/69c638e2000000001e00e71c",
        "status": "未开始",
        "registrationDeadline": "2026-11-28",
        "intro": "2026 年 12 月 19 日在南昌斌辰举行。比赛日前 21 天内不接受报名；当前仍在报名窗口内，截止后赛事仍会保留在未开始列表。",
    },
    {
        "id": "2027-01-10-yunnan",
        "date": "2027-01-10",
        "dateLabel": "01.10",
        "year": "2027",
        "month": "01",
        "name": "云南首届 WP 公开赛",
        "sourceName": "云南首届 WP 公开赛",
        "city": "昆明",
        "province": "云南",
        "region": "西南",
        "venueId": "",
        "venueName": "云南 · 宜良",
        "venueAddress": "云南省昆明市宜良县",
        "cover": "/assets/photo/p8.jpg",
        "lifters": 0,
        "limit": 0,
        "results": [],
        "bestTotal": 0,
        "sourceUrl": "https://post.smzdm.com/p/a5rd06dk/",
        "status": "未开始",
        "registrationDeadline": "2026-12-20",
        "intro": "云南首届 WP 公开赛已官宣 2027 年 1 月 10 日在云南宜良举行。按 WP CHINA 规则，比赛日前 21 天内不接受报名；当前仍在报名窗口内。",
    },
]

for _upcoming in UPCOMING:
    _upcoming["prize"] = (
        "奖品设置将在赛前公布：各体重级别前三名颁发奖杯、奖牌与认证证书，"
        "全场 Wilks 2020 最高分选手获得合作品牌奖品；所有完赛选手获得完赛证书。"
        "具体奖品与发放方式以赛事公告为准。"
    )

UPCOMING.sort(key=lambda item: item["date"])

PROVINCE_CN = {
    "BJ": "北京", "TJ": "天津", "HE": "河北", "SX": "山西", "NM": "内蒙古",
    "LN": "辽宁", "JL": "吉林", "HL": "黑龙江", "SH": "上海", "JS": "江苏",
    "ZJ": "浙江", "AH": "安徽", "FJ": "福建", "JX": "江西", "SD": "山东",
    "HA": "河南", "HB": "湖北", "HN": "湖南", "GD": "广东", "GX": "广西",
    "HI": "海南", "CQ": "重庆", "SC": "四川", "GZ": "贵州", "YN": "云南",
    "XZ": "西藏", "SN": "陕西", "GS": "甘肃", "QH": "青海", "NX": "宁夏",
    "XJ": "新疆", "TW": "台湾", "HK": "香港", "MO": "澳门",
}

REGION = {
    "上海": "华东", "江苏": "华东", "浙江": "华东", "安徽": "华东", "江西": "华东",
    "福建": "华东", "山东": "华东",
    "广东": "华南", "广西": "华南", "海南": "华南",
    "北京": "华北", "天津": "华北", "河北": "华北", "山西": "华北", "内蒙古": "华北",
    "重庆": "西南", "四川": "西南", "贵州": "西南", "云南": "西南", "西藏": "西南",
    "陕西": "西北", "甘肃": "西北", "青海": "西北", "宁夏": "西北", "新疆": "西北",
    "辽宁": "东北", "吉林": "东北", "黑龙江": "东北",
    "河南": "华中", "湖北": "华中", "湖南": "华中",
}


def js(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def class_for(sex, bodyweight, raw):
    side = "men" if sex == "M" else "women"
    if bodyweight and bodyweight > 0:
        for item in CLASSES[side]:
            if bodyweight <= item["max"]:
                return item["key"]
    return raw if any(item["key"] == raw for item in CLASSES[side]) else ""


def clean_syllable(value):
    value = (value or "").replace("ü", "v").replace("Ü", "V")
    value = unicodedata.normalize("NFKD", value)
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    value = value.encode("ascii", "ignore").decode("ascii").lower()
    value = re.sub(r"[^a-z]", "", value)
    if value in ("lyu", "nyu"):
        value = value[0] + "v"
    return value


PINYIN_SYLLABLES = set()
for _meet in OPL:
    for _row in _meet.get("results", []):
        _name = _row.get("name", "")
        if re.search(r"[\u3400-\u9fff]", _name):
            for _part in lazy_pinyin(_name, errors="ignore"):
                _part = clean_syllable(_part)
                if _part:
                    PINYIN_SYLLABLES.add(_part)


def segment_latin(flat):
    """Split a Latin string like 'mingwangma' into known pinyin syllables."""
    if not flat:
        return []
    count = len(flat)
    best = [None] * (count + 1)
    best[0] = []
    for start in range(count):
        if best[start] is None:
            continue
        for end in range(start + 1, min(count, start + 6) + 1):
            piece = flat[start:end]
            if piece not in PINYIN_SYLLABLES:
                continue
            candidate = best[start] + [piece]
            if best[end] is None or len(candidate) < len(best[end]):
                best[end] = candidate
    return best[count] or []


def syllables(name):
    name = re.sub(r"#\d+", "", name or "").strip()
    has_cjk = bool(re.search(r"[\u3400-\u9fff]", name))
    if has_cjk:
        parts = lazy_pinyin(name, errors="ignore")
        parts = [clean_syllable(p) for p in parts]
        return [p for p in parts if p]

    flat = clean_syllable(name)
    segmented = segment_latin(flat)
    if len(segmented) >= 2:
        return segmented

    parts = [clean_syllable(p) for p in re.split(r"[^A-Za-z]+", name)]
    return [p for p in parts if p]


def athlete_key(sex, name):
    parts = syllables(name)
    if not parts:
        return ""
    return sex + "|" + "|".join(sorted(parts))


def _has_cjk(value):
    return bool(re.search(r"[\u3400-\u9fff]", value or ""))


def _edit_distance(a, b):
    if abs(len(a) - len(b)) > 1:
        return 2
    prev = list(range(len(b) + 1))
    for i, ch in enumerate(a, 1):
        cur = [i]
        for j, other in enumerate(b, 1):
            cur.append(min(
                cur[-1] + 1,
                prev[j] + 1,
                prev[j - 1] + (ch != other),
            ))
        prev = cur
    return prev[-1]


def merge_near_duplicates(groups):
    """Merge Latin transliterations into the closest Chinese-name group.

    Exact keys already merge normal pinyin order. This conservative pass only
    joins opposite script forms (one CJK, one Latin), same sex, >=2 syllables,
    with at most one character difference in the sorted pinyin stream.
    """
    ordered = sorted(
        groups.items(),
        key=lambda item: (not any(_has_cjk(n) for n in item[1]["names"]), item[0]),
    )
    merged = {}
    for key, group in ordered:
        parts = key.split("|")[1:]
        cjk = any(_has_cjk(n) for n in group["names"])
        match_key = None
        for other_key, other in merged.items():
            if other["sex"] != group["sex"]:
                continue
            other_parts = other_key.split("|")[1:]
            other_cjk = any(_has_cjk(n) for n in other["names"])
            if other_cjk == cjk or len(parts) != len(other_parts):
                continue
            if len(parts) < 2 or min(len(parts), len(other_parts)) < 2:
                continue
            a = "".join(parts)
            b = "".join(other_parts)
            if min(len(a), len(b)) < 5:
                continue
            if _edit_distance(a, b) <= 1:
                match_key = other_key
                break
        if match_key:
            merged[match_key]["names"].update(group["names"])
            merged[match_key]["results"].extend(group["results"])
        else:
            merged[key] = group
    return merged


def prize_for(name, city):
    return (
        f"{name}奖品设置：各体重级别前三名颁发奖杯、奖牌与 WP CHINA 认证证书；"
        f"全场 Wilks 2020 最高分选手获得合作品牌奖品与全场冠军证书；"
        f"所有完成三项的选手获得完赛证书。{city}站具体奖品、数量与发放方式以赛前公告为准。"
    )


def build_events(venue_by_id):
    events = []
    for meet in OPL:
        date = meet.get("date", "")
        if not date.startswith("2026"):
            continue
        if meet.get("series") == "WP China Strength Summit":
            continue
        vid = MEET_VENUE.get(date)
        if not vid:
            raise SystemExit("unmapped 2026 meet: " + date + " " + meet.get("name", ""))
        venue = venue_by_id[vid]
        results = []
        for row in meet.get("results", []):
            if not row.get("name"):
                continue
            results.append({
                "rank": int(row.get("rank") or 0),
                "name": row["name"],
                "sex": "M" if row.get("sex") == "M" else "F",
                "class": class_for(row.get("sex"), row.get("bodyweight"), row.get("class")),
                "bw": row.get("bodyweight") or 0,
                "squat": row.get("squat") or 0,
                "bench": row.get("bench") or 0,
                "deadlift": row.get("deadlift") or 0,
                "total": row.get("total") or 0,
                "wilks": row.get("wilks2020") or 0,
            })
        ranked = [
            r for r in results
            if r["bw"] > 0 and r["squat"] > 0 and r["bench"] > 0 and r["deadlift"] > 0
        ]
        ranked.sort(key=lambda x: (-x["total"], -x["wilks"]))
        complete_ids = {id(row) for row in ranked}
        incomplete = [row for row in results if id(row) not in complete_ids]
        incomplete.sort(key=lambda x: (-x["total"], x["name"]))
        all_results = [{
            "name": row["name"], "sex": row["sex"], "class": row["class"],
            "bw": row["bw"], "squat": row["squat"], "bench": row["bench"],
            "deadlift": row["deadlift"], "total": row["total"],
        } for row in (ranked + incomplete)]
        event = {
            "id": f"2026-{date[5:7]}-{date[8:10]}",
            "date": date,
            "dateLabel": date[5:].replace("-", "."),
            "year": "2026",
            "month": date[5:7],
            "name": DISPLAY_NAME[date],
            "sourceName": meet.get("name", ""),
            "city": venue["city"],
            "province": venue["province"],
            "region": REGION.get(venue["province"], "其他"),
            "venueId": vid,
            "venueName": venue["name"],
            "venueAddress": venue["address"],
            "cover": f"/assets/venues/{vid}.jpg",
            "lifters": len(results),
            "scored": len(ranked),
            "results": all_results,
            "bestTotal": max([r["total"] for r in ranked] or [0]),
            "sourceUrl": meet.get("url", ""),
            "status": "已结束",
            "prize": prize_for(DISPLAY_NAME[date], venue["city"]),
            "intro": f"2026 年 {int(date[5:7])} 月 {int(date[8:10])} 日，{DISPLAY_NAME[date]}在{venue['city']}的{venue['name']}举行，共 {len(results)} 名选手参赛。",
        }
        events.append(event)
        venue["meets"].append({
            "id": event["id"], "date": event["date"], "dateLabel": event["dateLabel"],
            "name": event["name"], "lifters": event["lifters"], "bestTotal": event["bestTotal"],
            "status": "已结束",
        })
    events.sort(key=lambda x: x["date"], reverse=True)
    return events


def archive_location(meet, city, province):
    location = meet.get("location") or ""
    if location.startswith("China-"):
        code = location.split("-", 1)[1]
        label = PROVINCE_CN.get(code, code)
        return label if not city or city == label else f"{label} · {city}"
    if location and location != "China":
        return location
    label = PROVINCE_CN.get(province, province)
    return label if not city or city == label else f"{label} · {city}"


def build_history(venue_by_id):
    history = []
    seen = set()
    for index, meet in enumerate(OPL, 1):
        date = meet.get("date", "")
        if not date or date in seen:
            continue
        seen.add(date)
        results = []
        for row in meet.get("results", []):
            if not row.get("name"):
                continue
            results.append({
                "rank": int(row.get("rank") or 0),
                "name": row["name"],
                "sex": "M" if row.get("sex") == "M" else "F",
                "class": class_for(row.get("sex"), row.get("bodyweight"), row.get("class")),
                "bw": row.get("bodyweight") or 0,
                "squat": row.get("squat") or 0,
                "bench": row.get("bench") or 0,
                "deadlift": row.get("deadlift") or 0,
                "total": row.get("total") or 0,
                "wilks": row.get("wilks2020") or 0,
            })
        ranked = [
            r for r in results
            if r["bw"] > 0 and r["squat"] > 0 and r["bench"] > 0 and r["deadlift"] > 0
        ]
        ranked.sort(key=lambda x: (-x["total"], -x["wilks"]))
        complete_ids = {id(row) for row in ranked}
        incomplete = [row for row in results if id(row) not in complete_ids]
        incomplete.sort(key=lambda x: (-x["total"], x["name"]))
        all_results = [{
            "name": row["name"], "sex": row["sex"], "class": row["class"],
            "bw": row["bw"], "squat": row["squat"], "bench": row["bench"],
            "deadlift": row["deadlift"], "total": row["total"],
        } for row in (ranked + incomplete)]

        vid = MEET_VENUE.get(date)
        venue = venue_by_id.get(vid)
        name = DISPLAY_NAME.get(date, meet.get("name") or "WP CHINA 赛事")
        city = venue["city"] if venue else (meet.get("city") or "中国")
        province = venue["province"] if venue else (meet.get("province") or "")
        province_name = PROVINCE_CN.get(province, province)
        region = REGION.get(venue["province"], "其他") if venue else REGION.get(province_name, "其他")
        history.append({
            "id": "archive-" + date,
            "date": date,
            "dateLabel": date[5:].replace("-", "."),
            "year": date[:4],
            "month": date[5:7],
            "yearMonth": date[:7],
            "name": name,
            "sourceName": meet.get("name", ""),
            "series": meet.get("series", ""),
            "city": city,
            "province": province,
            "provinceLabel": PROVINCE_CN.get(province, province),
            "region": region,
            "venueId": vid or "",
            "venueName": venue["name"] if venue else (city + " 赛场"),
            "venueAddress": venue["address"] if venue else archive_location(meet, city, province),
            "cover": f"/assets/venues/{vid}.jpg" if venue else f"/assets/photo/p{((index - 1) % 8) + 1}.jpg",
            "lifters": len(results),
            "scored": len(ranked),
            "results": all_results,
            "bestTotal": max([r["total"] for r in ranked] or [0]),
            "sourceUrl": meet.get("url", ""),
            "status": "已结束",
            "archive": True,
            "intro": f"{name}于 {date} 举行，共 {len(results)} 名选手参赛。成绩来源 OpenPowerlifting {'WP Asia Pacific Open' if meet.get('series') == 'WP Asia Pacific Open' else 'WP-China'}。",
        })
    history.sort(key=lambda x: x["date"], reverse=True)
    return history


def build_rankings():
    # canonical key -> display name / sex / list of results
    groups = {}
    for meet in OPL:
        date = meet.get("date", "")
        for row in meet.get("results", []):
            sex = "M" if row.get("sex") == "M" else "F"
            total = row.get("total") or 0
            squat = row.get("squat") or 0
            bench = row.get("bench") or 0
            deadlift = row.get("deadlift") or 0
            if not row.get("name") or total <= 0 or squat <= 0 or bench <= 0 or deadlift <= 0:
                continue
            key = athlete_key(sex, row["name"])
            if not key:
                continue
            group = groups.setdefault(key, {"sex": sex, "names": Counter(), "results": []})
            group["names"][row["name"]] += 1
            weight = row.get("bodyweight") or 0
            group["results"].append({
                "name": row["name"], "sex": sex,
                "class": class_for(sex, weight, row.get("class")),
                "bw": weight,
                "squat": row.get("squat") or 0,
                "bench": row.get("bench") or 0,
                "deadlift": row.get("deadlift") or 0,
                "total": total,
                "wilks": row.get("wilks2020") or 0,
                "meet": meet.get("name", ""),
                "date": date,
                "city": meet.get("city", ""),
            })

    groups = merge_near_duplicates(groups)

    def display_name(group):
        pairs = [(name, count) for name, count in group["names"].items()]
        chinese = [(name, count) for name, count in pairs if re.search(r"[\u3400-\u9fff]", name)]
        pool = chinese or pairs
        pool.sort(key=lambda x: (-x[1], -len(x[0])))
        return pool[0][0]

    # choose the best Wilks 2020 score per athlete/class/scope
    def build_scope(scope):
        best = {}
        for key, group in groups.items():
            for row in group["results"]:
                if scope == "2026" and not row["date"].startswith("2026"):
                    continue
                if not row["class"]:
                    continue
                class_key = (group["sex"], row["class"], key)
                prev = best.get(class_key)
                if prev is None or (row["wilks"], row["total"]) > (prev["wilks"], prev["total"]):
                    best[class_key] = row
        output = {"men": {}, "women": {}}
        counts = {"men": 0, "women": 0}
        for sex, side in (("M", "men"), ("F", "women")):
            for cls in CLASSES[side]:
                rows = []
                for (s, c, key), row in best.items():
                    if s != sex or c != cls["key"]:
                        continue
                    rows.append((key, row))
                rows.sort(key=lambda x: (-x[1]["wilks"], -x[1]["total"], x[1]["date"]))
                counts[side] += len(rows)
                ranked = []
                for i, (key, row) in enumerate(rows[:10], 1):
                    ranked.append({
                        "rank": i,
                        "name": display_name(groups[key]),
                        "sex": sex,
                        "class": cls["key"],
                        "bw": round(row["bw"], 1),
                        "squat": row["squat"],
                        "bench": row["bench"],
                        "deadlift": row["deadlift"],
                        "total": row["total"],
                        "wilks": round(row["wilks"], 2),
                        "meet": DISPLAY_NAME.get(row["date"], row["meet"]),
                        "date": row["date"],
                        "dateLabel": row["date"].replace("-", "."),
                    })
                output[side][cls["key"]] = {
                    "classMeta": cls,
                    "count": len(rows),
                    "list": ranked,
                }
        return output, counts

    def wilks_distribution():
        output = {"men": [], "women": [], "menCoef": [], "womenCoef": []}
        for group in groups.values():
            rows = [
                row for row in group["results"]
                if row["wilks"] > 0 and row["total"] > 0
            ]
            if not rows:
                continue
            best = max(rows, key=lambda row: (row["wilks"], row["total"]))
            side = "men" if group["sex"] == "M" else "women"
            output[side].append(round(best["wilks"], 2))
            output[side + "Coef"].append(round(best["wilks"] / best["total"], 4))
        for key in output:
            output[key].sort()
        return output

    all_data, all_counts = build_scope("all")
    season_data, season_counts = build_scope("2026")

    aliases = {}
    for _, group in groups.items():
        names = list(group["names"])
        if len(names) < 2:
            continue
        canonical = display_name(group)
        for name in names:
            aliases[f"{group['sex']}|{name}"] = canonical

    return {
        "all": all_data,
        "2026": season_data,
        "counts": {"all": all_counts, "2026": season_counts},
        "wilks": wilks_distribution(),
        "aliases": aliases,
        "athletes": len(groups),
        "validResults": sum(len(group["results"]) for group in groups.values()),
    }


VENUE_HISTORY_ALIASES = {
    "jiaxing-lixing": ["砺行"],
    "jinzhou-carbon": ["碳素"],
    "shanghai-proritz": ["宝力姿", "宝丽姿", "PRORITZ"],
    "xichang-no1": ["一号铁馆", "西昌一号"],
    "nantong-etc": ["ETC", "南通ETC"],
    "chengdu-diamond": ["金刚", "DIAMOND"],
    "shaoxing-gymfun": ["GYMFUN"],
    "changzhou-guai": ["怪怪"],
    "tianjin-youyang": ["佑扬"],
    "urumqi-smt": ["力场", "思迈泰", "SMT"],
    "hefei-1est": ["1%est", "1EST"],
    "chongqing-zoe": ["Zoe", "ZOE"],
    "nanchang-binchen": ["斌辰", "BINCHEN"],
    "shanghai-chuxin": ["初心"],
}


def history_count_for_venue(venue, history):
    aliases = [venue["name"]] + VENUE_HISTORY_ALIASES.get(venue["id"], [])
    count = 0
    seen = set()
    for entry in history:
        if entry["id"] in seen:
            continue
        haystack = (entry.get("name", "") + " " + entry.get("sourceName", "")).casefold()
        if entry.get("venueId") == venue["id"] or any(alias.casefold() in haystack for alias in aliases):
            seen.add(entry["id"])
            count += 1
    return count


def main():
    venue_by_id = {v["id"]: v for v in VENUES}
    events = build_events(venue_by_id)
    history = build_history(venue_by_id)
    ranking = build_rankings()

    for item in UPCOMING:
        vid = item.get("venueId")
        if vid and vid in venue_by_id:
            venue_by_id[vid]["meets"].append({
                "id": item["id"], "date": item["date"], "dateLabel": item["dateLabel"],
                "year": item["year"], "name": item["name"], "lifters": item["lifters"],
                "limit": item.get("limit") or 0, "bestTotal": 0, "scored": 0,
                "status": "未开始", "upcoming": True,
            })

    for venue in VENUES:
        venue["meets"].sort(key=lambda m: m["date"], reverse=True)

    for i, venue in enumerate(VENUES, 1):
        venue["no"] = f"{i:02d}"
        venue["cover"] = f"/assets/venues/{venue['id']}.jpg"
        venue["images"] = [
            f"/assets/venues/{venue['id']}.jpg",
            f"/assets/photo/p{((i - 1) % 8) + 1}.jpg",
            f"/assets/photo/p{((i + 2) % 8) + 1}.jpg",
        ]
        venue["qr"] = "/assets/wp/wpchina-qr.png"
        venue["contactLabel"] = "WP CHINA 官方微信"
        venue["contactNote"] = (
            "扫码联系 WP CHINA 官方渠道；该场馆公开微信号可在下方复制。"
            if venue["wechat"] else
            "该场馆暂未公开独立微信，扫码联系 WP CHINA 官方渠道。"
        )
        venue["region"] = REGION.get(venue["province"], "其他")
        for meet in venue["meets"]:
            if meet.get("status") == "未开始":
                meet["metaLabel"] = "限额 " + (f"{meet['limit']} 人" if meet.get("limit") else "待公布") + " · 未开始"
            else:
                meet["metaLabel"] = f"{meet['lifters']} 名选手"
        completed = [m for m in venue["meets"] if m.get("status") != "未开始"]
        history_count = history_count_for_venue(venue, history)
        annual_meets = len([m for m in venue["meets"] if m["date"].startswith("2026")])
        venue["historyCount"] = history_count
        venue["annualMeets"] = annual_meets
        venue["historyMeets"] = history_count
        venue["stats"] = [
            {"value": str(sum(m["lifters"] for m in completed)), "label": "2026 参赛人次"},
            {"value": str(annual_meets), "label": "2026 承办场次"},
            {"value": str(history_count), "label": "历年承办场次"},
        ]
        venue["latestMeet"] = venue["meets"][0] if venue["meets"] else None

    venues_sorted = sorted(VENUES, key=lambda v: max([m["date"] for m in v["meets"]] or ["0000"]), reverse=True)
    for i, venue in enumerate(venues_sorted, 1):
        venue["no"] = f"{i:02d}"

    cities = sorted({v["city"] for v in VENUES}, key=lambda c: (v_city_order(c), c))
    regions = ["全部", "华东", "华南", "华北", "西南", "西北", "东北", "华中"]
    events_meta = {
        "season": "2026",
        "meets": len(events),
        "lifters": sum(e["lifters"] for e in events),
        "venues": len(VENUES),
        "regions": len({e["region"] for e in events}),
        "upcoming": len(UPCOMING),
        "history": len(history),
        "updated": "2026.11.27",
        "source": "OpenPowerlifting · WP-China",
    }
    history_meta = {
        "meets": len(history),
        "years": sorted({item["year"] for item in history}, reverse=True),
        "updated": "2026.11.27",
        "source": "OpenPowerlifting · WP-China + Summit + Asia Pacific Open",
    }
    ranking_meta = {
        "seasons": "2018–2026",
        "meets": len(OPL),
        "results": ranking["validResults"],
        "athletes": ranking["athletes"],
        "updated": "2026.11.27",
        "source": "OpenPowerlifting · WP-China + Summit + Asia Pacific Open",
        "scopeLabel": "WP-CHINA + SUMMIT + ASIA PACIFIC OPEN",
        "note": "包含 WP China Strength Summit 2025/2026 与 WP Asia Pacific Open 2018/2019/2021；同一拼音/汉字姓名默认合并为同一选手，按 Wilks 2020 系数排序，成绩取各级别历史最佳系数。",
    }

    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "venues.js").write_text(
        "const venues = " + js(venues_sorted) + "\n\n"
        "const cities = " + js(cities) + "\n\n"
        "const meta = " + js({"venues": len(VENUES), "cities": len(cities), "meets": len(events), "lifters": events_meta["lifters"]}) + "\n\n"
        "module.exports = { venues, cities, meta }\n",
        encoding="utf-8",
    )
    (DATA / "events.js").write_text(
        "const events = " + js(events) + "\n\n"
        "const upcoming = " + js(UPCOMING) + "\n\n"
        "const regions = " + js(regions) + "\n\n"
        "const meta = " + js(events_meta) + "\n\n"
        "module.exports = { events, upcoming, regions, meta }\n",
        encoding="utf-8",
    )
    (DATA / "history.js").write_text(
        "const entries = " + js(history) + "\n\n"
        "const meta = " + js(history_meta) + "\n\n"
        "module.exports = { entries, meta }\n",
        encoding="utf-8",
    )
    (DATA / "wilks.js").write_text(
        "const men = " + js(ranking["wilks"]["men"]) + "\n\n"
        "const women = " + js(ranking["wilks"]["women"]) + "\n\n"
        "const menCoef = " + js(ranking["wilks"]["menCoef"]) + "\n\n"
        "const womenCoef = " + js(ranking["wilks"]["womenCoef"]) + "\n\n"
        "module.exports = { men, women, menCoef, womenCoef, counts: { men: men.length, women: women.length } }\n",
        encoding="utf-8",
    )
    (DATA / "rankings.js").write_text(
        "const classes = " + js(CLASSES) + "\n\n"
        "const meta = " + js(ranking_meta) + "\n\n"
        "const data = " + js({"all": ranking["all"], "2026": ranking["2026"]}) + "\n\n"
        "const aliases = " + js(ranking["aliases"]) + "\n\n"
        "const counts = " + js(ranking["counts"]) + "\n\n"
        "function getRankings(sex, classKey, scope) {\n"
        "  const side = sex === 'women' ? 'women' : 'men'\n"
        "  const bucket = data[scope === '2026' ? '2026' : 'all'][side] || {}\n"
        "  return bucket[classKey] || bucket[classes[side][0].key] || { classMeta: classes[side][0], count: 0, list: [] }\n"
        "}\n\n"
        "module.exports = { classes, meta, counts, aliases, getRankings }\n",
        encoding="utf-8",
    )

    print("venues", len(VENUES), "events", len(events), "lifters", events_meta["lifters"], "history", len(history), "upcoming", len(UPCOMING))
    print("ranking athletes", ranking["athletes"], "all counts", ranking["counts"]["all"], "2026", ranking["counts"]["2026"], "wilks counts", {k: len(v) for k, v in ranking["wilks"].items()})
    print("\n".join(f"{e['date']} {e['name']} | {e['venueName']} | {e['lifters']}" for e in events))


def v_city_order(city):
    order = {"上海": 0, "杭州": 1, "南京": 2, "成都": 3, "重庆": 4, "北京": 5}
    return order.get(city, 50)


if __name__ == "__main__":
    main()
