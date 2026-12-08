#!/usr/bin/env python3
"""POV over Rubén's 1980s-airbrush Leonardo stills (Rubén, 08/12/2026): chrome 80s lettering (Poppins Bold Italic,
pastel chrome gradient), chat notifications/bubbles popping in, twinkling sparkles. Stills are NOT zoomed (no Ken Burns):
fixed crop, motion only in the overlay. Text kept in TikTok safe zone (y 170-880, x < 900) and off the faces.
Usage: python3 tools/airbrush_pov.py spec.json out_dir  -> <name>_tiktok.mp4 (no audio)
spec: {name, scenes:[{img (jpg/png still or mp4 clip), ss (clip start), dur, dark (0-1), html}]}  html = overlay markup for that scene (classes below), times via data-t."""
import sys, os, json, subprocess, base64
spec = json.load(open(sys.argv[1])); D = os.path.abspath(sys.argv[2]) + '/'; os.makedirs(D + 'f', exist_ok=True)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
seal = base64.b64encode(open(ROOT + '/assets/brand/perfil_sello_oscuro.png', 'rb').read()).decode()
GF = '/usr/share/fonts/truetype/google-fonts/'
page = r'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:P;src:url(file://GFPoppins-Bold.ttf);font-weight:700}
@font-face{font-family:P;src:url(file://GFPoppins-BoldItalic.ttf);font-weight:700;font-style:italic}
@font-face{font-family:P;src:url(file://GFPoppins-Medium.ttf);font-weight:500}
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;overflow:hidden;background:transparent}
body{font-family:P,'Noto Color Emoji';color:#fff}
.sc{position:absolute;inset:0;display:none}
.chrome{font:italic 700 104px/0.98 P;text-transform:uppercase;letter-spacing:-.01em;
 background:linear-gradient(180deg,#fff 0%,#fdf2ff 38%,#9d7bff 50%,#ff86c8 72%,#fff1fa 100%);-webkit-background-clip:text;background-clip:text;color:transparent;
 -webkit-text-stroke:3px #2b0b63;filter:drop-shadow(0 7px 0 #2b0b63) drop-shadow(0 0 18px rgba(255,120,220,.55))}
.chip{display:inline-block;background:linear-gradient(90deg,#ff6ec7,#7b5cff);color:#fff;font:700 36px 'DejaVu Sans Mono',monospace;padding:8px 20px;border-radius:10px;box-shadow:0 5px 0 #2b0b63}
.nt{position:absolute;left:60px;width:800px;height:104px;border-radius:30px;background:rgba(255,255,255,.93);color:#1d0745;display:flex;gap:18px;align-items:center;padding:0 22px;box-shadow:0 8px 24px rgba(43,11,99,.45)}
.nt .av{flex:none;width:66px;height:66px;border-radius:18px;background:linear-gradient(135deg,#ff6ec7,#7b5cff);color:#fff;font:700 36px P;display:flex;align-items:center;justify-content:center}
.nt b{font:700 25px P;display:block;color:#7b5cff}.nt span{font:500 31px/1.15 P,'Noto Color Emoji'}
.bub{position:absolute;padding:20px 30px 24px;border-radius:40px;background:#fff;color:#1d0745;font:500 46px/1.18 P,'Noto Color Emoji';box-shadow:0 10px 0 #2b0b63}
.bub .w{display:block;font:700 28px P;color:#ff3fa8}
.sub{font:700 52px/1.15 P,'Noto Color Emoji';text-shadow:0 4px 0 #2b0b63,0 0 14px #2b0b63}
.sp{position:absolute;width:56px;height:56px}
.sp:before,.sp:after{content:'';position:absolute;left:50%;top:50%;background:#fff;border-radius:3px;box-shadow:0 0 14px #fff,0 0 28px #ffb8f0}
.sp:before{width:6px;height:56px;margin:-28px 0 0 -3px}.sp:after{width:56px;height:6px;margin:-3px 0 0 -28px}
#bar{position:absolute;left:0;top:0;height:12px;background:linear-gradient(90deg,#ff6ec7,#38E1FF)}
</style></head><body><div id="root"></div><div id="bar"></div>
<script>
const S=__SPEC__, SEAL='__SEAL__';
let html='',t=0;const T0=[];
S.scenes.forEach((s,k)=>{html+=`<div class="sc" id="s${k}">${s.html.replace('{SEAL}',SEAL)}</div>`;T0.push(t);t+=s.dur});
const TOT=t;document.getElementById('root').innerHTML=html;
const back=x=>{x=Math.max(0,Math.min(1,x));const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
window.render=function(T){let cur=0;for(let i=0;i<T0.length;i++)if(T>=T0[i])cur=i;
 S.scenes.forEach((_,i)=>document.getElementById('s'+i).style.display=i===cur?'block':'none');
 const lt=T-T0[cur];document.getElementById('bar').style.width=(1080*T/TOT)+'px';
 document.querySelectorAll('#s'+cur+' [data-t]').forEach(el=>{const st=parseFloat(el.dataset.t);
   if(st<=0){el.style.opacity=1;el.style.transform='none';return}
   const q=back((lt-st)/.3);el.style.opacity=lt>=st?1:0;el.style.transform=`translateY(${Math.round((1-q)*-40)}px) scale(${.85+.15*q})`});
 document.querySelectorAll('#s'+cur+' .sp').forEach((el,i)=>{const v=.5+.5*Math.sin(T*5+i*1.7);el.style.opacity=.25+.75*v;el.style.transform=`scale(${.5+.6*v}) rotate(${Math.round(T*40+i*20)}deg)`});
};
</script></body></html>'''
page = page.replace('GF', GF).replace('__SPEC__', json.dumps(spec, ensure_ascii=False)).replace('__SEAL__', seal)
open(D + 'ov.html', 'w', encoding='utf-8').write(page)
TOT = sum(s['dur'] for s in spec['scenes']); N = int(round(TOT * 30))
js = f'''const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});
await p.goto('file://{D}ov.html');await p.waitForTimeout(800);
for(let g=0;g<{N};g++){{await p.evaluate(T=>render(T),g/30);await p.screenshot({{path:'{D}f/'+String(g).padStart(4,'0')+'.png',omitBackground:true}});}}
await b.close()}})();'''
open(D + 'shoot.js', 'w').write(js)
subprocess.run(['node', D + 'shoot.js'], check=True)
args = ['ffmpeg', '-v', 'error', '-y']
for s in spec['scenes']:
    img = s['img'] if s['img'].startswith('/') else os.path.join(ROOT, s['img'])
    if img.endswith('.mp4'): args += ['-ss', str(s.get('ss', 0)), '-t', str(s['dur']), '-i', img]  # Leonardo/Hailuo clip (audio dropped)
    else: args += ['-loop', '1', '-framerate', '30', '-t', str(s['dur']), '-i', img]
args += ['-framerate', '30', '-i', D + 'f/%04d.png']
n = len(spec['scenes']); fc = ''
for i, s in enumerate(spec['scenes']):
    dk = s.get('dark', 0)
    fc += (f'[{i}:v]scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,'
           f'colorchannelmixer=rr={1-dk}:gg={1-dk}:bb={1-dk},fps=30,trim=duration={s["dur"]},setpts=PTS-STARTPTS[v{i}];')
fc += ''.join(f'[v{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0[bg];[bg][{n}:v]overlay=0:0:shortest=1,format=yuv420p[out]'
args += ['-filter_complex', fc, '-map', '[out]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p',
         '-r', '30', '-movflags', '+faststart', D + spec['name'] + '_tiktok.mp4']
subprocess.run(args, check=True)
print('done', spec['name'], TOT)
