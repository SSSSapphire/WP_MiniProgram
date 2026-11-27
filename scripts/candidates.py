import os
import urllib.request
from PIL import Image, ImageDraw

IDS = [
    "1534438327276-14e5300c3a48",
    "1571902943202-507ec2618e8f",
    "1517836357463-d25dfeac3438",
    "1581009146145-b5ef050c2e1e",
    "1526506118085-60ce8714f8c5",
    "1599058917212-d750089bc07e",
    "1583454110551-21f2fa2afe61",
    "1540497077202-7c8a3999166f",
    "1558611848-73f7eb4001a1",
    "1534258936925-c58bed479fcb",
    "1590487988256-9ed24133863e",
    "1605296867304-46d5465a13f1",
    "1526401485004-46910ecc8e51",
    "1517963879433-6ad2b056d712",
    "1593079831268-3381b0db4a77",
    "1574680096145-d05b474e2155",
]

os.makedirs("assets/_candidates", exist_ok=True)
thumbs = []
for i, pid in enumerate(IDS):
    path = f"assets/_candidates/{i:02d}.jpg"
    if not os.path.exists(path):
        url = f"https://images.unsplash.com/photo-{pid}?auto=format&fit=crop&w=700&q=70"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=30).read()
        open(path, "wb").write(data)
    im = Image.open(path).convert("RGB")
    im.thumbnail((320, 240))
    thumbs.append((i, pid, im.copy()))

cols, rows = 4, 4
cw, ch = 360, 290
sheet = Image.new("RGB", (cols * cw, rows * ch), "#111111")
d = ImageDraw.Draw(sheet)
for i, pid, im in thumbs:
    x = (i % cols) * cw
    y = (i // cols) * ch
    sheet.paste(im, (x + 20, y + 20))
    d.text((x + 20, y + 255), f"{i:02d}  {pid}", fill="white")
sheet.save("assets/_candidates/sheet.jpg", quality=90)
print(sheet.size)
