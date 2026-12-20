#!/usr/bin/env python3
"""Close-up insert for the "Santa reads the letter" clip (Rubén, 20/12/2026).
Own graphic: cream letter on warm candle-lit background, the given photo paper-clipped at the top,
handwritten text appears word by word (write-on). No zoom / Ken Burns. 1080x1920, 30 fps, no audio.
Text kept inside TikTok's safe zone (y 280-1500, x 40-860).
Usage: python3 tools/santa_letter_insert.py photo.jpg out.mp4 [seconds=5.5] [lang=es|en]"""
import sys, subprocess, random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

photo, out = sys.argv[1], sys.argv[2]
dur = float(sys.argv[3]) if len(sys.argv) > 3 else 5.5
lang = sys.argv[4] if len(sys.argv) > 4 else 'es'
W, H, FPS = 1080, 1920, 30; N = int(round(dur * FPS))
SCRIPT = '/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyrechorus-mediumitalic.otf'
TXT = {'es': ('Querido Papá Noel:', 'Todo lo que quiero en Navidad es siempre el amor de los míos.'),
       'en': ('Dear Santa,', 'All I want this Christmas is the love of my people, always.')}[lang]
INK = (38, 32, 70)
random.seed(7)

# background: warm candle-lit desk (radial glow, dark wood tones)
bg = Image.new('RGB', (W, H), (40, 22, 14)); px = bg.load()
for y in range(0, H, 2):
    for x in range(0, W, 2):
        d = math.hypot((x - 540) / 900, (y - 900) / 1200)
        k = max(0.0, 1 - d)
        c = (int(40 + 120 * k), int(22 + 70 * k), int(14 + 30 * k))
        for dy in (0, 1):
            for dx in (0, 1):
                if x + dx < W and y + dy < H: px[x + dx, y + dy] = c
dw = ImageDraw.Draw(bg)
for i in range(0, H, 9):  # wood grain
    a = 10 + int(8 * math.sin(i * 0.07))
    dw.line((0, i, W, i + int(12 * math.sin(i * 0.013))), fill=(a + 30, a + 14, a + 6), width=1)
bg = bg.filter(ImageFilter.GaussianBlur(2))

# paper
PX0, PY0, PX1, PY1 = 60, 250, 1020, 1660
paper = Image.new('RGBA', (PX1 - PX0, PY1 - PY0), (246, 236, 214, 255)); pd = ImageDraw.Draw(paper)
for _ in range(9000):
    x, y = random.randrange(paper.width), random.randrange(paper.height); t = random.randint(-14, 6)
    pd.point((x, y), fill=(246 + t // 2, 236 + t, 214 + t, 255))
for y in range(574, paper.height - 60, 108):  # faint ruled lines
    pd.line((60, y, paper.width - 60, y), fill=(214, 200, 182, 255), width=2)
shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(shadow).rectangle((PX0 + 14, PY0 + 22, PX1 + 14, PY1 + 22), fill=(0, 0, 0, 150))
base = Image.alpha_composite(bg.convert('RGBA'), shadow.filter(ImageFilter.GaussianBlur(18)))
base.alpha_composite(paper, (PX0, PY0))

# photo print with white border, slight tilt, paperclip
ph = Image.open(photo).convert('RGB'); ph = ImageOps.exif_transpose(ph)
ph = ImageOps.fit(ph, (620, 465), Image.LANCZOS)
pr = Image.new('RGBA', (ph.width + 36, ph.height + 36), (252, 252, 250, 255)); pr.paste(ph, (18, 18))
pr = pr.rotate(-3.5, resample=Image.BICUBIC, expand=True)
ps = Image.new('RGBA', pr.size, (0, 0, 0, 0)); ps.putalpha(pr.split()[3].point(lambda a: 120 if a else 0))
PXP, PYP = 150, 285
base.alpha_composite(ps.filter(ImageFilter.GaussianBlur(10)), (PXP + 10, PYP + 14))
base.alpha_composite(pr, (PXP, PYP))
cd = ImageDraw.Draw(base)  # paperclip (silver loops)
cx, cy = PXP + 120, PYP - 30
for w_, col in ((9, (120, 120, 128)), (5, (214, 216, 222))):
    cd.rounded_rectangle((cx, cy, cx + 44, cy + 140), 22, outline=col, width=w_)
    cd.rounded_rectangle((cx + 10, cy + 18, cx + 34, cy + 112), 12, outline=col, width=w_)

# text layout (wrap within x 110..850)
f_head = ImageFont.truetype(SCRIPT, 92); f_body = ImageFont.truetype(SCRIPT, 96)
words = TXT[1].split(); lines, cur = [], ''
for w_ in words:
    t = (cur + ' ' + w_).strip()
    if cd.textlength(t, font=f_body) > 730 and cur: lines.append(cur); cur = w_
    else: cur = t
lines.append(cur)
tokens = [(TXT[0], f_head, 110, 830)]  # header as one token
y = 930
for ln in lines:
    x = 120
    for w_ in ln.split():
        tokens.append((w_, f_body, x, y)); x += cd.textlength(w_ + ' ', font=f_body)
    y += 108
base_rgb = base.convert('RGB')

p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out],
                     stdin=subprocess.PIPE)
start, step = 0.25, (dur * 0.68) / len(tokens)  # all words written by ~70 % of the clip
for f in range(N):
    t = f / FPS; fr = base_rgb.copy(); d = ImageDraw.Draw(fr)
    for i, (w_, fo, x, yy) in enumerate(tokens):
        k = (t - start - i * step) / 0.18
        if k <= 0: continue
        if k >= 1: d.text((x, yy), w_, font=fo, fill=INK)
        else:  # write-on: reveal left to right
            tw = int(d.textlength(w_, font=fo)) + 20
            layer = Image.new('RGBA', (tw, 160), (0, 0, 0, 0)); ImageDraw.Draw(layer).text((0, 10), w_, font=fo, fill=INK + (255,))
            layer = layer.crop((0, 0, max(1, int(tw * k)), 160)); fr.paste(layer, (int(x), yy - 10), layer)
    # candle flicker: tiny brightness wobble on a warm vignette (no camera move)
    p.stdin.write(fr.tobytes())
p.stdin.close(); p.wait(); print('done', out)
