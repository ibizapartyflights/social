#!/usr/bin/env python3
"""TikTok/IG edit of a Leonardo/Hailuo 4-scene clip made by Rubén ("Me in December vs my brain in December").
Usage: python3 tools/leonardo_dec_video.py src.mp4 out_dir [music.wav]
Cuts are fixed for the 2026-12-02 clip (2.5 / 4.917 / 7.583 / 10.125 s). Text sits in the TikTok safe zone
(y 260-1300, x 70-900): nothing under the caption/buttons. End card = brand seal, no AI wording on screen."""
import sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src, D = sys.argv[1], sys.argv[2]; music = sys.argv[3] if len(sys.argv) > 3 else None
os.makedirs(D, exist_ok=True)
W, H = 1080, 1920
LIME, CYAN, INK, BLK, NIGHT = (200, 255, 46), (56, 225, 255), (255, 255, 255), (0, 0, 0), (4, 7, 46)
PB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
F = ImageFont.truetype

def chip(d, x, y, text, bg=LIME, fg=BLK, size=36):
    f = F(MONO, size); w = d.textlength(text, font=f)
    d.rectangle((x, y, x + w + 32, y + size + 18), fill=bg); d.text((x + 16, y + 6), text, font=f, fill=fg); return y + size + 18

def big(d, x, y, lines, size=118, maxw=830):
    for txt, col in lines:
        s = size; f = F(PB, s)
        while d.textlength(txt, font=f) > maxw: s -= 4; f = F(PB, s)
        d.text((x + 4, y + 8), txt, font=f, fill=BLK, stroke_width=8, stroke_fill=BLK)   # drop shadow
        d.text((x, y), txt, font=f, fill=col, stroke_width=8, stroke_fill=BLK)
        y += int(s * 1.02)
    return y

def tick(d, x, y, s=86):
    d.rounded_rectangle((x, y, x + s, y + s), 14, fill=LIME, outline=BLK, width=6)
    d.line([(x + s * .22, y + s * .52), (x + s * .43, y + s * .72), (x + s * .80, y + s * .28)], fill=BLK, width=13, joint='curve')

def small(d, x, y, txt, col=INK, size=46):
    f = F(PB, size); d.text((x, y), txt, font=f, fill=col, stroke_width=6, stroke_fill=BLK)

def layer(name, fn):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); fn(d, im); im.save(f'{D}/{name}.png')

X = 70
layer('t0', lambda d, im: (chip(d, X, 300, 'IBIZA 2027 · POV'), big(d, X, 380, [('ME IN', INK), ('DECEMBER:', INK)])))
layer('t1', lambda d, im: (chip(d, X, 300, 'IBIZA SPAIN · GIRLS HOLIDAY'), big(d, X, 380, [('MY BRAIN IN', LIME), ('DECEMBER:', LIME)])))
def boat(d, im):
    tick(d, X, 420); big(d, X + 115, 405, [('BOAT DAY', INK)], size=110, maxw=720)
    small(d, X, 560, 'Turquoise water, zero rain', CYAN)
layer('t2', boat)
def club(d, im):
    tick(d, X, 300); big(d, X + 115, 285, [('OPENING', INK)], size=110, maxw=720); big(d, X, 405, [('SEASON', INK)], size=110)
    small(d, X, 545, 'Ibiza opening dates 2027: not out yet', CYAN, 42)
layer('t3', club)
layer('t4', lambda d, im: (big(d, X, 380, [('BACK TO', INK), ('REALITY…', LIME)]), small(d, X, 640, 'Only one cure: Ibiza 2027', CYAN)))
def end(d, im):
    seal = Image.open(os.path.join(ROOT, 'assets/brand/perfil_sello_oscuro.png')).convert('RGBA').resize((300, 300), Image.LANCZOS)
    m = Image.new('L', (300, 300), 0); ImageDraw.Draw(m).ellipse((0, 0, 299, 299), fill=255); seal.putalpha(m)
    im.alpha_composite(seal, ((W - 300) // 2, 280))
    f = F(PB, 104); y = 640
    for t, c in [("WHO'S COMING", INK), ('IN 2027?', LIME)]:
        w = d.textlength(t, font=f); d.text(((W - w) / 2 + 4, y + 8), t, font=f, fill=BLK, stroke_width=8, stroke_fill=BLK)
        d.text(((W - w) / 2, y), t, font=f, fill=c, stroke_width=8, stroke_fill=BLK); y += 108
    f2 = F(PB, 50); t = 'Tag them below'; w = d.textlength(t, font=f2); d.text(((W - w) / 2, y + 30), t, font=f2, fill=CYAN, stroke_width=6, stroke_fill=BLK)
    f3 = F(MONO, 34); t = 'IBIZA PARTY FLIGHTS · YOUR IBIZA DEAL HUNTERS'; w = d.textlength(t, font=f3)
    d.rectangle(((W - w) / 2 - 16, y + 130, (W + w) / 2 + 16, y + 130 + 52), fill=LIME); d.text(((W - w) / 2, y + 136), t, font=f3, fill=BLK)
    f4 = F(PB, 44); t = '@ibizapartyflights'; w = d.textlength(t, font=f4); d.text(((W - w) / 2, y + 210), t, font=f4, fill=INK, stroke_width=5, stroke_fill=BLK)
layer('t5', end)

# segments: (src start, dur) ; last = end card on brand background
seg = [(0.0, 2.5), (2.55, 2.35), (4.95, 2.6), (7.62, 2.5), (0.6, 1.5)]
bg_end = f'{D}/endbg.mp4'
subprocess.run(['python3', os.path.join(ROOT, 'tools/kinetic_bg.py'), 'sun', 'lime', '2.8', bg_end], check=True, stdout=subprocess.DEVNULL)
args = ['ffmpeg', '-v', 'error', '-y']
for ss, du in seg: args += ['-ss', str(ss), '-t', str(du), '-i', src]
args += ['-i', bg_end]
for k in range(6): args += ['-loop', '1', '-t', '3', '-i', f'{D}/t{k}.png']
fc = []
for k, (ss, du) in enumerate(seg):
    fc.append(f'[{k}:v]fps=30,scale=-2:1920:flags=lanczos,crop=1080:1920,setsar=1,trim=duration={du},setpts=PTS-STARTPTS[v{k}]')
fc.append('[5:v]fps=30,setsar=1,trim=duration=2.8,setpts=PTS-STARTPTS[v5]')
for k in range(6):
    dur = seg[k][1] if k < 5 else 2.8
    # frame 0 text already visible; later scenes slide in 60 px over 5 frames (integer px)
    xexpr = '0' if k == 0 else "'if(lt(n,5),-60+12*n,0)'"
    fc.append(f'[{6 + k}:v]fps=30,trim=duration={dur},setpts=PTS-STARTPTS,format=rgba[o{k}]')
    fc.append(f'[v{k}][o{k}]overlay=x={xexpr}:y=0:shortest=1,format=yuv420p[s{k}]')
fc.append(''.join(f'[s{k}]' for k in range(6)) + 'concat=n=6:v=1:a=0[out]')
out = f'{D}/reel_brainxmas_tiktok.mp4'
subprocess.run(args + ['-filter_complex', ';'.join(fc), '-map', '[out]', '-an', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow',
                       '-pix_fmt', 'yuv420p', '-r', '30', '-movflags', '+faststart', out], check=True)
print('done', out)
