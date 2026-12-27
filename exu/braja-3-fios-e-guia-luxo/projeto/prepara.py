"""Prepara fotos/ e ../originais/ a partir dos originais baixados. Só aumenta o fundo; a peça não é tocada. (roda no desktop)"""
from PIL import Image,ImageOps,ImageFilter
import numpy as np,subprocess
from scipy.ndimage import gaussian_filter1d as g
A='../baixados/'; o=lambda p:ImageOps.exif_transpose(Image.open(A+p)).convert('RGB')
def oficina(p,s,cima,baixo,L=2600):
    im=o(p); im=im.resize((L,int(im.height*L/im.width)),Image.LANCZOS); w,h=im.size; C,B=int(cima*h),int(baixo*h); k=int(.015*h)
    e=lambda q,n2:np.asarray(Image.fromarray(q).resize((w,n2),Image.BICUBIC).filter(ImageFilter.GaussianBlur(18)))
    a=np.asarray(im); P=([e(a[:k],C)] if C else [])+[a]+([e(a[-k:],B)] if B else []); f=np.concatenate(P).astype(np.float32); F=g(f,20,axis=0); r=np.arange(len(f)); m=np.zeros(len(f))
    if C: m+=np.exp(-((r-C)/34.)**2)
    if B: m+=np.exp(-((r-C-h)/34.)**2)
    m=np.clip(m,0,1)[:,None,None]; f=f*(1-m)+F*m; Image.fromarray(f.clip(0,255).astype(np.uint8)).save(f'fotos/{s}.jpg',quality=94); print(s,f.shape)
oficina('luxo/IMG_2894.JPG','lux-manequim',0,0,3000); oficina('luxo/IMG_2895.JPG','lux-perto',0,0,4284); oficina('luxo/IMG_2893.JPG','lux-queda',0,0,4284); oficina('luxo/IMG_2891.JPG','lux-mesa',.10,.62)
def parede(p,s,cima=.26,L=3024,x0=520,x1=950):
    """aumenta só a parede desfocada acima do manequim, com as cores dos dois lados dele"""
    im=o(p).resize((L,L*4//3),Image.LANCZOS); a=np.asarray(im).astype(np.float32); h=len(a); n=int(cima*h); k=L/1400; r=a[int(.004*h):int(.02*h)].mean(0); u,v=int(x0*k),int(x1*k)
    for c in range(3): r[u:v,c]=np.linspace(r[u-80:u,c].mean(),r[v:v+80,c].mean(),v-u)
    r=g(r,70,axis=0,mode='nearest'); e=np.repeat(r[None],n,0); y=np.arange(n)[:,None,None]/n; e=e*.55+e.mean(2,keepdims=True)*np.array([.47,.44,.42],np.float32); e=e*(.30+.55*y**1.6); w=int(.012*h); m=(np.arange(w)/w)[:,None,None]; q=a[:w].copy(); lado=np.ones((1,L,1),np.float32); lado[:,u:v]=0; lado=g(lado,30,axis=1); a[:w]=q*(1-(1-m)*lado)+e[-1:]*(1-m)*lado
    f=np.concatenate([e,a]); Image.fromarray(f.clip(0,255).astype(np.uint8)).save(f'fotos/{s}.jpg',quality=94); print(s,f.shape)
parede('braja/IMG_3829.JPG','bra-alto'); parede('braja/IMG_3828.JPG','bra-alto2')
b=Image.open('../fotos/luxo-exu/01-inteira-fundo-branco.jpg').convert('RGB'); c=Image.new('RGB',(3000,5334),(254,254,254)); c.paste(b,(0,1250)); c.save('fotos/lux-branco.jpg',quality=95)
b=np.asarray(o('braja-site-0.jpg')).astype(np.float32); h,w=b.shape[:2]; m=np.ones((h,w),np.float32)
for q,ax in((np.arange(w),1),(np.arange(w)[::-1],1),(np.arange(h),0),(np.arange(h)[::-1],0)): z=np.clip(q/20,0,1); m*=z[None,:] if ax else z[:,None]
q=b*m[...,None]+252*(1-m[...,None]); q=np.where((b.min(2,keepdims=True)>240),np.maximum(q,250),q); c=np.full((2774,1560,3),252,np.float32); c[150:150+h,219:219+w]=q; Image.fromarray(c.clip(0,255).astype(np.uint8)).save('fotos/bra-branco.jpg',quality=96)
subprocess.run(['ffmpeg','-v','error','-y','-i',A+'luxo/IMG_2897.MP4','-vf','crop=ih*9/16:ih:20:0,scale=1080:1920:flags=lanczos','-an','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','../originais/lux-2897.mp4'],check=True)
