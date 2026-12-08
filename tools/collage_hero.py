#!/usr/bin/env python3
"""3 equal stacked panels (640 px each) + hero title with hierarchy (Rubén 08/12/2026):
big gradient word / smaller white line / big gradient word, dark outline, 3D extrusion, warm glow, slight tilt.
Text in TikTok safe zone (y 280-1500, x 40-860). Per-panel: optional bottom/top fade to dark (hides faces), blur boxes.
Usage: python3 tools/collage_hero.py spec.json out.jpg
spec: {"panels":[{"src","y0","fade_bottom":px,"fade_top":px}], "blur":[[x0,y0,x1,y1]],
       "lines":[{"t","size","c1","c2"}], "cy": centre y of the title}"""
import sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sp = json.load(open(sys.argv[1])); out = sys.argv[2]
W, H, PH = 1080, 1920, 640; F = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
cv = Image.new('RGB', (W, H))
for k, p in enumerate(sp['panels']):
    im = Image.open(p['src']).convert('RGB'); im = im.resize((1080, round(im.height * 1080 / im.width)), Image.LANCZOS)
    band = im.crop((0, p['y0'], 1080, p['y0'] + PH))
    for key, rng in (('fade_bottom', lambda n: range(PH - n, PH)), ('fade_top', lambda n: range(0, n))):
        n = p.get(key, 0)
        if n:
            m = Image.new('L', (1, PH), 0)
            for y in rng(n): m.putpixel((0, y), int(235 * ((y - (PH - n)) / n if key == 'fade_bottom' else 1 - y / n)))
            band = Image.composite(Image.new('RGB', band.size, (8, 4, 16)), band, m.resize(band.size))
    cv.paste(band, (0, k * PH))
if sp.get('blur'):
    bl = cv.filter(ImageFilter.GaussianBlur(30)); m = Image.new('L', (W, H), 0); md = ImageDraw.Draw(m)
    for b in sp['blur']: md.rounded_rectangle(b, 60, fill=255)
    cv = Image.composite(bl, cv, m.filter(ImageFilter.GaussianBlur(25)))
# title
d0 = ImageDraw.Draw(cv); rows = []
for L in sp['lines']:
    s = L['size']
    while d0.textlength(L['t'], font=ImageFont.truetype(F, s)) > 780: s -= 4
    rows.append((L, ImageFont.truetype(F, s), s))
TH = sum(int(s * 1.0) for _, _, s in rows) + 60
T = Image.new('RGBA', (1000, TH), (0, 0, 0, 0)); y = 20
OL, EX = (30, 8, 30), (120, 20, 70)
for L, f, s in rows:
    td = ImageDraw.Draw(T); w = td.textlength(L['t'], font=f); x = (1000 - w) / 2
    if L.get('c2'):
        for k in range(int(s * .09), 0, -2): td.text((x + k, y + k), L['t'], font=f, fill=EX, stroke_width=int(s * .06), stroke_fill=EX)
    td.text((x, y), L['t'], font=f, fill=OL, stroke_width=int(s * .06), stroke_fill=OL)
    m = Image.new('L', T.size, 0); ImageDraw.Draw(m).text((x, y), L['t'], font=f, fill=255)
    c1, c2 = tuple(L['c1']), tuple(L.get('c2') or L['c1'])
    g = Image.new('RGBA', T.size); gd = ImageDraw.Draw(g); top, bot = y + s * .22, y + s * 1.02
    for yy in range(T.size[1]):
        u = min(1, max(0, (yy - top) / (bot - top))); gd.line([(0, yy), (1000, yy)], fill=tuple(int(c1[j] + (c2[j] - c1[j]) * u) for j in range(3)) + (255,))
    T.paste(g, (0, 0), m); y += int(s * 1.0)
glow = Image.new('RGBA', T.size, (0, 0, 0, 0)); glow.paste((255, 120, 40, 120), (0, 0), T.split()[3]); glow = glow.filter(ImageFilter.GaussianBlur(28))
T = Image.alpha_composite(glow, T).rotate(sp.get('rot', 3), resample=Image.BICUBIC, expand=True)
cv.paste(T, (int(450 - T.width / 2), int(sp.get('cy', 1000) - T.height / 2)), T)
cv.save(out, quality=94); print(out)
