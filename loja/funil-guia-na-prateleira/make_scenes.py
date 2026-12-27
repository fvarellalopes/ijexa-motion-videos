#!/usr/bin/env python3
from PIL import Image, ImageDraw, ImageFont, ImageOps
import textwrap, os
W,H=1080,1920
SERIF="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CREAM=(250,238,222); DARK=(28,20,14); GOLD=(146,102,32); WHITE=(255,252,246)
A=os.path.dirname(os.path.abspath(__file__))+"/assets"
OUT=os.path.dirname(os.path.abspath(__file__))+"/scenes"; os.makedirs(OUT,exist_ok=True)
def font(p,s): return ImageFont.truetype(p,s)
def cover(im,w,h):
    return ImageOps.fit(im.convert("RGB"),(w,h))
def wrap(draw,text,f,maxw):
    lines=[]; cur=""
    for wd in text.split():
        tt=(cur+" "+wd).strip()
        if draw.textlength(tt,font=f)>maxw and cur:
            lines.append(cur); cur=wd
        else: cur=tt
    if cur: lines.append(cur)
    return lines
def scene(name,imgfile,title,sub=None,cta=False,crop=(0,0,1,1)):
    base=Image.new("RGB",(W,H),CREAM); d=ImageDraw.Draw(base)
    if imgfile:
        im=Image.open(os.path.join(A,imgfile)); w,h=im.size
        box=(int(crop[0]*w),int(crop[1]*h),int(crop[2]*w),int(crop[3]*h)); im=im.crop(box)
        im=cover(im,W,1380); base.paste(im,(0,180))
    d.rectangle([0,0,W,180],fill=DARK); d.rectangle([0,1560,W,H],fill=DARK)
    d.text((60,55),"CONTAS DE IJEXÁ",font=font(SANS,44),fill=WHITE)
    f=font(SERIF,76)
    y=1610
    for line in wrap(d,title,f,960):
        d.text((60,y),line,font=f,fill=WHITE); y+=88
    if sub:
        f2=font(SANS,40)
        for line in wrap(d,sub,f2,960):
            d.text((60,y+6),line,font=f2,fill=(232,205,160)); y+=52
    if cta:
        d.rounded_rectangle([60,1780,1020,1880],radius=24,fill=GOLD)
        t="TOQUE E MONTE A SUA DO SEU JEITO"; f3=font(SANS,42)
        tw=d.textlength(t,font=f3); d.text(((W-tw)/2,1808),t,font=f3,fill=WHITE)
    base.save(f"{OUT}/{name}.jpg",quality=90)
scene("01-hook","10a4c658-7b2b-4699-a946-527f8481c0a9.jpg","Sua guia é bonita. Mas ela foi feita para a sua entidade?")
scene("02-problema","16ed66f4-b15b-4fce-aded-de74f9ab3bdc.webp","Cor, medida e pingente de prateleira não nascem da orientação da sua casa.",crop=(0.1,0.1,0.9,0.9))
scene("03-conversa","4964aa62-cc93-4256-9ef8-a337fd815af7.webp","Aqui, a composição nasce de uma conversa: entidade, cores, medidas e orientações da sua casa.")
scene("04-confere","3a048dc2-72a6-4cfc-8811-02933eb6a9a1.webp","Antes de montar, a gente confirma cada detalhe com você.")
scene("05-cta","10a4c658-7b2b-4699-a946-527f8481c0a9.jpg","Monte a sua do seu jeito",cta=True)
print("ok",os.listdir(OUT))
