#!/usr/bin/env python3
"""Reference-style still (Rubén 08/12/2026): 3 full-width stacked photos + tall condensed yellow words, one per line, centred.
Condensed look = Poppins Bold squeezed horizontally. Text kept in TikTok safe zone (y 280-1500, x 40-860).
Usage: python3 tools/collage_condensed.py spec.json out.jpg
spec: {"panels": [[path, y0_after_scaling_to_1080_wide, h], ...], "blur": [[x0,y0,x1,y1]], "words": ["IBIZA", ...], "colour": [r,g,b]}"""
import sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
spec = json.load(open(sys.argv[1])); out = sys.argv[2]
W, H = 1080, 1920; F = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
cv = Image.new('RGB', (W, H)); y = 0
for p, y0, h in spec['panels']:
    im = Image.open(p).convert('RGB'); im = im.resize((1080, round(im.height * 1080 / im.width)), Image.LANCZOS)
    cv.paste(im.crop((0, y0, 1080, y0 + h)), (0, y)); y += h
if spec.get('blur'):
    bl = cv.filter(ImageFilter.GaussianBlur(30)); m = Image.new('L', (W, H), 0); md = ImageDraw.Draw(m)
    for b in spec['blur']: md.rounded_rectangle(b, 60, fill=255)
    cv = Image.composite(bl, cv, m.filter(ImageFilter.GaussianBlur(25)))
words = spec['words']; col = tuple(spec.get('colour', [255, 196, 46]))
top, bot, SQ = 560, 1480, 0.58
lh = (bot - top) / len(words); size = int(lh * 1.38)
f = ImageFont.truetype(F, size)
for i, wd in enumerate(words):
    T = Image.new('RGBA', (2400, int(size * 1.4)), (0, 0, 0, 0)); d = ImageDraw.Draw(T)
    d.text((40, 0), wd, font=f, fill=col + (255,)); bb = T.getbbox(); T = T.crop(bb)
    w = int(T.width * SQ); T = T.resize((w, T.height), Image.LANCZOS)
    if w > 800: T = T.resize((800, int(T.height * 800 / w)), Image.LANCZOS)
    x = int(450 - T.width / 2); yy = int(top + i * lh + (lh - T.height) / 2)
    sh = Image.new('RGBA', T.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 150), (0, 0), T.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(10))
    cv.paste(sh, (x + 4, yy + 8), sh); cv.paste(T, (x, yy), T)
cv.save(out, quality=94); print(out)
