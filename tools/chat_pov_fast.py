#!/usr/bin/env python3
"""TikTok: FAST-CUT group-chat POV (v2 of chat_pov_video.py, after Rubén found the static chat "too simple").
100 % own graphics. Background changes every scene (kinetic_bg / beach_scene_bg clips you pre-render),
lock-screen hook with notifications readable on frame 0, then one big chat moment per scene (bubbles slam in
with a tilt, typing dots, "SORTED" stamp, prep counter), checklist recap, end card.
Usage: python3 tools/chat_pov_fast.py spec.json out_dir   -> <name>_tiktok.mp4 (no audio)
spec: {name, chip, hook:[lines], lock_time, lock_date, notifs:[[who,text],...],
       scenes:[{bg, dur, label, msgs:[[who,text],...], stamp}], recap:{bg,dur,title,items:[..],sys},
       end:{bg,dur,big,mid,chip}}"""
import sys, os, json, subprocess, base64
spec = json.load(open(sys.argv[1])); D = os.path.abspath(sys.argv[2]) + '/'; os.makedirs(D + 'f', exist_ok=True)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
seal = base64.b64encode(open(ROOT + '/assets/brand/perfil_sello_oscuro.png', 'rb').read()).decode()
segs = [(spec['hook_bg'], spec['hook_dur'])] + [(s['bg'], s['dur']) for s in spec['scenes']] + \
       [(spec['recap']['bg'], spec['recap']['dur']), (spec['end']['bg'], spec['end']['dur'])]
TOT = sum(d for _, d in segs)
page = r'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:P;src:url(file:///usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf);font-weight:700}
@font-face{font-family:P;src:url(file:///usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf);font-weight:500}
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;overflow:hidden;background:transparent}
body{font-family:P,'Noto Color Emoji';color:#fff}
.sc{position:absolute;inset:0;display:none}
.chip{display:inline-block;background:#C8FF2E;color:#000;font:700 38px 'DejaVu Sans Mono',monospace;padding:8px 18px}
.big{font:700 96px/0.98 P;text-transform:uppercase;letter-spacing:-.02em;-webkit-text-stroke:3px #000;paint-order:stroke fill;text-shadow:0 6px 0 #000}
.l{color:#C8FF2E}.c{color:#38E1FF}
.shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(4,7,46,.55),rgba(4,7,46,.25) 45%,rgba(4,7,46,.6))}
#lock .clock{position:absolute;left:0;right:0;top:610px;text-align:center;font:700 210px/1 P;letter-spacing:-.03em;text-shadow:0 6px 0 #000}
#lock .date{position:absolute;left:0;right:0;top:830px;text-align:center;font:500 44px P;color:#38E1FF}
#lock .hk{position:absolute;left:64px;right:220px;top:290px}
.nt{position:absolute;left:70px;right:220px;height:150px;border-radius:36px;background:rgba(255,255,255,.94);color:#04072E;display:flex;gap:22px;align-items:center;padding:0 28px;box-shadow:0 10px 30px rgba(0,0,0,.35)}
.nt .av{flex:none;width:84px;height:84px;border-radius:22px;background:#0A1A8F;color:#C8FF2E;font:700 44px P;display:flex;align-items:center;justify-content:center}
.nt b{font:700 32px P;display:block}.nt span{font:500 34px/1.2 P,'Noto Color Emoji'}
.lab{position:absolute;left:64px;top:290px}
.lab .big{margin-top:20px;font-size:110px}
.bub{position:absolute;left:60px;max-width:800px;padding:24px 36px 28px;border-radius:44px;background:#fff;color:#04072E;font:500 60px/1.2 P,'Noto Color Emoji';box-shadow:0 14px 0 rgba(0,0,0,.35);transform-origin:left bottom}
.bub.me{left:auto;right:220px;background:#C8FF2E;transform-origin:right bottom}
.bub .w{display:block;font:700 34px P;color:#3150FF}
.typ{position:absolute;left:60px;width:200px;height:100px;border-radius:50px;background:#fff;display:flex;gap:16px;align-items:center;justify-content:center}
.typ i{width:22px;height:22px;border-radius:50%;background:#3150FF;display:block}
.stamp{position:absolute;right:220px;top:620px;border:10px solid #C8FF2E;color:#C8FF2E;font:700 92px/1 P;padding:12px 30px;border-radius:20px;background:rgba(4,7,46,.7);transform:rotate(-9deg)}
#cnt{position:absolute;right:220px;top:290px;background:#04072E;border:4px solid #38E1FF;color:#38E1FF;font:700 40px 'DejaVu Sans Mono',monospace;padding:6px 18px;border-radius:14px;display:none}
#bar{position:absolute;left:0;top:0;height:14px;background:#C8FF2E}
#recap .box{position:absolute;left:60px;right:220px;top:560px;border-radius:44px;background:rgba(4,7,46,.86);border:4px solid #38E1FF;padding:40px 46px}
#recap .it{font:700 58px/1.25 P,'Noto Color Emoji';display:flex;gap:24px;align-items:center;margin:14px 0}
#recap .it u{text-decoration:none;flex:none;width:72px;height:72px;border-radius:18px;border:5px solid #C8FF2E;display:flex;align-items:center;justify-content:center;color:#04072E;font:700 50px P}
#recap .sys{margin-top:30px;font:500 40px P,'Noto Color Emoji';color:#C8FF2E}
#end{background:rgba(4,7,46,.82)}
#end .in{position:absolute;left:64px;right:220px;top:420px}
#end img{width:200px;border-radius:50%}#end h2{font:700 124px/1 P;color:#C8FF2E;margin-top:40px;text-transform:uppercase}
#end p{font:700 62px/1.15 P;margin-top:28px}#end .chip{margin-top:40px;background:#fff}#end .h{font:500 44px P;color:#38E1FF;margin-top:30px}
</style></head><body><div id="root"></div><div id="cnt"></div><div id="bar"></div>
<script>
const S=__SPEC__, SEAL='__SEAL__';
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;');
const root=document.getElementById('root'); let html='', t=0; const T0=[];
// hook / lock screen
html+=`<div class="sc" id="lock"><div class="shade"></div><div class="hk"><span class="chip">${S.chip}</span><div class="big" style="margin-top:20px">${S.hook.join('<br>')}</div></div>
<div class="clock">${S.lock_time}</div><div class="date">${S.lock_date}</div>`+
S.notifs.map((n,i)=>`<div class="nt" id="n${i}" style="top:${950+i*172}px"><div class="av">${n[0][0]}</div><div><b>${esc(n[0])} · ${S.group}</b><span>${esc(n[1])}</span></div></div>`).join('')+`</div>`;
T0.push(t); t+=S.hook_dur;
S.scenes.forEach((s,k)=>{
  let y=1380, parts='';
  const ms=s.msgs.slice().reverse().map((m,j)=>{const lines=Math.ceil(m[1].length/24); const h=lines*72+(m[0]&&m[0]!=='you'?44:0)+56; y-=h+34; return [m,y,s.msgs.length-1-j]}).reverse();
  ms.forEach(([m,yy,j])=>{parts+=`<div class="bub ${m[0]==='you'?'me':''}" id="b${k}_${j}" style="top:${yy}px">${m[0]&&m[0]!=='you'?`<span class="w">${esc(m[0])}</span>`:''}${esc(m[1])}</div>`});
  if(ms.length>1) parts+=`<div class="typ" id="t${k}" style="top:${ms[1][1]}px"><i></i><i></i><i></i></div>`;
  html+=`<div class="sc" id="s${k}"><div class="shade"></div><div class="lab"><span class="chip">${S.group}</span><div class="big">${s.label}</div></div>${parts}${s.stamp?`<div class="stamp" id="st${k}">${s.stamp}</div>`:''}</div>`;
  T0.push(t); t+=s.dur;
});
html+=`<div class="sc" id="recap"><div class="shade"></div><div class="lab"><span class="chip">${S.group}</span><div class="big">${S.recap.title}</div></div><div class="box">`+
 S.recap.items.map((x,i)=>`<div class="it"><u id="r${i}"></u>${esc(x)}</div>`).join('')+`<div class="sys" id="rs">${esc(S.recap.sys)}</div></div></div>`;
T0.push(t); t+=S.recap.dur;
html+=`<div class="sc" id="end"><div class="in"><img src="data:image/png;base64,${SEAL}"><h2>${S.end.big}</h2><p>${S.end.mid}</p><span class="chip">${S.end.chip}</span><div class="h">@ibizapartyflights</div></div></div>`;
T0.push(t); t+=S.end.dur; const TOT=t;
root.innerHTML=html;
const e=x=>{x=Math.max(0,Math.min(1,x));return 1-Math.pow(1-x,3)};
const back=x=>{x=Math.max(0,Math.min(1,x));const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const ids=['lock',...S.scenes.map((_,k)=>'s'+k),'recap','end'];
window.render=function(T){
  let cur=0; for(let i=0;i<T0.length;i++) if(T>=T0[i]) cur=i;
  ids.forEach((id,i)=>document.getElementById(id).style.display=i===cur?'block':'none');
  const lt=T-T0[cur];
  document.getElementById('bar').style.width=(1080*T/TOT)+'px';
  const cnt=document.getElementById('cnt');
  if(cur===0){ S.notifs.forEach((_,i)=>{const el=document.getElementById('n'+i);const k=i===0?1:back((lt-0.35*i)/.35);
      el.style.opacity=i===0?1:Math.max(0,Math.min(1,(lt-0.35*i)/.15)); el.style.transform=`translateY(${(1-k)*-60}px) scale(${.9+.1*k})`}); cnt.style.display='none'}
  else if(cur<=S.scenes.length){ const k=cur-1, s=S.scenes[k];
    const lab=document.querySelector('#s'+k+' .lab'); lab.style.transform=`translateX(${Math.round((1-e(lt/.25))*-120)}px)`;
    s.msgs.forEach((m,j)=>{const el=document.getElementById(`b${k}_${j}`); const st=j===0?0:0.55+0.0; const q=j===0?1:back((lt-st)/.3);
      el.style.opacity=j===0?1:(lt>=st?1:0); const rot=(j%2?1:-1)*(1-q)*8; el.style.transform=`scale(${.5+.5*q}) rotate(${rot}deg)`;
      if(j===0&&k>=0){const q0=back((lt+0.12)/.3); el.style.transform=`scale(${.75+.25*q0}) rotate(${(1-q0)*-6}deg)`}});
    const ty=document.getElementById('t'+k); if(ty){ty.style.display=(lt>0.15&&lt<0.55)?'flex':'none'; [...ty.children].forEach((d,i)=>d.style.transform=`translateY(${Math.round(Math.sin(lt*18-i)*8)}px)`)}
    const stp=document.getElementById('st'+k); if(stp){const sk=lt>=0.95?back((lt-.95)/.22):0; stp.style.opacity=lt>=.95?1:0; stp.style.transform=`rotate(-9deg) scale(${2.2-1.2*sk})`}
    const done=S.scenes.slice(0,k+1).filter((x,i)=>x.stamp&&(i<k||lt>=.95)).length; cnt.style.display='block'; cnt.textContent=`PREP ${done}/${S.scenes.filter(x=>x.stamp).length}`;
  } else if(cur===S.scenes.length+1){ cnt.style.display='none';
    S.recap.items.forEach((_,i)=>{const el=document.getElementById('r'+i); const on=lt>=0.15+0.22*i; el.style.background=on?'#C8FF2E':'transparent'; el.textContent=on?'✓':''; el.style.transform=on?`scale(${1.4-.4*e((lt-0.15-0.22*i)/.15)})`:'scale(1)'});
    document.getElementById('rs').style.opacity=lt>=0.15+0.22*S.recap.items.length?1:0;
  } else { cnt.style.display='none'; const k=e(lt/.25); document.querySelector('#end .in').style.transform=`translateY(${Math.round((1-k)*80)}px)`; }
};
</script></body></html>'''
page = page.replace('#lock .hk{position:absolute;left:64px;right:220px;top:290px}', '#lock .hk{position:absolute;left:64px;right:220px;top:%dpx}' % max(290, spec.get('hook_top', 290)))  # optional spec hook_top for 3-line hooks
page = page.replace('__SPEC__', json.dumps(spec, ensure_ascii=False)).replace('__SEAL__', seal)
open(D + 'chat.html', 'w', encoding='utf-8').write(page)
N = int(round(TOT * 30))
js = f'''const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});
await p.goto('file://{D}chat.html');await p.waitForTimeout(600);
for(let g=0;g<{N};g++){{await p.evaluate(T=>render(T),g/30);await p.screenshot({{path:'{D}f/'+String(g).padStart(4,'0')+'.png',omitBackground:true}});}}
await b.close()}})();'''
open(D + 'shoot.js', 'w').write(js)
subprocess.run(['node', D + 'shoot.js'], check=True)
args = ['ffmpeg', '-v', 'error', '-y']
for src, d in segs: args += ['-t', str(d), '-i', src]
args += ['-framerate', '30', '-i', D + 'f/%04d.png']
n = len(segs)
fc = ''.join(f'[{i}:v]fps=30,scale=1080:1920,setsar=1,trim=duration={d},setpts=PTS-STARTPTS[v{i}];' for i, (_, d) in enumerate(segs))
fc += ''.join(f'[v{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0[bg];[bg][{n}:v]overlay=0:0:shortest=1,format=yuv420p[out]'
args += ['-filter_complex', fc, '-map', '[out]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
         '-r', '30', '-movflags', '+faststart', D + spec['name'] + '_tiktok.mp4']
subprocess.run(args, check=True)
print('done', spec['name'], round(TOT, 2))
