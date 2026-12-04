#!/usr/bin/env python3
"""Rubén's Leonardo/Hailuo clip "It's Friday and my body knows it" (girl dancing joyfully, not suggestive) + timed captions + brand end card.
Usage: python3 tools/leonardo_friday.py src.mp4 out_dir name [music.wav]
Source 768x1344, 10.1 s -> first 9.0 s, lanczos to 1080x1920, no zoom, AI audio dropped.
Captions (safe zone y 230-760, x<930): 0-3.2 hook (visible from frame 0), 3.2-6.2 "NEXT FRIDAY: IBIZA 2027", 6.2-9.0 opening dates not out yet.
End card 2.8 s. No AI wording on screen (label it in the app)."""
import sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src, D, name = sys.argv[1], sys.argv[2], sys.argv[3]; music = sys.argv[4] if len(sys.argv) > 4 else None
os.makedirs(D, exist_ok=True)
W, H = 1080, 1920
LIME, CYAN, INK, BLK = (200, 255, 46), (56, 225, 255), (255, 255, 255), (0, 0, 0)
PB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
F = ImageFont.truetype
END = 2.8

im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
S = 420
seal = Image.open(os.path.join(ROOT, 'assets/brand/perfil_sello_oscuro.png')).convert('RGBA').resize((S, S), Image.LANCZOS)
m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).ellipse((0, 0, S - 1, S - 1), fill=255); seal.putalpha(m)
im.alpha_composite(seal, ((W - S) // 2, 260))
y = 740
for t, c in [('IBIZA', INK), ('PARTY FLIGHTS', LIME)]:
    s = 120; f = F(PB, s)
    while d.textlength(t, font=f) > 900: s -= 4; f = F(PB, s)
    w = d.textlength(t, font=f)
    d.text(((W - w) / 2 + 4, y + 8), t, font=f, fill=BLK, stroke_width=8, stroke_fill=BLK)
    d.text(((W - w) / 2, y), t, font=f, fill=c, stroke_width=8, stroke_fill=BLK); y += int(s * 1.05)
pan = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(pan).rounded_rectangle((150, y + 10, W - 150, y + 270), 36, fill=(4, 7, 46, 235))
im.alpha_composite(pan); d = ImageDraw.Draw(im)
f3 = F(MONO, 36); t = 'YOUR IBIZA DEAL HUNTERS'; w = d.textlength(t, font=f3)
d.rectangle(((W - w) / 2 - 18, y + 30, (W + w) / 2 + 18, y + 30 + 56), fill=LIME); d.text(((W - w) / 2, y + 37), t, font=f3, fill=BLK)
f2 = F(PB, 50); t = 'Follow for Ibiza 2027'; w = d.textlength(t, font=f2)
d.text(((W - w) / 2, y + 125), t, font=f2, fill=CYAN, stroke_width=6, stroke_fill=BLK)
f4 = F(PB, 44); t = '@ibizapartyflights'; w = d.textlength(t, font=f4)
d.text(((W - w) / 2, y + 200), t, font=f4, fill=INK, stroke_width=5, stroke_fill=BLK)
im.save(f'{D}/end.png')

def cap(lines, sub, path):
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(c); y = 250
    for t, col in lines:
        s = 118; f = F(PB, s)
        while dd.textlength(t, font=f) > 900: s -= 4; f = F(PB, s)
        dd.text((70 + 4, y + 8), t, font=f, fill=BLK, stroke_width=9, stroke_fill=BLK)
        dd.text((70, y), t, font=f, fill=col, stroke_width=9, stroke_fill=BLK); y += int(s * 1.02)
    if sub:
        f3 = F(MONO, 40); w = dd.textlength(sub, font=f3)
        dd.rectangle((70 - 16, y + 20, 70 + w + 16, y + 20 + 62), fill=LIME); dd.text((70, y + 28), sub, font=f3, fill=BLK)
    c.save(path)
cap([("IT'S FRIDAY", INK), ('AND MY BODY', LIME), ('KNOWS IT', LIME)], 'IBIZA 2027 · FRIDAY MODE', f'{D}/c0.png')
cap([('NEXT FRIDAY:', INK), ('IBIZA 2027', LIME)], 'GIRLS HOLIDAY LOADING', f'{D}/c1.png')
cap([('OPENING DATES', INK), ('2027: NOT', CYAN), ('OUT YET', CYAN)], 'FOLLOW AND WE TELL YOU', f'{D}/c2.png')

bg = f'{D}/endbg.mp4'
subprocess.run(['python3', os.path.join(ROOT, 'tools/kinetic_bg.py'), 'sun', 'lime', str(END), bg], check=True, stdout=subprocess.DEVNULL)
CL = 9.0
fc = (f'[0:v]trim=duration={CL},setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,fps=30,setsar=1,format=yuv420p[a0];'
      # captions never overlap: old one fades out (0.2 s), short gap, new one fades in (0.2 s)
      '[3:v]format=rgba,fade=out:st=3.0:d=0.2:alpha=1[c0];'
      '[4:v]format=rgba,fade=in:st=3.25:d=0.2:alpha=1,fade=out:st=6.0:d=0.2:alpha=1[c1];'
      '[5:v]format=rgba,fade=in:st=6.25:d=0.2:alpha=1[c2];'
      '[a0][c0]overlay=0:0:shortest=1[a1];[a1][c1]overlay=0:0:shortest=1[a2];'
      '[a2][c2]overlay=0:0:shortest=1,format=yuv420p[a];'
      f'[1:v]fps=30,setsar=1,trim=duration={END},setpts=PTS-STARTPTS[b0];[2:v]format=rgba[o];'
      '[b0][o]overlay=0:0,format=yuv420p[b];[a][b]concat=n=2:v=1:a=0[v]')
enc = ['-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', '30', '-movflags', '+faststart']
out_t = f'{D}/{name}_tiktok.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', bg, '-loop', '1', '-t', str(END), '-i', f'{D}/end.png',
                '-loop', '1', '-t', '9', '-i', f'{D}/c0.png', '-loop', '1', '-t', '9', '-i', f'{D}/c1.png', '-loop', '1', '-t', '9', '-i', f'{D}/c2.png',
                '-filter_complex', fc, '-map', '[v]', '-an'] + enc + [out_t], check=True)
if music:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out_t, '-i', music, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{D}/{name}.mp4'], check=True)
print('done', name)
