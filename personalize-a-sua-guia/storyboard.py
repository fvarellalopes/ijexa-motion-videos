from PIL import Image, ImageDraw, ImageFont
import glob, sys
B='../'
P=B+'troca-3d-2612/'; FD=B+'qual-maria-2612/projeto/fontes/'
import os
fs=os.listdir(FD); pick=lambda *k: next(FD+f for f in fs if all(x.lower() in f.lower() for x in k))
import json
cfg=json.load(open(P+'fontes.json')); 
def F(k,s,w=None):
    f=ImageFont.truetype(cfg[k],s)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
CREME=(255,253,248); TINTA=(58,34,16); OURO=(178,128,40); VERM=(176,20,28)
W,H=540,960
def im(n): return Image.open(P+n).convert('RGB')
v={k:im(f'quadros/mj-v2{k}.png') for k in('cor','f3t','b7')}; q={i:im(f'quadros/mj-q{i}.png') for i in range(8)}; g={i:im(f'quadros/mj-g{i}.png') for i in(1,4,7)}
def quadro(): return Image.new('RGB',(W,H),CREME)
def centro(d,y,t,f,cor):
    for l in t.split('\n'):
        w=d.textlength(l,font=f); d.text(((W-w)/2,y),l,font=f,fill=cor); y+=int(f.size*1.18)
    return y
def poe(c,m,y,h,larg=W):  # imagem encaixada na largura
    r=min(larg/m.width,h/m.height); m=m.resize((int(m.width*r),int(m.height*r)),Image.LANCZOS); c.paste(m,((W-m.width)//2,y+(h-m.height)//2))
def corte(m,cx,cy,l,prop=W/620):  # recorte centrado, l = largura relativa
    w=m.width*l; h=w/prop; x=min(max(0,m.width*cx-w/2),m.width-w); y=m.height*cy-h/2
    t=Image.new('RGB',(int(w),int(h)),CREME); t.paste(m.crop((int(x),max(0,int(y)),int(x+w),min(m.height,int(y+h)))),(0,max(0,-int(y)))); return t
def balao(d,t,y=92):
    f=F('txt',27,700); w=d.textlength(t,font=f); x=(W-w)/2-22
    d.rounded_rectangle((x,y,x+w+44,y+58),18,fill=(255,255,255),outline=(222,206,180),width=2); d.polygon([(x+40,y+57),(x+66,y+57),(x+44,y+76)],fill=(255,255,255)); d.text((x+22,y+11),t,font=f,fill=TINTA)
def etiqueta(d,a,b,y=790):
    y=centro(d,y,a,F('tit',50,700),VERM); centro(d,y+4,b,F('txt',25,600),TINTA)
def selo(d,n):
    d.ellipse((W/2-46,54,W/2+46,146),fill=VERM); f=F('tit',62); t=str(n); d.text((W/2-d.textlength(t,font=f)/2,60),t,font=f,fill=(255,255,255))
def perto(c,m,*a): poe(c,corte(m,*a),160,610); esfuma(c,160,770)
def cena(n):
    c=quadro(); d=ImageDraw.Draw(c)
    if n==1: perto(c,g[1],.868,.215,.24); balao(d,'Dá pra personalizar a minha guia?'); etiqueta(d,'Dá.','são 6 escolhas')
    if n==2: poe(c,v['cor'],160,610); selo(d,1); etiqueta(d,'Cores','entra o dourado')
    if n==3: poe(c,q[3],160,610); m=q[2]; c.paste(CREME,(0,160,W,770)); poe(c,m,160,610); selo(d,2); etiqueta(d,'Sequência','as mesmas cores, em outra ordem')
    if n==4: perto(c,g[4],.40,.56,.30); selo(d,3); etiqueta(d,'Entremeios','as peças no meio das contas')
    if n==5: perto(c,g[4],.80,.20,.30); selo(d,4); etiqueta(d,'Firma','lisa ou com desenho')
    if n==6: poe(c,corte(g[7],.235,.62,.54),160,610); esfuma(c,160,790,50) ; selo(d,5); etiqueta(d,'Pingentes','um só, ou mais de um')
    if n==7:
        im7=im('quadros/mj-g7.png')
        for i,(m,t,cx) in enumerate(((im7,'1 fio',.135),(v['f3t'],'3 fios',.155),(v['b7'],'7 fios',.145))):
            k=corte(m,cx,.36,.19,prop=164/500).resize((164,500),Image.LANCZOS); x=16+i*172; c.paste(k,(x,230)); f=F('tit',36); d.text((x+82-d.textlength(t,font=f)/2,170),t,font=f,fill=TINTA)
        esfuma(c,230,730,50)
        selo(d,6); etiqueta(d,'Número de fios','um, três ou sete')
    if n==8:
        f=F('tit',36); poe(c,q[0],64,300,300); poe(c,im('fotos/guia-premium-exu-tranca-ruas__5.jpg'),418,390); centro(d,20,'Começou assim',f,TINTA); centro(d,372,'Ficou assim',f,VERM); etiqueta(d,'Essa guia existe','feita à mão, foto da peça da loja',862-40)
    if n==9:
        m=im('fotos/guia-premium-exu-tranca-ruas__1.jpg'); r=560/m.height; m=m.resize((int(m.width*r),560),Image.LANCZOS); c.paste(m,((W-m.width)//2,0))
        y=centro(d,610,'Personalize\na sua guia',F('tit',62),VERM); y=centro(d,y+14,'com a orientação da sua casa',F('txt',28),TINTA); centro(d,y+18,'a medida também pode mudar\nmudanças podem alterar valor e prazo',F('txt',21),TINTA)
    if n==10:
        centro(d,40,'O que você\nmudaria primeiro?',F('tit',50),TINTA); poe(c,q[7],170,400,400); f=F('txt',28); it=['1 Cores','2 Sequência','3 Entremeios','4 Firma','5 Pingentes','6 Fios']
        for i,t in enumerate(it): d.text((70+(i%2)*230,590+(i//2)*48),t,font=f,fill=TINTA)
        etiqueta(d,'Comenta o número','Laroyê, Exu!',770)
    return c
def esfuma(c,y0,y1,n=70):
    px=Image.new('L',(W,H),0); dd=ImageDraw.Draw(px)
    for k in range(n): a=int(255*(1-k/n)); dd.line((0,y0+k,W,y0+k),fill=a); dd.line((0,y1-k,W,y1-k),fill=a)
    c.paste(Image.new('RGB',(W,H),CREME),(0,0),px)
T=['0 a 4 s','4 a 7,6 s','7,6 a 11,4 s','11,4 a 15,6 s','15,6 a 18,8 s','18,8 a 23,2 s','23,2 a 27,2 s','27,2 a 33 s','33 a 37,6 s','37,6 a 45 s']
G=36; C=5; f=F('txt',26,700); S=Image.new('RGB',(C*(W+G)+G,2*(H+70+G)+G+20),(236,226,208)); d=ImageDraw.Draw(S)
for i in range(10):
    x=G+(i%C)*(W+G); y=G+(i//C)*(H+70+G); d.text((x,y+6),f'Cena {i+1}',font=f,fill=VERM); t=T[i]; d.text((x+W-d.textlength(t,font=f),y+6),t,font=f,fill=TINTA); S.paste(cena(i+1),(x,y+50))
d.text((G,S.height-44),'Rascunho para aprovar. Imagens do montador 3D do site; nas cenas 8 e 9, fotos da loja da Guia Premium Exu Tranca Ruas. Os 7 fios são do Brajá de Exu 7 Fios.',font=F('txt',26,600),fill=TINTA)
S.save(P+'storyboard.jpg',quality=88); print(S.size)
