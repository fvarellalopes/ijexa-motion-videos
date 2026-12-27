#!/usr/bin/env python3
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageEnhance
import os
B=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(B,"assets"); O=os.path.join(B,"scenes_final")
SERIF="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"; SANS="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
DARK=(28,20,14); GOLD=(146,102,32); WHITE=(255,252,246); CREAM=(250,238,222)
def F(p,s): return ImageFont.truetype(p,s)
def wrap(d,t,f,mw):
    ls=[];cur=""
    for wd in t.split():
        x=(cur+" "+wd).strip()
        if d.textlength(x,font=f)>mw and cur: ls.append(cur);cur=wd
        else: cur=x
    if cur: ls.append(cur)
    return ls
def area(W,top,bottom,fn,crop):
    im=Image.open(os.path.join(A,fn)).convert("RGB"); w,h=im.size
    im=im.crop((int(crop[0]*w),int(crop[1]*h),int(crop[2]*w),int(crop[3]*h)))
    aw,ah=W,bottom-top
    bg=ImageOps.fit(im,(aw,ah)).filter(ImageFilter.GaussianBlur(22))
    bg=ImageEnhance.Brightness(bg).enhance(0.72)
    fg=im.copy(); sc=min(aw/fg.width,ah/fg.height); fg=fg.resize((round(fg.width*sc),round(fg.height*sc)),Image.LANCZOS)
    bg.paste(fg,((aw-fg.width)//2,(ah-fg.height)//2)); return bg
def make(out,W,H,tb,ib,bs,tmax,res,bh,fn,crop,title,cta=False):
    base=Image.new("RGB",(W,H),CREAM); d=ImageDraw.Draw(base)
    base.paste(area(W,tb,ib,fn,crop),(0,tb))
    d.rectangle([0,0,W,tb],fill=DARK); d.rectangle([0,ib,W,H],fill=DARK); d.rectangle([0,tb,W,tb+6],fill=GOLD)
    d.text((70,tb//2-bs//2-4),"CONTAS DE IJEXA",font=F(SANS,bs),fill=WHITE)
    y0=ib+58; lim=H-res-(bh+50 if cta else 0); size=tmax; lines=[]
    while size>=44:
        f=F(SERIF,size); lines=wrap(d,title,f,W-140); lh=int(size*1.18)
        if y0+lh*(len(lines)-1)+size<=lim: break
        size-=2
    assert y0+lh*(len(lines)-1)+size<=lim,(out,title,lines,size)
    for i,ln in enumerate(lines): d.text((70,y0+i*lh),ln,font=f,fill=WHITE)
    if cta:
        by=H-res-bh; t="TOQUE E MONTE A SUA DO SEU JEITO"; s=44
        while s>28 and d.textlength(t,font=F(SANS,s))>W-220: s-=2
        d.rounded_rectangle([70,by,W-70,by+bh],radius=26,fill=GOLD)
        tw=d.textlength(t,font=F(SANS,s)); d.text(((W-tw)/2,by+bh//2-s//2-4),t,font=F(SANS,s),fill=WHITE)
    base.save(out,quality=90); print(out,size,len(lines))
GOLD_I="10a4c658-7b2b-4699-a946-527f8481c0a9.jpg"; GOLD_C=(0.02,0.24,0.95,0.825)
BW_I="16ed66f4-b15b-4fce-aded-de74f9ab3bdc.webp"; BLUE_I="3a048dc2-72a6-4cfc-8811-02933eb6a9a1.webp"; BR_I="4964aa62-cc93-4256-9ef8-a337fd815af7.webp"
FULL=(0.0,0.0,1.0,1.0); IN=(0.04,0.01,0.96,0.99)
HOOKS={"a":"Sua guia é bonita. Mas ela foi feita para a sua entidade?","b":"Quando sua casa pede outra cor, a guia de prateleira não acompanha.","c":"O erro não é seu. É da peça feita para todo mundo."}
REST=[(BW_I,IN,"Cor, medida e pingente de prateleira não nascem da orientação da sua casa."),
(BR_I,FULL,"Aqui, a composição nasce de uma conversa: entidade, cores, medidas e orientações da sua casa."),
(BLUE_I,IN,"Antes de montar, a gente confirma cada detalhe com você."),
(GOLD_I,GOLD_C,"Monte a sua do seu jeito")]
FMTS={"9x16":(1080,1920,180,1320,44,72,180,118),"4x5":(1080,1350,150,830,40,62,110,104)}
for fk,(W,H,tb,ib,bs,tmax,res,bh) in FMTS.items():
    for hk,ht in HOOKS.items():
        od=os.path.join(O,fk+"_"+hk); os.makedirs(od,exist_ok=True)
        seq=[(GOLD_I,GOLD_C,ht,False)]+[(a,b,t,i==3) for i,(a,b,t) in enumerate(REST)]
        for i,(fn,cr,ti,cta) in enumerate(seq,1):
            make(os.path.join(od,f"{i:02d}.jpg"),W,H,tb,ib,bs,tmax,res,bh,fn,cr,ti,cta)
print("OK")
