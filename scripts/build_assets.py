import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

sys.path.insert(0, ".vendor")
import qrcode
from qrcode.constants import ERROR_CORRECT_H

ROOT = os.path.abspath(".")
ASSETS = os.path.join(ROOT, "assets")
MINI = os.path.join(ROOT, "miniprogram")
OUT_ASSETS = os.path.join(MINI, "assets")
COVERS = os.path.join(OUT_ASSETS, "covers")
GALLERY = os.path.join(OUT_ASSETS, "gallery")
QR = os.path.join(OUT_ASSETS, "qr")
ICONS = os.path.join(OUT_ASSETS, "icons")
for folder in (COVERS, GALLERY, QR, ICONS):
    os.makedirs(folder, exist_ok=True)

FONT_CN = "C:/Windows/Fonts/msyhbd.ttc"
FONT_CN_REG = "C:/Windows/Fonts/msyh.ttc"
FONT_LATIN = "C:/Windows/Fonts/bahnschrift.ttf"
FONT_IMPACT = "C:/Windows/Fonts/impact.ttf"
FONT_ARIAL = "C:/Windows/Fonts/arial.ttf"
FONT_ARIAL_BD = "C:/Windows/Fonts/arialbd.ttf"

VENUES = [
    dict(
        no="01", short=["IRON", "HOUSE"], cn="铁馆", mark="IH", city_en="BEIJING",
        bg=(20, 21, 17), accent=(223, 255, 63), fg=(244, 241, 231), est="2018",
    ),
    dict(
        no="02", short=["POWER", "LAB"], cn="力量实验室", mark="PL", city_en="SHANGHAI",
        bg=(241, 233, 219), accent=(240, 68, 44), fg=(22, 22, 20), est="2019",
    ),
    dict(
        no="03", short=["SOUTH", "STRENGTH"], cn="南方力量", mark="SS", city_en="GUANGZHOU",
        bg=(10, 56, 43), accent=(184, 255, 106), fg=(243, 240, 229), est="2017",
    ),
    dict(
        no="04", short=["SQUAT", "CLUB"], cn="深蹲俱乐部", mark="SC", city_en="SHENZHEN",
        bg=(17, 52, 160), accent=(244, 255, 77), fg=(248, 247, 240), est="2020",
    ),
    dict(
        no="05", short=["PANDA", "POWER"], cn="熊猫力量", mark="PP", city_en="CHENGDU",
        bg=(190, 33, 38), accent=(255, 222, 92), fg=(251, 242, 224), est="2019",
    ),
    dict(
        no="06", short=["WEST LAKE", "BARBELL"], cn="西湖杠铃", mark="WL", city_en="HANGZHOU",
        bg=(11, 83, 94), accent=(243, 217, 164), fg=(245, 241, 227), est="2021",
    ),
    dict(
        no="07", short=["RIVER CITY", "BARBELL"], cn="江城杠铃", mark="RC", city_en="WUHAN",
        bg=(238, 102, 30), accent=(21, 21, 19), fg=(248, 238, 219), est="2018",
    ),
    dict(
        no="08", short=["CHANG'AN", "STRENGTH"], cn="长安力量", mark="CA", city_en="XI'AN",
        bg=(43, 26, 74), accent=(242, 192, 255), fg=(247, 240, 225), est="2022",
    ),
]

GALLERY_SOURCES = [
    ("01", "01.jpg", (14, 16, 15)),
    ("02", "02.jpg", (24, 30, 22)),
    ("03", "04.jpg", (18, 22, 20)),
    ("04", "11.jpg", (22, 22, 22)),
    ("05", "13.jpg", (16, 18, 18)),
    ("06", "15.jpg", (22, 22, 22)),
    ("07", "14.jpg", (18, 24, 18)),
    ("08", "10.jpg", (18, 18, 18)),
    ("09", "08.jpg", (20, 22, 21)),
    ("10", "09.jpg", (20, 26, 20)),
]


def font(path, size):
    return ImageFont.truetype(path, size)


def text_width(draw, text, fnt, spacing=0):
    total = 0
    for ch in text:
        b = draw.textbbox((0, 0), ch, font=fnt)
        total += (b[2] - b[0]) + spacing
    return total - spacing if text else 0


def draw_tracked(draw, xy, text, fnt, fill, spacing=4, anchor_y="la"):
    x, y = xy
    for ch in text:
        b = draw.textbbox((0, 0), ch, font=fnt)
        h = b[3] - b[1]
        yy = y if anchor_y == "la" else y - h
        draw.text((x, yy - b[1]), ch, font=fnt, fill=fill)
        x += (b[2] - b[0]) + spacing
    return x


def fit_font(draw, text, path, max_width, max_size, min_size=42):
    size = max_size
    while size > min_size:
        fnt = font(path, size)
        if draw.textlength(text, font=fnt) <= max_width:
            return fnt
        size -= 4
    return font(path, min_size)


def radial_layer(size, center, radius, color, peak=110):
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w]
    dist = np.sqrt((xx - center[0]) ** 2 + (yy - center[1]) ** 2)
    alpha = np.clip(1 - dist / radius, 0, 1) ** 2 * peak
    layer = np.zeros((h, w, 4), dtype=np.uint8)
    layer[..., 0] = color[0]
    layer[..., 1] = color[1]
    layer[..., 2] = color[2]
    layer[..., 3] = alpha.astype(np.uint8)
    return Image.fromarray(layer, "RGBA")


def add_grain(im, strength=7):
    arr = np.array(im).astype(np.int16)
    rng = np.random.default_rng(20261127)
    noise = rng.normal(0, strength, (arr.shape[0], arr.shape[1], 1))
    arr[..., :3] = np.clip(arr[..., :3] + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr.astype(np.uint8))


def make_cover(v, idx):
    w, h = 960, 720
    bg = v["bg"]
    top = bg
    bottom = tuple(max(0, int(c * 0.42)) for c in bg)
    base = Image.new("RGB", (w, h), bg)
    px = base.load()
    for y in range(h):
        t = y / h
        col = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        for x in range(w):
            px[x, y] = col

    # soft brand light
    base = base.convert("RGBA")
    base.alpha_composite(radial_layer((w, h), (825, 90), 550, v["accent"], 62))
    base.alpha_composite(radial_layer((w, h), (-80, 740), 480, v["accent"], 30))

    # graphic grid / technical marks
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    grid_col = v["fg"] + (18,)
    for x in range(0, w, 48):
        od.line((x, 0, x, h), fill=grid_col, width=1)
    for y in range(0, h, 48):
        od.line((0, y, w, y), fill=grid_col, width=1)
    for i in range(-2, 7):
        od.line((i * 190, h, i * 190 + 360, 0), fill=v["fg"] + (9,), width=2)
    base.alpha_composite(overlay)

    # plate ring
    ring = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    cx, cy = 848, 388
    for r, alpha, width in ((248, 58, 3), (212, 90, 14), (166, 46, 2), (120, 60, 10)):
        rd.ellipse((cx - r, cy - r, cx + r, cy + r), outline=v["accent"] + (alpha,), width=width)
    for deg in range(0, 360, 10):
        a = math.radians(deg)
        r1, r2 = 223, 238 if deg % 30 == 0 else 231
        rd.line(
            (cx + math.cos(a) * r1, cy + math.sin(a) * r1,
             cx + math.cos(a) * r2, cy + math.sin(a) * r2),
            fill=v["fg"] + (66,), width=2,
        )
    # center hole
    rd.ellipse((cx - 62, cy - 62, cx + 62, cy + 62), fill=bg + (160,), outline=v["accent"] + (90,), width=4)
    rd.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=v["accent"] + (120,))
    base.alpha_composite(ring)

    # huge watermark character
    wm = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wm)
    wf = font(FONT_CN, 470)
    wd.text((560, 330), v["cn"][0], font=wf, fill=v["fg"] + (16,))
    base.alpha_composite(wm)

    draw = ImageDraw.Draw(base)

    # top masthead
    accent = v["accent"] + (255,)
    fg = v["fg"] + (255,)
    muted = v["fg"] + (155,)
    draw.rectangle((48, 48, 112, 112), fill=accent)
    f_mark = font(FONT_ARIAL_BD, 29)
    mark_box = draw.textbbox((0, 0), "WP", font=f_mark)
    draw.text((80 - (mark_box[2] - mark_box[0]) / 2, 80 - (mark_box[3] - mark_box[1]) / 2 - 1),
              "WP", font=f_mark, fill=bg + (255,))
    f_tiny = font(FONT_LATIN, 19)
    draw_tracked(draw, (130, 56), "CHINA", f_tiny, fg, 5)
    f_tiny2 = font(FONT_ARIAL, 15)
    draw_tracked(draw, (132, 86), "CERTIFIED PARTNER CLUB", f_tiny2, muted, 2)
    f_no = font(FONT_IMPACT, 34)
    nw = draw.textlength(f"{v['no']} / 08", font=f_no)
    draw.text((w - 50 - nw, 55), f"{v['no']} / 08", font=f_no, fill=fg)

    # main brand words
    max_w = 610
    y = 218
    for line_i, word in enumerate(v["short"]):
        fnt = fit_font(draw, word, FONT_LATIN, max_w, 142, 66)
        color = accent if line_i == 1 else fg
        draw.text((50, y), word, font=fnt, fill=color)
        y += int(fnt.size * 0.84)
    # Chinese name and city
    f_cn = font(FONT_CN, 27)
    draw.text((54, 590), v["cn"], font=f_cn, fill=muted)
    cn_width = draw.textlength(v["cn"], font=f_cn)
    f_city = font(FONT_ARIAL, 17)
    draw_tracked(draw, (54 + cn_width + 16, 597), v["city_en"], f_city, muted, 3)

    # bottom line + metadata
    draw.line((48, 646, w - 48, 646), fill=v["fg"] + (48,), width=1)
    f_meta = font(FONT_ARIAL, 15)
    draw_tracked(draw, (48, 670), "STRENGTH  /  COMMUNITY  /  PROGRESS", f_meta, muted, 2)
    est = f"EST. {v['est']}"
    ew = draw.textlength(est, font=f_meta)
    draw.text((w - 48 - ew, 669), est, font=f_meta, fill=muted)

    # corner crop marks (top only, away from the metadata line)
    for x, y in ((38, 38), (w - 38, 38)):
        draw.line((x - 6, y, x + 6, y), fill=v["fg"] + (100,), width=1)
        draw.line((x, y - 6, x, y + 6), fill=v["fg"] + (100,), width=1)

    out = add_grain(base.convert("RGB"), 3)
    out.save(os.path.join(COVERS, f"{v['no']}.jpg"), quality=87, optimize=True, progressive=True)
    print("cover", v["no"])


def make_gallery():
    for name, filename, tint in GALLERY_SOURCES:
        src = os.path.join(ASSETS, "_candidates", filename)
        im = Image.open(src).convert("RGB")
        tw, th = 900, 620
        scale = max(tw / im.width, th / im.height)
        im = im.resize((int(im.width * scale + 0.5), int(im.height * scale + 0.5)), Image.LANCZOS)
        left = (im.width - tw) // 2
        top = (im.height - th) // 2
        im = im.crop((left, top, left + tw, top + th))
        im = ImageEnhance.Contrast(im).enhance(1.06)
        im = ImageEnhance.Color(im).enhance(0.92)
        im = ImageEnhance.Brightness(im).enhance(0.92)
        tint_layer = Image.new("RGB", im.size, tint)
        im = Image.blend(im, tint_layer, 0.08)
        # vignette
        yy, xx = np.mgrid[0:th, 0:tw]
        dist = np.sqrt(((xx - tw / 2) / (tw / 2)) ** 2 + ((yy - th / 2) / (th / 2)) ** 2)
        vig = np.clip(1 - dist * 0.22, 0.72, 1)[..., None]
        arr = np.array(im).astype(np.float32) * vig
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        im = add_grain(im, 2)
        im.save(os.path.join(GALLERY, f"g{name}.jpg"), quality=74, optimize=True)
        print("gallery", name)


def make_qr():
    clubs = [
        ("BEIJING", "WPCHINA-BEIJING"),
        ("SHANGHAI", "WPCHINA-SHANGHAI"),
        ("GUANGZHOU", "WPCHINA-GUANGZHOU"),
        ("SHENZHEN", "WPCHINA-SHENZHEN"),
        ("CHENGDU", "WPCHINA-CHENGDU"),
        ("HANGZHOU", "WPCHINA-HANGZHOU"),
        ("WUHAN", "WPCHINA-WUHAN"),
        ("XIAN", "WPCHINA-XIAN"),
    ]
    for idx, (city, wxid) in enumerate(clubs, start=1):
        qr = qrcode.QRCode(error_correction=ERROR_CORRECT_H, box_size=12, border=3)
        qr.add_data(f"WECHAT:{wxid}")
        qr.make(fit=True)
        im = qr.make_image(fill_color="#111310", back_color="#FBF9F2").convert("RGB")
        im = im.resize((600, 600), Image.NEAREST)
        # subtle corner marks outside quiet zone? keep clean
        im.save(os.path.join(QR, f"qr{idx:02d}.png"), optimize=True)
        print("qr", idx)


def make_tab_icons():
    scale = 4
    size = 96
    dims = {
        "venues": (255, 255, 255),
        "events": (255, 255, 255),
        "rankings": (255, 255, 255),
    }
    active = (215, 255, 62)
    for name, color in list(dims.items()):
        for state, col, suffix in (("", color, ""), ("-active", active, "-active")):
            im = Image.new("RGBA", (size * scale, size * scale), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            s = scale
            lw = 6 * s // 2
            if name == "venues":
                # map pin with inner plate
                d.rounded_rectangle((30 * s, 12 * s, 66 * s, 46 * s), radius=16 * s, outline=col + (255,), width=lw)
                d.polygon([(33 * s, 43 * s), (63 * s, 43 * s), (48 * s, 76 * s)], fill=None, outline=col + (255,), width=lw)
                d.line((33 * s, 44 * s, 48 * s, 76 * s), fill=col + (255,), width=lw)
                d.line((63 * s, 44 * s, 48 * s, 76 * s), fill=col + (255,), width=lw)
                d.ellipse((40 * s, 21 * s, 56 * s, 37 * s), outline=col + (255,), width=lw)
            elif name == "events":
                d.rounded_rectangle((16 * s, 22 * s, 80 * s, 82 * s), radius=10 * s, outline=col + (255,), width=lw)
                d.line((16 * s, 40 * s, 80 * s, 40 * s), fill=col + (255,), width=lw)
                d.line((32 * s, 12 * s, 32 * s, 28 * s), fill=col + (255,), width=lw)
                d.line((64 * s, 12 * s, 64 * s, 28 * s), fill=col + (255,), width=lw)
                for x in (29, 45, 61):
                    for y in (53, 67):
                        d.ellipse((x * s, y * s, (x + 5) * s, (y + 5) * s), fill=col + (255,))
            else:
                d.line((18 * s, 78 * s, 78 * s, 78 * s), fill=col + (255,), width=lw)
                d.rounded_rectangle((24 * s, 48 * s, 39 * s, 78 * s), radius=3 * s, outline=col + (255,), width=lw)
                d.rounded_rectangle((43 * s, 32 * s, 58 * s, 78 * s), radius=3 * s, outline=col + (255,), width=lw)
                d.rounded_rectangle((62 * s, 57 * s, 77 * s, 78 * s), radius=3 * s, outline=col + (255,), width=lw)
            im = im.resize((size, size), Image.LANCZOS)
            im.save(os.path.join(ICONS, f"tab-{name}{suffix}.png"))
    print("tab icons")


def make_map_pin():
    scale = 4
    im = Image.new("RGBA", (64 * scale, 80 * scale), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = scale
    # shadow
    d.ellipse((10 * s, 66 * s, 54 * s, 78 * s), fill=(0, 0, 0, 50))
    d.ellipse((10 * s, 4 * s, 54 * s, 48 * s), fill=(17, 19, 16, 255))
    d.polygon([(15 * s, 34 * s), (49 * s, 34 * s), (32 * s, 70 * s)], fill=(17, 19, 16, 255))
    d.ellipse((22 * s, 16 * s, 42 * s, 36 * s), fill=(215, 255, 62, 255))
    d.ellipse((28 * s, 22 * s, 36 * s, 30 * s), fill=(17, 19, 16, 255))
    im = im.resize((64, 80), Image.LANCZOS)
    im.save(os.path.join(ICONS, "map-pin.png"))
    print("map pin")


def make_share():
    im = Image.new("RGB", (600, 480), (17, 19, 16))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 600, 480), fill=(17, 19, 16))
    for x in range(-300, 700, 44):
        d.line((x, 480, x + 260, 0), fill=(35, 37, 32), width=1)
    d.rectangle((48, 48, 112, 112), fill=(215, 255, 62))
    f = font(FONT_ARIAL_BD, 24)
    d.text((57, 63), "WP", font=f, fill=(17, 19, 16))
    d.text((132, 54), "WORLD POWERLIFTING", font=font(FONT_LATIN, 24), fill=(244, 241, 231))
    d.text((132, 86), "CHINA  ·  PARTNER GYMS", font=font(FONT_ARIAL, 15), fill=(150, 152, 140))
    d.text((48, 182), "FIND YOUR", font=font(FONT_IMPACT, 66), fill=(244, 241, 231))
    d.text((48, 244), "PLATFORM.", font=font(FONT_IMPACT, 66), fill=(215, 255, 62))
    d.text((48, 346), "场馆  ·  赛事  ·  排名", font=font(FONT_CN, 28), fill=(244, 241, 231))
    d.text((48, 404), "WP CHINA  /  OFFICIAL MINI PROGRAM", font=font(FONT_ARIAL, 14), fill=(150, 152, 140))
    im.save(os.path.join(OUT_ASSETS, "share-venue.jpg"), quality=90, optimize=True)


if __name__ == "__main__":
    for i, v in enumerate(VENUES):
        make_cover(v, i)
    make_gallery()
    make_qr()
    make_tab_icons()
    make_map_pin()
    make_share()
    print("assets built")
