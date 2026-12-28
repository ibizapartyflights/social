#!/usr/bin/env python3
"""Numbered list reel where some scenes show an event flyer (Rubén, 28/12/2026: NYE parties with original flyers).
Usage: python3 tools/flyer_tips_video.py spec.json out_dir   -> <name>_tiktok.mp4 (no audio)
spec: {name, chip, hook_big:[lines], hook_mid, hook_bg,
       scenes:[{title, sub, tag, bg, dur, flyer (optional path), crop (optional [l,t,r,b])}],
       end_big, end_mid, end_chip, end_bg}
Flyers: static, no zoom/Ken Burns; slide up by whole pixels. All text and flyers inside the TikTok safe zone
(x 40-860, y 280-1500). Check flyers before use: no close-up faces, nothing suggestive, no alcohol brands (crop them)."""
import sys, os, json, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = json.load(open(sys.argv[1])); D = sys.argv[2]; os.makedirs(D, exist_ok=True)
W, H = 1080, 1920
NIGHT, LIME, CYAN, WHITE, BLK = (4, 7, 46), (200, 255, 46), (56, 225, 255), (255, 255, 255), (0, 0, 0)
PB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
PM = '/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
F = ImageFont.truetype
X0, MW = 60, 790

def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def fit(d, text, path, size, maxw, maxl):
    while size > 34:
        f = F(path, size); ls = wrap(d, text, f, maxw)
        if len(ls) <= maxl and all(d.textlength(s, font=f) <= maxw for s in ls): return f, ls
        size -= 4
    f = F(path, size); return f, wrap(d, text, f, maxw)

def chip(d, x, y, text, bg, fg=BLK, size=30):
    f = F(MONO, size); w = d.textlength(text, font=f)
    d.rounded_rectangle((x, y, x + w + 28, y + size + 18), 8, fill=bg); d.text((x + 14, y + 7), text, font=f, fill=fg)
    return y + size + 18

def shade(top=True):
    g = Image.new('L', (1, H))
    for y in range(H): g.putpixel((0, y), int(150 * max(0.0, min(1.0, (1100 - y) / 700))))
    m = Image.new('RGBA', (W, H), NIGHT + (0,)); m.putalpha(g.resize((W, H))); return m

def seal(size):
    im = Image.open(os.path.join(ROOT, 'assets/brand/perfil_sello_oscuro.png')).convert('RGBA')
    return im.resize((size, size), Image.LANCZOS)

layers = []  # (bg_mp4, dur, static_png, slide_png)
# hook
a = shade(); d = ImageDraw.Draw(a); y = chip(d, X0, 300, spec['chip'], LIME) + 26
f = F(PB, 118)
while any(d.textlength(l, font=f) > MW for l in spec['hook_big']): f = F(PB, f.size - 4)
for ln in spec['hook_big']:
    d.text((X0, y), ln, font=f, fill=WHITE, stroke_width=6, stroke_fill=BLK); y += int(f.size * 1.05)
fm, ls = fit(d, spec['hook_mid'], PB, 52, MW, 3)
for ln in ls: d.text((X0, y + 10), ln, font=fm, fill=LIME, stroke_width=4, stroke_fill=BLK); y += int(fm.size * 1.25)
p = os.path.join(D, 'h.png'); a.save(p); layers.append((spec['hook_bg'], spec.get('hook_dur', 2.3), p, None))
# scenes
N = len(spec['scenes'])
for k, s in enumerate(spec['scenes']):
    a = shade(); d = ImageDraw.Draw(a)
    for i in range(N):  # progress bars below TikTok search bar
        x = X0 + i * (MW // N); d.rounded_rectangle((x, 290, x + MW // N - 12, 298), 4, fill=LIME if i <= k else (150, 150, 170))
    num = F(PB, 120); d.text((X0, 318), f'{k + 1:02d}', font=num, fill=(0, 0, 0, 0), stroke_width=4, stroke_fill=LIME)
    nx = X0 + int(d.textlength(f'{k + 1:02d}', font=num)) + 28
    chip(d, nx, 345, s['tag'], CYAN, size=28)
    ft, _ = fit(d, s['title'], PB, 80, MW - (nx - X0), 1); d.text((nx, 395), s['title'], font=ft, fill=WHITE, stroke_width=5, stroke_fill=BLK)
    y = 500
    if s.get('flyer'):
        fs, ls = fit(d, s['sub'], PM, 40, MW, 2)
    else:
        fs, ls = fit(d, s['sub'], PB, 58, MW, 6); y = 560
    for ln in ls: d.text((X0, y), ln, font=fs, fill=WHITE, stroke_width=4, stroke_fill=BLK); y += int(fs.size * 1.3)
    sp = None
    if s.get('flyer'):
        im = Image.open(s['flyer']).convert('RGB')
        if s.get('crop'): im = im.crop(tuple(s['crop']))
        top = y + 24; maxh = 1480 - top
        sc = min(MW / im.width, maxh / im.height); im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
        b = Image.new('RGBA', (W, H), (0, 0, 0, 0)); x = X0 + (MW - im.width) // 2
        sh = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((30, 30, im.width + 30, im.height + 30), fill=(0, 0, 0, 170))
        sh = sh.filter(ImageFilter.GaussianBlur(14)); b.alpha_composite(sh, (x - 22, top - 18))
        ImageDraw.Draw(b).rectangle((x - 6, top - 6, x + im.width + 5, top + im.height + 5), fill=WHITE)
        b.paste(im, (x, top)); sp = os.path.join(D, f'f{k}.png'); b.save(sp)
    p = os.path.join(D, f's{k}.png'); a.save(p); layers.append((s['bg'], s['dur'], p, sp))
# end
a = shade(); d = ImageDraw.Draw(a); sl = seal(170); a.paste(sl, (X0, 300), sl); y = 500
fb, ls = fit(d, spec['end_big'], PB, 120, MW, 2)
for ln in ls: d.text((X0, y), ln, font=fb, fill=LIME, stroke_width=6, stroke_fill=BLK); y += int(fb.size * 1.05)
fm, ls = fit(d, spec['end_mid'], PB, 50, MW, 4)
for ln in ls: d.text((X0, y + 10), ln, font=fm, fill=WHITE, stroke_width=4, stroke_fill=BLK); y += int(fm.size * 1.25)
y = chip(d, X0, y + 40, spec['end_chip'], WHITE, size=28); d.text((X0, y + 18), '@ibizapartyflights', font=F(PM, 38), fill=CYAN, stroke_width=3, stroke_fill=BLK)
p = os.path.join(D, 'e.png'); a.save(p); layers.append((spec['end_bg'], spec.get('end_dur', 2.6), p, None))

none = os.path.join(D, 'none.png'); Image.new('RGBA', (W, H), (0, 0, 0, 0)).save(none)
args = ['ffmpeg', '-v', 'error', '-y']; fc = []
for k, (bg, dur, st, fl) in enumerate(layers):
    args += ['-t', str(dur), '-i', bg]
    for o in (st, fl or none): args += ['-loop', '1', '-framerate', '30', '-t', str(dur), '-i', o]
    b = 3 * k
    fc.append(f"[{b}:v]fps=30,setpts=PTS-STARTPTS,scale=1080:1920,format=yuv420p,setsar=1[r{k}];"
              f"[r{k}][{b + 2}:v]overlay=x=0:y='max(0\\,120-trunc(n*120/9))'[q{k}];"   # flyer slides up, frame 0 already visible
              f"[q{k}][{b + 1}:v]overlay=0:0,format=yuv420p[s{k}]")
fc.append(''.join(f'[s{k}]' for k in range(len(layers))) + f'concat=n={len(layers)}:v=1:a=0[out]')
args += ['-filter_complex', ';'.join(fc), '-map', '[out]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
         '-pix_fmt', 'yuv420p', '-r', '30', '-movflags', '+faststart', os.path.join(D, spec['name'] + '_tiktok.mp4')]
subprocess.run(args, check=True); print('done', spec['name'], sum(l[1] for l in layers))
