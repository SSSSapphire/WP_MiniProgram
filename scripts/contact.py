import os
from PIL import Image, ImageDraw

covers = [Image.open(f"assets/covers/{i:02d}.jpg").convert("RGB") for i in range(1, 9)]
cw, ch = 480, 360
sheet = Image.new("RGB", (cw * 2, ch * 4), "#222222")
for i, im in enumerate(covers):
    im = im.resize((cw, ch), Image.LANCZOS)
    sheet.paste(im, ((i % 2) * cw, (i // 2) * ch))
sheet.save("assets/_candidates/covers_sheet.jpg", quality=85)

gals = [Image.open(f"assets/gallery/g{i:02d}.jpg").convert("RGB") for i in range(1, 11)]
gw, gh = 360, 248
gsheet = Image.new("RGB", (gw * 5, gh * 2), "#222222")
for i, im in enumerate(gals):
    im = im.resize((gw, gh), Image.LANCZOS)
    gsheet.paste(im, ((i % 5) * gw, (i // 5) * gh))
gsheet.save("assets/_candidates/gallery_sheet.jpg", quality=85)
print("ok")
