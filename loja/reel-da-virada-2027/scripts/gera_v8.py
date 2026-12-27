# -*- coding: utf-8 -*-
"""Reel 1 · Virada 2027 · v8 (corrige a v4). Roda no PC desktop, nunca no servidor.
Frase por ~2 s sobre painel branco, com um detalhe da peça embaixo; depois o painel sobe
e a guia fica inteira, grande e sem texto. python3 scripts/gera_v8.py folha|render [--loja]"""
import os, sys, json, platform, subprocess
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(BASE)
if platform.node().startswith('vps-'): sys.exit('Render bloqueado no servidor. Use scripts/v8-no-desktop.sh')
LOJA='--loja' in sys.argv
W,H,FPS=1080,1920,30
INK,VINHO,HAIR,SUAVE=(38,20,18),(110,27,34),(203,176,128),(66,44,38)
SER='assets/marca/DMSerifDisplay-Regular.ttf'; SANS='assets/marca/NunitoSans-%d.ttf'
_f={}
def F(a,t,p=800):
    k=(a,t,p)
    if k not in _f: _f[k]=ImageFont.truetype(a%p if '%' in a else a,t)
    return _f[k]
suave=lambda x:(lambda u:u*u*u*(u*(6*u-15)+10))(min(1,max(0,x)))
# foto, início, fim, fim da frase, rótulo, título, ponto do detalhe (px da foto), escala do detalhe
FIM=39.4 if LOJA else 40.1
CTA=35.713
C=[
 dict(f='gpc-oxl-branco-002_capa.jpg',a=0,z=7.05,frase=2.0,rot='VIRADA DE ANO 2027',tit=['O branco da virada','tem raízes de terreiro.'],pt=(340,1040),s=1.75),
 dict(f='glx-oxl-001_capa.jpg',a=7.05,z=14.1,frase=8.65,rot='OXALÁ',tit=['Respeito à tradição','de cada casa.'],pt=(480,1090),s=1.95,g=1.1,top=70),
 dict(f='glx-oxl-001_foto-2.jpg',a=14.1,z=23.1,frase=15.65,rot='SOB MEDIDA',tit=['Guia ou brajá','para a sua casa.'],pt=(515,410),s=1.75,g=1.1,top=70),
 dict(f='braja_9.jpg',a=23.1,z=30.1,frase=25.5,rot='PODE PERSONALIZAR',tit=['Cores, pingentes,','firmas e medida.'],pt=(515,540),s=1.95,g=1.1,top=70),
 dict(f='gpc-oxl-branco-002_foto-2.jpg',a=30.1,z=CTA,frase=32.9,rot='SOB ENCOMENDA',tit=['Enviada sem cruzamento,','lavagem ritual ou','consagração.'],pt=(400,1010),s=1.7),
]
WIPE=.34; PAINEL=672; TOPO=190
_i={}
def foto(n):
    if n not in _i:
        im=Image.open('assets/fotos/'+n).convert('RGB').filter(ImageFilter.UnsharpMask(1.6,45,3))
        # topo e base da foto somem no branco; a peça não é tocada
        m=Image.new('L',im.size,255); d=ImageDraw.Draw(m)
        for i in range(10): d.line([0,i,im.width,i],fill=int(255*i/10)); d.line([0,im.height-1-i,im.width,im.height-1-i],fill=int(255*i/10))
        _i[n]=Image.composite(im,Image.new('RGB',im.size,'white'),m)
    return _i[n]
def camera(n,s,cx,cy,ox,oy):
    return foto(n).transform((W,H),Image.AFFINE,(1/s,0,cx-ox/s,0,1/s,cy-oy/s),Image.BICUBIC,fillcolor=(255,255,255))
def centro(d,y,txt,f,cor): d.text((W/2,y),txt,font=f,fill=cor,anchor='mm')
def painel(c,ent):
    p=Image.new('RGB',(W,PAINEL),'white'); d=ImageDraw.Draw(p); dy=int(26*(1-ent)); T=c['tit']
    t=next(t for t in range(118,60,-2) if max(d.textlength(x,font=F(SER,t)) for x in T)<=980 and t*1.1*len(T)<=300)
    centro(d,268+dy,c['rot'],F(SANS,42),VINHO); y=318+dy+(300-t*1.1*len(T))/2
    for x in T: centro(d,y+t*.55,x,F(SER,t),INK); y+=t*1.1
    d.line([0,PAINEL-3,W,PAINEL-3],fill=HAIR,width=3)
    return p if ent>=1 else Image.blend(Image.new('RGB',p.size,'white'),p,ent)
def cena(c,t):
    n=c['f']; w,h=foto(n).size; k=suave((t-c['frase'])/WIPE); u=(t-c['a'])/(c['z']-c['a'])
    g=c.get('g',1); cheia=W/w*g*(.975+.025*min(1,max(0,(t-c['frase'])/(c['z']-c['frase'])))); s0=c['s']*(1+.03*u); s=s0+(cheia-s0)*k
    mix=lambda p,q:p+(q-p)*k
    im=camera(n,s,mix(c['pt'][0],w/2),mix(c['pt'][1],h/2),W/2,mix(1250,c.get('top',TOPO)+W/w*g*h/2))
    if k<1: im.paste(painel(c,1 if c['a']==0 else suave((t-c['a']+1/FPS)/.2)),(0,-int(round(PAINEL*k))))
    return im
_l=None
def cta():
    global _l
    if _l: return _l
    im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
    lg=Image.open('assets/marca/logo.png').convert('RGB').resize((330,330),Image.LANCZOS); im.paste(lg,((W-330)//2,236))
    f=F(SER,104); a,b='Encomende para ','2027'; x=(W-d.textlength(a+b,font=f))/2
    d.text((x,662),a,font=f,fill=INK,anchor='lm'); d.text((x+d.textlength(a,font=f),662),b,font=f,fill=VINHO,anchor='lm')
    if LOJA: txt,sob='Toque no link do produto',[('na loja do TikTok Shop',46,INK)]
    else: txt,sob='WhatsApp (46) 92000-2084',[('contasdeijexa.com.br',46,INK)]
    f=F(SANS,58); lw=d.textlength(txt,font=f); d.rounded_rectangle([W/2-lw/2-54,752,W/2+lw/2+54,892],radius=70,fill=VINHO); centro(d,820,txt,f,(255,250,242))
    y=958
    for x,t,c in sob: centro(d,y,x,F(SANS,t),c); y+=60
    d.line([W/2-120,1036,W/2+120,1036],fill=HAIR,width=3)
    centro(d,1100,'A peça pode ser personalizada:',F(SANS,46),VINHO)
    centro(d,1162,'cores, pingentes, firmas e medida.',F(SANS,46),VINHO)
    centro(d,1268,'Enviada sem cruzamento, lavagem ritual',F(SANS,42,700),SUAVE)
    centro(d,1322,'ou consagração.',F(SANS,42,700),SUAVE)
    _l=im; return im
def quadro(t):
    if t>=CTA:
        k=suave((t-CTA)/.25); return cta() if k>=1 else Image.blend(cena(C[-1],CTA-1/FPS),cta(),k)
    return cena(next(c for c in C if t<c['z']),t)
def parte(r):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','ffv1','-threads','1',r[2]],stdin=subprocess.PIPE)
    for i in range(r[0],r[1]): p.stdin.write(quadro(i/FPS).tobytes())
    p.stdin.close(); assert p.wait()==0; return r[2]
if __name__=='__main__':
    S='-tiktok-shop' if LOJA else ''; os.makedirs('saida',exist_ok=True)
    if sys.argv[1]=='folha':
        ts=[0,1.5,2.2,2.6,5,7.1,8,8.8,9,12,14.2,15,15.8,16,20,23.3,25,26,29,30.4,32,33.5,35.5,36.5]
        A=Image.new('RGB',(8*272,3*484),'gray')
        for i,t in enumerate(ts): A.paste(quadro(t).resize((270,480),Image.LANCZOS),((i%8)*272,(i//8)*484))
        A.save(f'saida/folha{S}.jpg',quality=90)
    else:
        N=round(FIM*FPS); n=8; R=[(i*N//n,(i+1)*N//n,f'saida/p{S}{i}.mkv') for i in range(n)]
        with Pool(n) as p: L=p.map(parte,R)
        open(f'saida/l{S}.txt','w').write(''.join(f"file '{os.path.basename(x)}'\n" for x in L))
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i',f'saida/l{S}.txt','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','20','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'saida/mudo{S}.mp4'],check=True)
        for x in L: os.remove(x)
        print('ok',N)
