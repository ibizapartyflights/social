#!/usr/bin/env python3
"""3-panel vertical collage (Rubén 08/12/2026) + eye-catching stacked title: gradient fill, black outline,
3D extrusion in deep blue, slight tilt. Text kept in TikTok safe zone (y 280-1500, x 40-860).
Logos / club screen text covered with a soft blur (boxes).
Usage: python3 tools/collage_still.py spec.json out.jpg
spec: {"panels": [[path, y0_after_scaling_to_1080_wide], x3], "blur": [[x0,y0,x1,y1], ...],
       "lines": [[text, [r,g,b], [r,g,b]], ...]  (top->bottom gradient per line), "extrude": [r,g,b], "outline": [r,g,b]}"""
import sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
spec = json.load(open(sys.argv[1])); out = sys.argv[2]
W, H = 1080, 1920
F = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
def band(p, y0, h=640):
    im = Image.open(p).convert('RGB'); im = im.resize((1080, round(im.height * 1080 / im.width)), Image.LANCZOS)
    return im.crop((0, y0, 1080, y0 + h))
cv = Image.new('RGB', (W, H))
for k, (p, y0) in enumerate(spec['panels']): cv.paste(band(p, y0), (0, k * 640))
if spec.get('blur'):
    bl = cv.filter(ImageFilter.GaussianBlur(30)); m = Image.new('L', (W, H), 0); md = ImageDraw.Draw(m)
    for b in spec['blur']: md.rounded_rectangle(b, 60, fill=255)
    cv = Image.composite(bl, cv, m.filter(ImageFilter.GaussianBlur(25)))
d = ImageDraw.Draw(cv)
for y in (640, 1280): d.rectangle((0, y - 4, W, y + 4), fill=(0, 0, 0))
lines = spec['lines']
EX = tuple(spec.get('extrude', [10, 26, 143])); OL = tuple(spec.get('outline', [0, 0, 0]))  # extrusion / outline colours
s = 200
while max(d.textlength(t, font=ImageFont.truetype(F, s)) for t, _, _ in lines) > 740: s -= 4
f = ImageFont.truetype(F, s); lh = int(s * 1.02)
T = Image.new('RGBA', (1000, lh * len(lines) + 80), (0, 0, 0, 0))
for i, (t, c1, c2) in enumerate(lines):
    td = ImageDraw.Draw(T); w = td.textlength(t, font=f); x = (1000 - w) / 2; y = 20 + i * lh
    for k in range(16, 0, -2): td.text((x + k, y + k), t, font=f, fill=EX, stroke_width=12, stroke_fill=EX)  # 3D extrusion
    td.text((x, y), t, font=f, fill=OL, stroke_width=12, stroke_fill=OL)
    m = Image.new('L', T.size, 0); ImageDraw.Draw(m).text((x, y), t, font=f, fill=255)
    g = Image.new('RGBA', T.size)
    gd = ImageDraw.Draw(g); top, bot = y + s * 0.2, y + s * 1.05
    for yy in range(T.size[1]):
        u = min(1, max(0, (yy - top) / (bot - top))); gd.line([(0, yy), (1000, yy)], fill=tuple(int(c1[j] + (c2[j] - c1[j]) * u) for j in range(3)) + (255,))
    T.paste(g, (0, 0), m)
    hl = Image.new('L', T.size, 0); ImageDraw.Draw(hl).rectangle((0, y + s * 0.18, 1000, y + s * 0.36), fill=70)  # glossy highlight
    hl = Image.composite(hl, Image.new('L', T.size, 0), m); T.paste(Image.new('RGBA', T.size, (255, 255, 255, 255)), (0, 0), hl)
T = T.rotate(4, resample=Image.BICUBIC, expand=True)
cx, cy = 450, 890
cv.paste(T, (int(cx - T.width / 2), int(cy - T.height / 2)), T)
cv.save(out, quality=94); print(out, s)
