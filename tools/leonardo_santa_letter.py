#!/usr/bin/env python3
"""Rubén's Leonardo/Hailuo clip "raver Santa reads the letter: a ticket to Ibiza" + brand end card.
Usage: python3 tools/leonardo_santa_letter.py src.mp4 out_dir name [music.wav]
Source 768x1344, 10.1 s. Static crop x>=50 (removes a glass on the table, 0-1.2 s, bottom-left), lanczos to 1080x1920,
no zoom. Original AI audio dropped. End card 2.8 s: kinetic_bg sun + brand seal + IBIZA PARTY FLIGHTS. No AI wording on screen."""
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

bg = f'{D}/endbg.mp4'
subprocess.run(['python3', os.path.join(ROOT, 'tools/kinetic_bg.py'), 'sun', 'lime', str(END), bg], check=True, stdout=subprocess.DEVNULL)
fc = ('[0:v]crop=718:1262:50:30,scale=1080:1920:flags=lanczos,fps=30,setsar=1,format=yuv420p[a];'
      f'[1:v]fps=30,setsar=1,trim=duration={END},setpts=PTS-STARTPTS[b0];[2:v]format=rgba[o];'
      '[b0][o]overlay=0:0,format=yuv420p[b];[a][b]concat=n=2:v=1:a=0[v]')
enc = ['-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', '30', '-movflags', '+faststart']
out_t = f'{D}/{name}_tiktok.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', bg, '-loop', '1', '-t', str(END), '-i', f'{D}/end.png',
                '-filter_complex', fc, '-map', '[v]', '-an'] + enc + [out_t], check=True)
if music:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out_t, '-i', music, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{D}/{name}.mp4'], check=True)
print('done', name)
