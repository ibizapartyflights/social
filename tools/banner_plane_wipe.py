#!/usr/bin/env python3
"""Looping brand banner video where the plane 'wipes' our logo (Rubén 08/12/2026).
Frame 0: brand lock-up (seal + IBIZA PARTY FLIGHTS + YOUR IBIZA DEAL HUNTERS + FLY + PARTY + HOTEL = IBIZA SORTED) centred in the sky.
The plane is tracked per frame (white pixels on blue sky); everything left of the plane's centre is erased with a soft edge,
so the plane sweeps the banner away. Last TAIL s crossfade into the first frame -> seamless loop. No audio.
Usage: python3 tools/banner_plane_wipe.py src.mp4 W H out.mp4"""
import sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
src, W, H, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAVY, ORANGE, SAND, CYAN = (14, 23, 38), (232, 88, 42), (244, 227, 200), (79, 227, 255)
FB = os.path.join('/usr/share/fonts/truetype/google-fonts', 'Poppins-Bold.ttf'); MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
FPS, TAIL, FEATHER = 30, 0.7, int(0.07 * W)
CX, CY, LS = 0.40, 0.455, 0.86  # lock-up centre (fraction of W, H)
sc = H / 1080
# --- brand lock-up (RGBA, full frame) ---
L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
# compact lock-up placed in the free zone of the TikTok profile header (Rubén's screenshot 08/12/2026):
# avoid status bar/island (top), edit + calendar/add/menu icons (row ~y 40-55 %), name/handle (bottom-left), avatar (bottom-right)
sc = sc * LS
S = int(210 * sc); seal = Image.open(os.path.join(ROOT, 'assets/brand/perfil_sello_oscuro.png')).convert('RGB').resize((S, S), Image.LANCZOS)
sm = Image.new('L', (S, S), 0); ImageDraw.Draw(sm).ellipse((0, 0, S - 1, S - 1), fill=255)
f1 = ImageFont.truetype(FB, int(92 * sc)); f3 = ImageFont.truetype(MONO, int(28 * sc))
tw = d.textlength('IBIZA PARTY', font=f1)
gap = int(30 * sc); bw = S + gap + tw; bh = int(S * 1.08)
bx = int(W * CX - bw / 2); by = int(H * CY - bh / 2); pad = int(30 * sc)
panel = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(panel).rounded_rectangle((bx - pad, by - pad, bx + bw + pad, by + bh + pad), int(34 * sc), fill=NAVY + (215,))
L = Image.alpha_composite(L, panel); d = ImageDraw.Draw(L)
L.paste(seal, (bx, by), sm)
tx = bx + S + gap; y = by - int(4 * sc)
for t, c in (('IBIZA PARTY', SAND), ('FLIGHTS', ORANGE)):
    d.text((tx, y), t, font=f1, fill=c); y += int(88 * sc)
y += int(30 * sc); t3 = 'YOUR IBIZA DEAL HUNTERS'; w3 = d.textlength(t3, font=f3)
d.rectangle((tx, y, tx + w3 + 26 * sc, y + 48 * sc), fill=CYAN); d.text((tx + 13 * sc, y + 7 * sc), t3, font=f3, fill=NAVY)
LA = np.asarray(L).astype(np.float32)
# --- decode source ---
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}',
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
frames = []
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    frames.append(np.frombuffer(b, np.uint8).reshape(H, W, 3))
N = len(frames); xs_axis = np.arange(W, dtype=np.float32)
edge, seen = -1e9, False
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
from PIL import ImageFilter
def comp(fr, e, pm=None):
    a = np.clip((xs_axis - e) / FEATHER, 0, 1)[None, :, None] * (LA[..., 3:4] / 255)
    if pm is not None: a = a * (1 - pm[..., None])  # the plane flies IN FRONT of the banner
    return (fr * (1 - a) + LA[..., :3] * a).astype(np.uint8)
first = None; T = int(TAIL * FPS)
for i, fr in enumerate(frames):
    small = fr[::4, ::4].astype(int); m = (small.min(axis=2) > 185) & ((small.max(axis=2) - small.min(axis=2)) < 40)
    m[:int(m.shape[0] * 0.05)] = False; m[int(m.shape[0] * 0.75):] = False
    ys, xs = np.nonzero(m)
    if len(xs) > 30 and i < N * 0.6:
        seen = True; edge = max(edge, xs.mean() * 4 * (W / fr.shape[1]) * (fr.shape[1] / W) - FEATHER * 0.5)
    elif seen: edge = W + FEATHER
    pm = None
    if len(xs) > 30:
        big = Image.fromarray((m * 255).astype(np.uint8)).resize((W, H), Image.NEAREST).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(3))
        pm = np.asarray(big).astype(np.float32) / 255
    img = comp(fr.astype(np.float32), edge, pm)
    if first is None: first = img.astype(np.float32)
    if i >= N - T:  # crossfade into frame 0 for a seamless loop
        u = (i - (N - T) + 1) / T; img = (img * (1 - u) + first * u).astype(np.uint8)
    enc.stdin.write(img.tobytes())
enc.stdin.close(); enc.wait(); print(out, N / FPS)
