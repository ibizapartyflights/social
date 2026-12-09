#!/usr/bin/env python3
"""Generic edit for Rubén's Leonardo/Hailuo clips: timed captions (fade out -> short gap -> fade in, never overlapping)
+ brand end card. No zoom, lanczos 768x1344 -> 1080x1920. No AI wording on screen (label it in the app).
Usage: python3 tools/leonardo_captions.py spec.json out_dir
spec: {"name", "src", "clip": seconds of source to use, "end_line" (end card text), "end_on_clip": bool, "keep_audio": bool (keep the original AI audio, silence on the end card),
       "music": optional wav for the Instagram version when keep_audio is false,
       "y": caption top (px; a caption may add its own y as 5th item), "size": max font px, "caps": [[[[text, colour], ...], sub_or_null, start, end], ...]}
colours: white | lime | cyan. Keep captions inside y<540 when faces are in the upper half."""
import sys, os, json, subprocess
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = json.load(open(sys.argv[1])); D = sys.argv[2]; os.makedirs(D, exist_ok=True)
W, H, END, FD = 1080, 1920, 2.8, 0.2
COL = {'white': (255, 255, 255), 'lime': (200, 255, 46), 'cyan': (56, 225, 255)}
LIME, CYAN, INK, BLK = COL['lime'], COL['cyan'], COL['white'], (0, 0, 0)
PB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'; MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
F = ImageFont.truetype
CL = float(spec['clip'])

# end card (same as leonardo_santa_letter / leonardo_friday)
im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); S = 420
seal = Image.open(os.path.join(ROOT, 'assets/brand/perfil_sello_oscuro.png')).convert('RGBA').resize((S, S), Image.LANCZOS)
m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).ellipse((0, 0, S - 1, S - 1), fill=255); seal.putalpha(m)
im.alpha_composite(seal, ((900 - S) // 2, 300)); y = 740  # below TikTok search bar (y>=280)
for t, c in [('IBIZA', INK), ('PARTY FLIGHTS', LIME)]:
    s = 120; f = F(PB, s)
    while d.textlength(t, font=f) > 780: s -= 4; f = F(PB, s)
    w = d.textlength(t, font=f)
    d.text(((900 - w) / 2, y), t, font=f, fill=c, stroke_width=8, stroke_fill=BLK); y += int(s * 1.05)
pan = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(pan).rounded_rectangle((60, y + 10, 840, y + 270), 36, fill=(4, 7, 46, 235))
im.alpha_composite(pan); d = ImageDraw.Draw(im)
f3 = F(MONO, 36); t = 'YOUR IBIZA DEAL HUNTERS'; w = d.textlength(t, font=f3)
d.rectangle(((900 - w) / 2 - 18, y + 30, (900 + w) / 2 + 18, y + 86), fill=LIME); d.text(((900 - w) / 2, y + 37), t, font=f3, fill=BLK)
for t, fs, c, dy in [(spec.get('end_line', 'Follow for Ibiza 2027'), 50, CYAN, 125), ('@ibizapartyflights', 44, INK, 200)]:
    f2 = F(PB, fs); w = d.textlength(t, font=f2); d.text(((900 - w) / 2, y + dy), t, font=f2, fill=c, stroke_width=6, stroke_fill=BLK)
im.save(f'{D}/end.png')

caps = spec['caps']
for k, cap in enumerate(caps):  # optional 5th item: caption top y for that caption (e.g. lower when a face is at the top)
    lines, sub, a, b = cap[:4]
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(c); y = cap[4] if len(cap) > 4 else spec.get('y', 250)
    for t, col in lines:
        s = spec.get('size', 118); f = F(PB, s)
        while dd.textlength(t, font=f) > 790: s -= 4; f = F(PB, s)  # text ends by x=860 (TikTok buttons)
        dd.text((74, y + 8), t, font=f, fill=BLK, stroke_width=9, stroke_fill=BLK)
        dd.text((70, y), t, font=f, fill=COL[col], stroke_width=9, stroke_fill=BLK); y += int(s * 1.02)
    if sub:
        f3 = F(MONO, 40); w = dd.textlength(sub, font=f3)
        dd.rectangle((54, y + 20, 86 + w, y + 82), fill=LIME); dd.text((70, y + 28), sub, font=f3, fill=BLK)
    c.save(f'{D}/c{k}.png')

bg = f'{D}/endbg.mp4'
subprocess.run(['python3', os.path.join(ROOT, 'tools/kinetic_bg.py'), 'sun', 'lime', str(END), bg], check=True, stdout=subprocess.DEVNULL)
args = ['ffmpeg', '-v', 'error', '-y', '-i', spec['src'], '-i', bg, '-loop', '1', '-t', str(END), '-i', f'{D}/end.png']
for k in range(len(caps)): args += ['-loop', '1', '-t', str(CL), '-i', f'{D}/c{k}.png']
SC = 'scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920'
fc = f'[0:v]trim=duration={CL},setpts=PTS-STARTPTS,{SC},fps=30,setsar=1,format=yuv420p[v0];'
for k, cap in enumerate(caps):
    a, b = cap[2], cap[3]
    fl = f'[{3 + k}:v]format=rgba'
    if a > 0: fl += f',fade=in:st={a}:d={FD}:alpha=1'
    if b < CL: fl += f',fade=out:st={b - FD}:d={FD}:alpha=1'
    fc += fl + f'[c{k}];[v{k}][c{k}]overlay=0:0:shortest=1[v{k + 1}];'
n = len(caps)
EB = (f'[0:v]trim=start={CL}:duration={END},setpts=PTS-STARTPTS,{SC},fps=30,setsar=1,colorchannelmixer=rr=.45:gg=.45:bb=.45[b0];' if spec.get('end_on_clip')
      else f'[1:v]fps=30,setsar=1,trim=duration={END},setpts=PTS-STARTPTS[b0];')  # end_on_clip: end card over the rest of the clip, darkened
fc += (f'[v{n}]format=yuv420p[a];' + EB + '[2:v]format=rgba[o];'
       '[b0][o]overlay=0:0,format=yuv420p[b];[a][b]concat=n=2:v=1:a=0[v]')
enc = ['-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', '30', '-movflags', '+faststart']
name = spec['name']
if spec.get('keep_audio'):
    fc += f';[0:a]atrim=duration={CL},asetpts=PTS-STARTPTS,aresample=48000,afade=out:st={CL - 0.3}:d=0.3,apad=whole_dur={CL + END}[au]'
    out = f'{D}/{name}_tiktok.mp4'
    subprocess.run(args + ['-filter_complex', fc, '-map', '[v]', '-map', '[au]'] + enc + ['-c:a', 'aac', '-b:a', '192k', out], check=True)
    subprocess.run(['cp', out, f'{D}/{name}.mp4'], check=True)   # same file: original voices on both platforms
else:
    out = f'{D}/{name}_tiktok.mp4'
    subprocess.run(args + ['-filter_complex', fc, '-map', '[v]', '-an'] + enc + [out], check=True)
    if spec.get('music'):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-i', spec['music'], '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                        '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{D}/{name}.mp4'], check=True)
print('done', name)
