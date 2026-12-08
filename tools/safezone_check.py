#!/usr/bin/env python3
"""Contact sheet with TikTok's UI zones in red (Rubén, 08/12/2026). Text must stay out of the red.
Zones (1080x1920 video coords): top y<280 (search bar / tabs), bottom y>1500 (location, name, caption), right x>860 (avatar, like, comments, save).
Usage: python3 tools/safezone_check.py video.mp4 sheet.png [n_frames=8]"""
import sys, subprocess, tempfile, os
from PIL import Image, ImageDraw
v, out = sys.argv[1], sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v]))
tmp = tempfile.mkdtemp(); tiles = []
for i in range(n):
    t = dur * (i + 0.5) / n; f = os.path.join(tmp, f'{i}.png')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', v, '-frames:v', '1', f], check=True)
    im = Image.open(f).convert('RGBA'); ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for box in [(0, 0, 1080, 280), (0, 1500, 1080, 1920), (860, 280, 1080, 1500)]: d.rectangle(box, fill=(255, 0, 0, 90), outline=(255, 0, 0, 255), width=4)
    tiles.append(Image.alpha_composite(im, ov).convert('RGB').resize((270, 480)))
sheet = Image.new('RGB', (270 * n, 480)); [sheet.paste(t, (270 * i, 0)) for i, t in enumerate(tiles)]; sheet.save(out); print(out)
