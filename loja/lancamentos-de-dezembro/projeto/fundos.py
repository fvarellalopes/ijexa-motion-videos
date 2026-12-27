"""Prepara as fotos de projeto/fotos a partir de originais/, só aumentando o fundo (a peça não é tocada)."""
from PIL import Image,ImageOps,ImageFilter
import glob,numpy as np
from scipy.ndimage import gaussian_filter1d as g
o=lambda n:ImageOps.exif_transpose(Image.open(glob.glob(f'../originais/{n}*')[0])).convert('RGB')
def branca(n,s):
    """fundo branco esticado: 30% acima e 110% abaixo"""
    im=o(n); w,h=im.size; H=int(w*2.4); y=int(w*.30); a=np.asarray(im).astype(np.float32); c=np.zeros((H,w,3),np.float32); c[y:y+h]=a
    t=g(a[:6].mean(0),60,axis=0,mode='nearest'); b=g(a[-6:].mean(0),60,axis=0,mode='nearest'); b=np.maximum(b,246); t=np.maximum(t,246); print(s,im.size,'topo',a[:6].min(),t.min().round(),'base',a[-6:].min(),b.min().round(),'lados',a[:,:4].min(),a[:,-4:].min())
    m=np.clip(np.arange(y)[::-1]/160,0,1)[:,None,None]; c[:y]=t*(1-m)+253*m
    n2=H-y-h; m=np.clip(np.arange(n2)/160,0,1)[:,None,None]; c[y+h:]=b*(1-m)+253*m
    Image.fromarray(c.clip(0,255).astype(np.uint8)).save(f'fotos/{s}.jpg',quality=95)
def oficina(n,s,cima,baixo,L=1700):
    """foto da oficina: estende em cima e embaixo esticando só a faixa da borda (parede e mesa, sem a peça)"""
    im=o(n); im=im.resize((L,int(im.height*L/im.width)),Image.LANCZOS); w,h=im.size; C,B=int(cima*h),int(baixo*h); k=int(.02*h)
    e=lambda q,n2:np.asarray(Image.fromarray(q).resize((w,n2),Image.BICUBIC).filter(ImageFilter.GaussianBlur(14)))
    a=np.asarray(im); f=np.concatenate([e(a[:k],C),a,e(a[-k:],B)]).astype(np.float32); F=g(f,16,axis=0); r=np.arange(len(f)); m=np.exp(-((r-C)/34.)**2)+np.exp(-((r-C-h)/34.)**2); m=np.clip(m,0,1)[:,None,None]
    f=f*(1-m)+F*m; Image.fromarray(f.clip(0,255).astype(np.uint8)).save(f'fotos/{s}.jpg',quality=94); print(s,f.shape,'peça começa em',round(C/len(f),4),'escala',round(h/len(f),4))
for n,s in [('F8D1','cig-busto'),('66080B31','cig-chao'),('E39DB','pom-busto'),('52261','pom-chao'),('2154','pom-rolo'),('664E','mar-busto'),('1BD1','mar-chao'),('3313','mar-rolo'),('C5019','pad-busto'),('9CD2','pad-chao')]: branca(n,s)
oficina('IMG_5651','mul-busto',.25,.05); oficina('IMG_5653','mul-chao',.10,.45); o('IMG_5654').resize((1869,2492),Image.LANCZOS).save('fotos/mul-perto.jpg',quality=95)
