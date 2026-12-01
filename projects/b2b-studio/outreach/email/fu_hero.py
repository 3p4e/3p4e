#!/usr/bin/env python3
"""Hero image for the follow-up email: the company's page still (16:9), darkened toward the bottom, a gold play button and a
label "PRIVATE PAGE · <COMPANY>" (localised). 1136x640 (2x for a 568 px slot).  fu_hero.py <src.jpg> <out.jpg> <lang> "<company>" """
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, out, lang, name = sys.argv[1:5]
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../brand/fonts")
LBL = {"en": "PRIVATE PAGE", "mk": "ПРИВАТНА СТРАНИЦА", "sr": "PRIVATNA STRANICA", "sq": "FAQE PRIVATE"}[lang]
W, H = 1136, 640
im = Image.open(src).convert("RGB"); s = max(W / im.width, H / im.height)
im = im.resize((int(im.width * s + 1), int(im.height * s + 1)), Image.LANCZOS)
im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
g = Image.new("L", (1, H)); [g.putpixel((0, y), int(215 * max(0, (y / H - 0.35) / 0.65) ** 1.4)) for y in range(H)]
im = Image.composite(Image.new("RGB", (W, H), (11, 11, 13)), im, g.resize((W, H)))
d = ImageDraw.Draw(im, "RGBA"); cx, cy, r = W // 2, int(H * 0.44), 62
sh = Image.new("RGBA", (W, H)); ImageDraw.Draw(sh).ellipse([cx - r - 6, cy - r + 4, cx + r + 6, cy + r + 14], fill=(0, 0, 0, 120))
im.paste(sh.filter(ImageFilter.GaussianBlur(14)), (0, 0), sh.filter(ImageFilter.GaussianBlur(14)))
d = ImageDraw.Draw(im, "RGBA"); d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(242, 193, 78, 245))
d.polygon([(cx - r * .28, cy - r * .42), (cx - r * .28, cy + r * .42), (cx + r * .46, cy)], fill=(11, 11, 13, 255))
f1 = ImageFont.truetype(f"{F}/Oswald-600.ttf", 30); f2 = ImageFont.truetype(f"{F}/Oswald-700.ttf", 46)
d.text((48, H - 118), LBL, font=f1, fill=(242, 193, 78, 255))
nm = name.upper()
while d.textlength(nm, font=f2) > W - 96 and f2.size > 26: f2 = ImageFont.truetype(f"{F}/Oswald-700.ttf", f2.size - 2)
d.text((48, H - 80), nm, font=f2, fill=(245, 245, 247, 255))
im.save(out, quality=86, optimize=True, progressive=True)
