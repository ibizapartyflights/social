#!/usr/bin/env python3
"""Hook-first real-footage TikTok (hook5 format): Rubén's own club clips, big text from frame 0, hard cuts ~1.8 s.
Usage: python3 tools/solstice_video.py spec.json outdir [music.wav]
spec: {"name":..., "cuts":[{"src":path,"t":start,"chip":str|"","big":[[text,"w|l|c"],...],"mid":[str,...]}], "end":{...}}
Every letter stays inside the TikTok safe zone (x 40-860, y 280-1500). Output <name>_tiktok.mp4 (no audio) and,
with music, <name>.mp4 (AAC 192k)."""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

spec = json.load(open(sys.argv[1])); D = os.path.abspath(sys.argv[2]); os.makedirs(D, exist_ok=True)
music = sys.argv[3] if len(sys.argv) > 3 else None
W, H = 1080, 1920; X0, XMAX = 64, 850
LIME, CYAN, INK, BLK = (200, 255, 46), (56, 225, 255), (255, 255, 255), (0, 0, 0)
COL = {'w': INK, 'l': LIME, 'c': CYAN}
PB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
PM = '/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
F = ImageFont.truetype
CUT = spec.get('cut', 1.8); END = spec['end'].get('dur', 2.4)

def shade(im, y0, y1, a):
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle((0, y0, W, y1), fill=a)
    m = m.filter(ImageFilter.GaussianBlur(90)); im.paste(Image.new('RGBA', (W, H), (0, 0, 0, 255)), (0, 0), m)

def fit(d, s, size, minsize=56):
    while size > minsize and X0 + d.textlength(s, font=F(PB, size)) + 12 > XMAX: size -= 4
    return F(PB, size)

def chip(d, x, y, s, font, bg):
    w = d.textlength(s, font=font); h = font.size
    d.rectangle((x, y, x + w + 36, y + h + 20), fill=bg); d.text((x + 18, y + 8), s, font=font, fill=BLK)
    return y + h + 20

def card(c, path, y=420, dark=180):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shade(im, y - 80, y + 760, dark); d = ImageDraw.Draw(im)
    if c.get('chip'): y = chip(d, X0 + 4, y, c['chip'], F(MONO, 40), LIME if c.get('chipc', 'l') == 'l' else CYAN) + 34
    size = c.get('size', 128)
    for s, k in c['big']:
        f = fit(d, s, size); d.text((X0, y), s, font=f, fill=COL[k], stroke_width=7, stroke_fill=BLK); y += int(f.size * 1.1)
    y += 10
    for s in c.get('mid', []):
        f = fit(d, s, 64, 40); d.text((X0 + 4, y), s, font=f, fill=INK, stroke_width=5, stroke_fill=BLK); y += int(f.size * 1.25)
    if c.get('handle'):
        y += 16; d.text((X0 + 4, y), '@ibizapartyflights', font=F(PM, 48), fill=CYAN, stroke_width=4, stroke_fill=BLK)
    assert y < 1500, ('text too low', y)
    im.save(path)

cuts = spec['cuts']; segs = []
for i, c in enumerate(cuts):
    p = os.path.join(D, f'o{i}.png'); card(c, p, c.get('y', 420)); segs.append((c['src'], c['t'], CUT, p))
e = spec['end']; p = os.path.join(D, 'oend.png'); card(e, p, e.get('y', 520), 225); segs.append((e['src'], e['t'], END, p))

args = ['ffmpeg', '-v', 'error', '-y']; fc = []
for i, (src, t, d, png) in enumerate(segs):
    args += ['-ss', str(t), '-t', str(d), '-i', src, '-loop', '1', '-framerate', '30', '-t', str(d), '-i', png]
    dim = ',eq=brightness=-0.12' if i == len(segs) - 1 else ''
    fc.append(f'[{2*i}:v]fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1{dim},'
              f'trim=duration={d},setpts=PTS-STARTPTS[b{i}];[b{i}][{2*i+1}:v]overlay=0:0,format=yuv420p[s{i}]')
n = len(segs)
fc.append(''.join(f'[s{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0[out]')
tik = os.path.join(D, spec['name'] + '_tiktok.mp4')
subprocess.run(args + ['-filter_complex', ';'.join(fc), '-map', '[out]', '-an', '-c:v', 'libx264', '-preset', 'medium',
                       '-crf', '17', '-pix_fmt', 'yuv420p', '-r', '30', '-movflags', '+faststart', tik], check=True)
if music:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tik, '-i', music, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart',
                    os.path.join(D, spec['name'] + '.mp4')], check=True)
print('done', spec['name'], round(CUT * len(cuts) + END, 2))
