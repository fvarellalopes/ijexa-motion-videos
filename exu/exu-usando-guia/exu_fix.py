from PIL import Image, ImageDraw, ImageFilter
import numpy as np
d='/caminho/compartilhado/video-exu-usando-guia-2512/'
a=Image.open(d+'quadros/rascunho-4.webp').convert('RGB')
# --- tom dos buzios
A=np.asarray(a).astype(float)
hsv=np.asarray(a.convert('HSV')).astype(float)
m=((hsv[...,0]>8)&(hsv[...,0]<34)&(hsv[...,1]>70)&(hsv[...,2]>70)).astype(np.uint8)*255
reg=Image.new('L',a.size,0); ImageDraw.Draw(reg).polygon([(712,728),(795,728),(870,900),(872,1310),(760,1310),(740,1000)],fill=255)
M=np.minimum(m,np.asarray(reg)); M=np.asarray(Image.fromarray(M).filter(ImageFilter.GaussianBlur(1.2))).astype(float)/255
g=A.mean(-1,keepdims=True); B=(g+(A-g)*0.6)*np.array([.93,.90,.90])
a=Image.fromarray(np.clip(A*(1-M[...,None])+B*M[...,None],0,255).astype('uint8'))
# --- setimo buzio (copia do primeiro), junto ao ombro
box=(712,728,792,812); src=a.crop(box).convert('RGBA')
mk=Image.new('L',(80*4,84*4),0); dr=ImageDraw.Draw(mk)
pts=[(345,455),(400,448),(460,475),(510,540),(532,610),(520,660),(490,695),(455,700),(400,745),(350,720),(300,680),(272,620),(280,585),(300,560),(302,510)]
dr.polygon([((x/4+650-712)*4,(y/4+620-728)*4) for x,y in pts],fill=255)
src.putalpha(mk.resize((80,84),1).filter(ImageFilter.GaussianBlur(.7)))
s=src.resize((66,69),1).rotate(16,Image.BICUBIC,expand=True)
a.paste(s,(712-s.width//2,701-s.height//2),s)
# --- chave
k=Image.open('/caminho/compartilhado/tiktok-exu-braja-e-luxo-2512/fotos-separadas/luxo-exu/04-pingentes.jpg').convert('RGB')
z=2265/1932; ox,oy=1560*z,330*z; f=z*320/688
kc=k.crop((int(ox),int(oy),int(1880*z),int(1000*z)))
K=np.asarray(kc).astype(float)
al=np.clip((K.max(-1)-88)/50,0,1)
poly=Image.new('L',kc.size,0); P=ImageDraw.Draw(poly)
P.polygon([(x*f,y*f) for x,y in [(110,150),(240,150),(250,300),(380,330),(420,500),(420,600),(300,610),(370,930),(470,960),(585,1120),(590,1300),(480,1395),(330,1350),(180,1180),(180,1040),(270,960),(130,330)]],fill=255)
P.ellipse([x*f for x in (285,1025,485,1290)],fill=0)
# haste solida
S=Image.new('L',kc.size,0); q=ImageDraw.Draw(S)
q.polygon([(x*f,y*f) for x,y in [(140,280),(215,275),(350,800),(375,960),(295,960),(265,800)]],fill=255)
al=np.maximum(al*(np.asarray(poly)/255.),np.asarray(S)/255.)
L=K.mean(-1)/255; L=np.clip((L-.28)/.55,0,1)**1.25; K=np.stack([28+215*L,14+158*L,6+88*L],-1)
kk=Image.fromarray(np.clip(K,0,255).astype('uint8')).convert('RGBA'); kk.putalpha(Image.fromarray((al*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1)))
w0,h0=kc.size; t=(1395-150)*f; sc=138/t
kk=kk.resize((int(w0*sc),int(h0*sc)),Image.LANCZOS)
ax,ay=170*f*sc,165*f*sc       # topo da argola da chave
# passador + argola copiados do 7
b7=(366,1278,404,1342); pb=a.crop(b7).convert('RGBA')
a.crop((340,1260,440,1480)).resize((600,1320),3).save('/tmp/exu_sete.png')
import sys
cx,cy=725,1529
sh=Image.new('RGBA',a.size,(0,0,0,0)); sh.paste((0,0,0,150),(int(cx-ax+5),int(cy+22-ay+6)),kk.split()[3]); sh=sh.filter(ImageFilter.GaussianBlur(4))
a.paste(sh,(0,0),sh)
D=ImageDraw.Draw(a)
a.paste(kk,(int(cx-ax),int(cy+22-ay)),kk)
pm=np.asarray(pb.convert('RGB')).astype(float); pa=np.clip((pm.max(-1)-45)/50,0,1)
bx=Image.new('L',pb.size,0); bd=ImageDraw.Draw(bx); bd.polygon([(4,6),(26,3),(30,30),(8,34)],fill=255); 
rg=Image.new('L',pb.size,0); ImageDraw.Draw(rg).rectangle((9,30,24,50),fill=255)
pa=np.maximum(np.asarray(bx.filter(ImageFilter.GaussianBlur(.8)))/255., pa*np.asarray(rg)/255.)
pb.putalpha(Image.fromarray((pa*255).astype('uint8')))
a.paste(pb,(cx-17,cy-24),pb)
a.save('/tmp/exu_tmp.png'); a.save(d+'quadros/quadro-inicial.png')
a.crop((640,620,900,1720)).resize((780,3300),3).crop((0,0,780,3300)).save('/tmp/x.png')
c=Image.new('RGB',(1700,1440))
c.paste(a.crop((650,620,900,980)).resize((1000,1440),3).crop((0,0,900,1440)),(0,0)); c.paste(a.crop((640,1420,840,1720)).resize((800,1200),3),(900,0))
c.save('/tmp/exu_det.jpg')
