#!/usr/bin/env python3
"""3-panel collage of own clip frames + big stacked lime text (Rubén 08/12/2026). Club screen text / logos covered with soft blur. Usage: python3 tools/collage_still.py dir_with_a_b_c_png out.jpg"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S=sys.argv[1]; out=sys.argv[2]
W,H=1080,1920
def band(p,y0,h=640):
    im=Image.open(p).convert('RGB').resize((1080,1920),Image.LANCZOS); return im.crop((0,y0,1080,y0+h))
panels=[band(S+'/a.png',260),band(S+'/b.png',390),band(S+'/c.png',560)]
canvas=Image.new('RGB',(W,H))
for k,p in enumerate(panels): canvas.paste(p,(0,k*640))
blur=canvas.filter(ImageFilter.GaussianBlur(30)); m=Image.new('L',(W,H),0); md=ImageDraw.Draw(m)
for b in [(660,250,1060,380),(170,1420,420,1840)]: md.rounded_rectangle(b,60,fill=255)  # club screen text, LED logo shape
canvas=Image.composite(blur,canvas,m.filter(ImageFilter.GaussianBlur(25)))
d=ImageDraw.Draw(canvas)
for y in (640,1280): d.rectangle((0,y-3,W,y+3),fill=(0,0,0))
canvas.save(S+'/raw.png')
F='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
lines=['IBIZA 2027','IS WAITING','FOR US,','TWIN']
LIME=(200,255,46)
sz=[]
for t in lines:
    s=190
    while d.textlength(t,font=ImageFont.truetype(F,s))>800: s-=4
    sz.append(s)
s=min(sz); f=ImageFont.truetype(F,s); lh=int(s*1.0)
tot=lh*len(lines); y=(280+1500)//2-tot//2
for t in lines:
    w=d.textlength(t,font=f); x=450-w/2
    d.text((x+6,y+10),t,font=f,fill=(0,0,0),stroke_width=12,stroke_fill=(0,0,0))
    d.text((x,y),t,font=f,fill=LIME,stroke_width=10,stroke_fill=(0,0,0)); y+=lh
canvas.save(out,quality=94)
print(s)
