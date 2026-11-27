"""Build real WP China visual assets from official logos + local gym photos."""
import math
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFont, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / ".vendor"))
import qrcode  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MP = ROOT / "miniprogram"
ASSETS = MP / "assets"
SRC = ROOT / "assets" / "_candidates"
REAL = ROOT / "assets" / "_real"
WP = ROOT / ".tmp" / "wpchina"

FONT_BOLD = "C:/Windows/Fonts/arialnb.ttf"
FONT_BLACK = "C:/Windows/Fonts/ariblk.ttf"
FONT_CN = "C:/Windows/Fonts/msyhbd.ttc"
FONT_IMPACT = "C:/Windows/Fonts/impact.ttf"
WHITE = (255, 255, 255)
RED = (216, 38, 27)
INK = (12, 12, 12)
PAPER = (243, 242, 237)


VENUES = [
    {
        "id": "jiaxing-lixing", "photo": "01.jpg", "wordmark": ["JIAXING", "LIXING"],
        "logo": None, "bg": (20, 24, 32),
    },
    {
        "id": "jinzhou-carbon", "photo": "10.jpg", "wordmark": ["JINZHOU", "CARBON"],
        "logo": None, "bg": (20, 24, 32),
    },
    {
        "id": "shanghai-proritz", "photo": "03.jpg", "wordmark": ["PRORITZ"],
        "logo": None, "bg": (20, 24, 32),
    },
    {
        "id": "xichang-no1", "photo": "02.jpg", "wordmark": ["XICHANG", "NO.1 IRON"],
        "logo": None, "bg": (20, 24, 32),
    },
    {
        "id": "nantong-etc", "photo": "05.jpg", "wordmark": ["NANTONG", "ETC"],
        "logo": None, "bg": (20, 24, 32),
    },
    {
        "id": "chengdu-diamond", "logo": REAL / "20200116082125_4570.jpeg", "bg": (13, 13, 13),
        "wordmark": ["DIAMOND", "STRENGTH"],
    },
    {
        "id": "shaoxing-gymfun", "photo": "14.jpg", "wordmark": ["GYMFUN"],
        "logo": None, "bg": (20, 24, 32),
    },
    {
        "id": "changzhou-guai", "photo": "08.jpg", "wordmark": ["GUAI GUAI", "POWER"],
        "logo": None, "bg": (20, 24, 32),
    },
    {
        "id": "tianjin-youyang", "photo": "06.jpg", "wordmark": ["TIANJIN", "YOUYANG"],
        "logo": None, "bg": (20, 24, 32),
    },
    {
        "id": "urumqi-smt", "photo": "09.jpg", "bg": (20, 24, 32),
        "wordmark": ["URUMQI", "LICHANG"],
    },
    {
        "id": "hefei-1est", "photo": "07.jpg", "wordmark": ["HEFEI", "1%EST"],
        "logo": None, "bg": (20, 24, 32),
    },
    {
        "id": "chongqing-zoe", "logo": REAL / "20200116055156_6884_sl.jpg", "bg": (0, 82, 56), "mode": "full",
        "wordmark": ["CHONGQING", "ZOE"],
    },
    {
        "id": "nanchang-binchen", "logo": REAL / "20200116075806_7465.jpg", "bg": (13, 13, 13), "mode": "full",
        "wordmark": ["NANCHANG", "BINCHEN"],
    },
    {
        "id": "shanghai-chuxin", "logo": REAL / "20200116080945_8761.jpg", "bg": PAPER,
        "wordmark": ["SHANGHAI", "CHUXIN"],
    },
]


def fit_font(draw, text, max_width, start, font_path=FONT_BOLD):
    size = start
    while size > 20:
        font = ImageFont.truetype(font_path, size)
        if draw.textlength(text, font=font) <= max_width:
            return font
        size -= 2
    return ImageFont.truetype(font_path, size)


def draw_badge(draw, label="WP"):
    draw.rectangle((34, 34, 34 + 57, 34 + 44), fill=RED)
    font = ImageFont.truetype(FONT_BLACK, 25)
    draw.text((34 + 28, 34 + 22), label, font=font, fill=WHITE, anchor="mm")
    font = ImageFont.truetype(FONT_BOLD, 12)
    draw.text((101, 43), "CHINA", font=font, fill=WHITE)
    draw.text((101, 59), "CERTIFIED PARTNER", font=font, fill=(255, 255, 255, 190))


def trim_logo(image, dark=False):
    # several WP China source files carry a 1-3 px gray scan border
    image = image.crop((4, 4, image.width - 4, image.height - 4))
    gray = image.convert("L")
    if dark:
        mask = gray.point(lambda p: 255 if p > 18 else 0)
    else:
        mask = gray.point(lambda p: 255 if p < 235 else 0)
    box = mask.getbbox()
    return image.crop(box) if box else image


def make_cover(v):
    width, height = 640, 480
    canvas = Image.new("RGB", (width, height), v["bg"])
    draw = ImageDraw.Draw(canvas, "RGBA")
    light = sum(v["bg"]) / 3 > 160
    num_fill = (18, 18, 18) if light else WHITE

    if v.get("logo") and v.get("mode") == "full":
        photo = ImageOps.exif_transpose(Image.open(v["logo"])).convert("RGB")
        photo = ImageOps.pad(photo, (width, height), method=Image.LANCZOS, color=v["bg"])
        canvas.paste(photo, (0, 0))
        draw_badge(draw)
        draw.text((width - 30, 38), f"{v['index']:02d}", font=ImageFont.truetype(FONT_BOLD, 20), fill=num_fill, anchor="ra")
    elif v.get("logo"):
        logo = ImageOps.exif_transpose(Image.open(v["logo"])).convert("RGB")
        logo = trim_logo(logo, dark=(v["bg"] == (13, 13, 13)))
        logo = ImageOps.contain(logo, (540, 330), Image.LANCZOS)
        if light:
            logo = ImageOps.expand(logo, border=1, fill=(222, 220, 210))
        canvas.paste(logo, ((width - logo.width) // 2, 62 + (340 - logo.height) // 2))
        draw_badge(draw)
        draw.text((width - 30, 38), f"{v['index']:02d}", font=ImageFont.truetype(FONT_BOLD, 20), fill=num_fill, anchor="ra")
        draw.line((34, 416, 140, 416), fill=RED, width=4)
        draw.text((34, 426), "WP CHINA / 2026", font=ImageFont.truetype(FONT_BOLD, 14), fill=(216, 38, 27) if light else WHITE)
    else:
        photo = Image.open(SRC / v["photo"]).convert("RGB")
        photo = ImageOps.pad(photo, (width, height), method=Image.LANCZOS, color=v["bg"])
        gray = ImageOps.grayscale(photo)
        navy = Image.new("RGB", canvas.size, (10, 18, 32))
        photo = Image.blend(Image.merge("RGB", (gray, gray, gray)), navy, 0.36)
        photo = ImageEnhance.Contrast(photo).enhance(1.18)
        dark = Image.new("RGBA", canvas.size, (5, 9, 18, 105))
        photo = Image.alpha_composite(photo.convert("RGBA"), dark).convert("RGB")
        canvas.paste(photo, (0, 0))

        draw_badge(draw)
        num = f"{v['index']:02d}"
        draw.text((width - 30, 38), num, font=ImageFont.truetype(FONT_BOLD, 20), fill=WHITE, anchor="ra")

        lines = v["wordmark"]
        sizes = [82, 82] if len(lines) == 2 else [92]
        if len(lines) == 2 and v["id"] in ("changzhou-guai", "tianjin-youyang", "nanchang-binchen"):
            sizes = [64, 64]
        y = height - 46 - sum(size + 4 for size in sizes)
        for text, size in zip(lines, sizes):
            font = fit_font(draw, text, width - 76, size)
            draw.text((38, y), text, font=font, fill=WHITE)
            y += font.size + 4

    # Official-style fine frame and bottom rule
    draw.line((34, height - 30, width - 34, height - 30), fill=(255, 255, 255, 90), width=1)
    draw.rectangle((0, 0, 6, height), fill=RED)
    out = ASSETS / "venues" / f"{v['id']}.jpg"
    canvas.save(out, "JPEG", quality=82, optimize=True, progressive=True)
    return out


def make_photo_gallery():
    out = ASSETS / "photo"
    out.mkdir(parents=True, exist_ok=True)
    picks = ["11.jpg", "04.jpg", "09.jpg", "12.jpg", "15.jpg", "00.jpg", "13.jpg", "03.jpg"]
    for i, name in enumerate(picks, 1):
        image = ImageOps.exif_transpose(Image.open(SRC / name)).convert("RGB")
        image = ImageOps.fit(image, (900, 600), Image.LANCZOS)
        image = ImageEnhance.Contrast(image).enhance(1.08)
        image = ImageEnhance.Color(image).enhance(0.9)
        image.save(out / f"p{i}.jpg", "JPEG", quality=78, optimize=True, progressive=True)


def make_qr(venue_id, payload):
    qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=8, border=3)
    qr.add_data(payload)
    qr.make(fit=True)
    image = qr.make_image(fill_color="#111111", back_color="#ffffff").convert("RGB")
    image = image.resize((480, 480), Image.NEAREST)
    out = ASSETS / "qr" / f"{venue_id}.png"
    image.save(out, optimize=True)
    return out


def main():
    for folder in ("venues", "photo", "qr", "wp"):
        (ASSETS / folder).mkdir(parents=True, exist_ok=True)
    for i, venue in enumerate(VENUES, 1):
        venue["index"] = i
        make_cover(venue)
    make_photo_gallery()

    logo = Image.open(WP / "logo.png").convert("RGB")
    logo = ImageOps.contain(logo, (640, 190), Image.LANCZOS)
    bg = Image.new("RGB", (640, 190), WHITE)
    bg.paste(logo, ((640 - logo.width) // 2, (190 - logo.height) // 2))
    bg.save(ASSETS / "wp" / "logo.jpg", "JPEG", quality=86, optimize=True)

    shutil.copyfile(WP / "wx.png", ASSETS / "wp" / "wpchina-qr.png")
    shutil.copyfile(WP / "logo.png", ASSETS / "wp" / "logo-original.png")


    share = Image.open(ASSETS / "venues" / "jiaxing-lixing.jpg").convert("RGB")
    share = ImageOps.fit(share, (500, 400), Image.LANCZOS)
    share.save(ASSETS / "share.jpg", "JPEG", quality=82, optimize=True)


if __name__ == "__main__":
    main()
    print("assets built")
