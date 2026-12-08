#!/usr/bin/env python3
"""Two alternative looks for the IBIZA 2027 IS WAITING still (Rubén 08/12/2026): A = polaroid photo dump on sunset gradient, B = full-bleed party photo + 2 rounded cards. Run from repo root. A and B use mar_nadando (Unsplash) -> INSTAGRAM ONLY."""
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
W,H=1080,1920; F='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'; FM='/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
def grad(stops):
    im=Image.new('RGB',(1,H))
    for y in range(H):
        t=y/(H-1)
        for k in range(len(stops)-1):
            a,b=stops[k],stops[k+1]
            if a[0]<=t<=b[0]: u=(t-a[0])/(b[0]-a[0]); im.putpixel((0,y),tuple(int(a[1][j]+(b[1][j]-a[1][j])*u) for j in range(3)))
    return im.resize((W,H))
def title(cv,lines,cy,fill1,fill2,ex,ol,maxw=760,rot=3):
    d=ImageDraw.Draw(cv); s=200
    while max(d.textlength(t,font=ImageFont.truetype(F,s)) for t in lines)>maxw: s-=4
    f=ImageFont.truetype(F,s); lh=int(s*1.0); T=Image.new('RGBA',(1000,lh*len(lines)+60),(0,0,0,0))
    for i,t in enumerate(lines):
        td=ImageDraw.Draw(T); w=td.textlength(t,font=f); x=(1000-w)/2; y=15+i*lh
        for k in range(12,0,-2): td.text((x+k,y+k),t,font=f,fill=ex,stroke_width=10,stroke_fill=ex)
        td.text((x,y),t,font=f,fill=ol,stroke_width=10,stroke_fill=ol)
        m=Image.new('L',T.size,0); ImageDraw.Draw(m).text((x,y),t,font=f,fill=255)
        g=Image.new('RGBA',T.size); gd=ImageDraw.Draw(g); top,bot=y+s*.2,y+s*1.05
        for yy in range(T.size[1]):
            u=min(1,max(0,(yy-top)/(bot-top))); gd.line([(0,yy),(1000,yy)],fill=tuple(int(fill1[j]+(fill2[j]-fill1[j])*u) for j in range(3))+(255,))
        T.paste(g,(0,0),m)
    T=T.rotate(rot,resample=Image.BICUBIC,expand=True); cv.paste(T,(int(450-T.width/2),int(cy-T.height/2)),T)
def polaroid(img,box_w,crop_ratio,cap,c=(0.5,0.45)):
    im=Image.open(img).convert('RGB'); iw=box_w; ih=int(box_w*crop_ratio)
    im=ImageOps.fit(im,(iw,ih),Image.LANCZOS,centering=c)
    P=Image.new('RGBA',(iw+40,ih+130),(255,253,247,255)); P.paste(im,(20,20))
    d=ImageDraw.Draw(P); f=ImageFont.truetype(FM,40); w=d.textlength(cap,font=f); d.text(((P.width-w)/2,ih+42),cap,font=f,fill=(60,30,50))
    return P
def place(cv,P,cx,cy,rot):
    R=P.rotate(rot,resample=Image.BICUBIC,expand=True)
    sh=Image.new('RGBA',R.size,(0,0,0,0)); sh.paste((20,0,20,140),(0,0),R.split()[3]); sh=sh.filter(ImageFilter.GaussianBlur(14))
    cv.paste(sh,(int(cx-R.width/2+10),int(cy-R.height/2+16)),sh); cv.paste(R,(int(cx-R.width/2),int(cy-R.height/2)),R)
SUN1,SUN2=(255,232,92),(255,110,20)
# A: polaroid photo dump on sunset gradient
cv=grad([(0,(255,196,92)),(0.35,(255,128,74)),(0.7,(226,70,120)),(1,(92,30,110))]).convert('RGB')
noise=Image.effect_noise((W,H),18).convert('RGB'); cv=Image.blend(cv,noise,0.05)
title(cv,['IBIZA 2027','IS WAITING','FOR US, BABES'],440,(255,255,255),(255,236,200),(150,30,80),(50,12,40),rot=0)
place(cv,polaroid('assets/stills/crowd_pink_20.5.png',440,0.8,'the crowd'),480,1250,-2)
place(cv,polaroid('assets/photos/mar_nadando.jpg',420,0.95,'the beach'),285,880,-7)
place(cv,polaroid('assets/stills/stage_lasers_2.5.png',380,1.05,'the stage',c=(0.5,0.12)),715,870,6)
cv.save('2026-12-08/ibiza_waiting_A.jpg',quality=94)
# B: full-bleed crowd + rounded cards
bg=ImageOps.fit(Image.open('assets/stills/crowd_pink_20.5.png').convert('RGB'),(W,H),Image.LANCZOS)
sh=Image.new('L',(1,H)); [sh.putpixel((0,y),int(170*max(0,1-abs(y-800)/900))) for y in range(H)]
dark=Image.new('RGB',(W,H),(20,4,20)); bg=Image.composite(dark,bg,sh.resize((W,H)))
def card(img,w,h,r=36,c=(0.5,0.5)):
    im=ImageOps.fit(Image.open(img).convert('RGB'),(w,h),Image.LANCZOS,centering=c); m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,fill=255)
    C=Image.new('RGBA',(w+12,h+12),(255,255,255,255)); mm=Image.new('L',C.size,0); ImageDraw.Draw(mm).rounded_rectangle((0,0,w+11,h+11),r+6,fill=255); C.putalpha(mm); C.paste(im,(6,6),m); return C
title(bg,['IBIZA 2027','IS WAITING','FOR US, BABES'],520,SUN1,SUN2,(150,30,80),(50,12,40))
place(bg,card('assets/photos/mar_nadando.jpg',380,470),250,1130,-4)
place(bg,card('assets/stills/stage_lasers_2.5.png',380,470,c=(0.5,0.12)),640,1170,4)
bg.save('2026-12-08/ibiza_waiting_B.jpg',quality=94)
