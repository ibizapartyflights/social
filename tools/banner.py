#!/usr/bin/env python3
"""Brand banner (Rubén 08/12/2026). Usage: python3 tools/banner.py W H out.jpg
Navy block with seal, name, tagline and slogan + 3 slanted photo tiles from Rubén's own photos (logos blurred, no faces) + cyan waves."""
import sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
W, H, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
NAVY, ORANGE, SAND, CYAN = (14, 23, 38), (232, 88, 42), (244, 227, 200), (79, 227, 255)
FB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'; FM = '/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
sc = H / 500
cv = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(cv)
# photos on the right, slanted tiles
srcs = [('assets/photos_ruben/2026-12-08/stage_open_air.jpg', (0.5, 0.42), [(200, 300, 300, 640), (940, 300, 1060, 640), (0, 520, 215, 640)]),
        ('assets/stills/crowd_pink_20.5.png', (0.5, 0.4), []),
        ('assets/stills/lasers_cyan_4.0.png', (0.5, 0.3), [(660, 500, 1080, 640)])]
x0 = int(W * 0.47); tw = (W - x0) // 3 + int(60 * sc); slant = int(70 * sc)
for i, (p, c, blur) in enumerate(srcs):
    im = Image.open(p).convert('RGB')
    if blur:
        bl = im.filter(ImageFilter.GaussianBlur(25)); m = Image.new('L', im.size, 0); md = ImageDraw.Draw(m)
        for b in blur: md.rounded_rectangle(b, 40, fill=255)
        im = Image.composite(bl, im, m.filter(ImageFilter.GaussianBlur(20)))
    im = ImageOps.fit(im, (tw, H), Image.LANCZOS, centering=c)
    xs = x0 + i * (tw - int(60 * sc))
    m = Image.new('L', (tw, H), 0); ImageDraw.Draw(m).polygon([(slant, 0), (tw, 0), (tw - slant, H), (0, H)], fill=255)
    if i == 2: ImageDraw.Draw(m).rectangle((tw - slant, 0, tw, H), fill=255)
    cv.paste(im, (xs, 0), m)
    if i < 2: d.line([(xs + tw, 0), (xs + tw - slant, H)], fill=NAVY, width=int(10 * sc))
# fade from navy into photos
g = Image.new('L', (W, 1), 0)
for x in range(W): g.putpixel((x, 0), int(255 * max(0, min(1, (x0 + 120 * sc - x) / (160 * sc)))))
cv = Image.composite(Image.new('RGB', (W, H), NAVY), cv, g.resize((W, H))); d = ImageDraw.Draw(cv)
# waves strip bottom-left
for k in range(3):
    pts = [(x, H - (30 + k * 26) * sc + 8 * sc * math.sin(x / (60 * sc) + k)) for x in range(0, int(x0 + 40 * sc), 4)]
    d.line(pts, fill=CYAN if k != 1 else ORANGE, width=max(3, int(6 * sc)))
# seal
S = int(250 * sc); seal = Image.open('assets/brand/perfil_sello_oscuro.png').convert('RGB').resize((S, S), Image.LANCZOS)
m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).ellipse((0, 0, S - 1, S - 1), fill=255)
sx, sy = int(40 * sc), int((H - S) / 2 - 30 * sc); cv.paste(seal, (sx, sy), m)
# text
tx = sx + S + int(30 * sc); maxw = x0 + int(40 * sc) - tx
def fit(t, f, s):
    while d.textlength(t, font=ImageFont.truetype(f, s)) > maxw: s -= 2
    return ImageFont.truetype(f, s)
f1 = fit('IBIZA PARTY', FB, int(86 * sc)); f2 = fit('FLIGHTS', FB, int(86 * sc))
y = int(95 * sc)
d.text((tx, y), 'IBIZA PARTY', font=f1, fill=SAND); y += int(f1.size * 0.98)
d.text((tx, y), 'FLIGHTS', font=f2, fill=ORANGE); y += int(f2.size * 1.05)
f3 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', int(24 * sc)); t3 = 'YOUR IBIZA DEAL HUNTERS'
w3 = d.textlength(t3, font=f3); d.rectangle((tx, y + 4 * sc, tx + w3 + 24 * sc, y + 44 * sc), fill=CYAN); d.text((tx + 12 * sc, y + 10 * sc), t3, font=f3, fill=NAVY)
y += int(70 * sc); f4 = fit('FLY + PARTY + HOTEL = IBIZA SORTED', FB, int(30 * sc))
d.text((tx, y), 'FLY + PARTY + HOTEL = ', font=f4, fill=SAND); w4 = d.textlength('FLY + PARTY + HOTEL = ', font=f4)
d.text((tx + w4, y), 'IBIZA SORTED', font=f4, fill=ORANGE)
cv.save(out, quality=95); print(out)
