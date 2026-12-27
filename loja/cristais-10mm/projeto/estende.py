"""Só aumenta o fundo liso acima e abaixo da foto deitada (a peça não é tocada), para a guia inteira caber no 9:16."""
from PIL import Image,ImageFilter
import numpy as np
from scipy.ndimage import gaussian_filter1d as g
CORTE={'cav-chao':(.0,.972),'capa-chao':(0,1),'tran-chao':(0,1),'capa-rolo':(0,1),'tir-rolo':(0,1)}
rng=np.random.default_rng(1)
for n,(a,z) in CORTE.items():
    im=np.asarray(Image.open(f'fotos/{n}.jpg'),np.float32); h,w=im.shape[:2]; T,B=int(.30*h),int(.62*h); y1=int(z*h)
    topo=g(im[:40].mean(0),w*.03,axis=0,mode='nearest'); base=g(im[y1-60:y1].mean(0),w*.06,axis=0,mode='nearest')
    o=np.empty((T+h+B,w,3),np.float32); o[T:T+h]=im
    def some(l,n,largo): # a sombra do canto se dissolve conforme se afasta da foto
        L=[g(l,w*k,axis=0,mode='nearest') for k in largo]; u=np.linspace(0,len(L)-1.001,n); i=u.astype(int); f=(u-i)[:,None,None]; L=np.stack(L); return L[i]*(1-f)+L[i+1]*f
    o[:T]=some(topo,T,(0.001,.08,.16,.3,.45,.45))[::-1]; o[T+y1:]=some(base,o.shape[0]-T-y1,(0.001,.08,.16,.3,.45,.45,.45))
    o[:T]+=rng.normal(0,1.2,(T,w,1)); o[T+y1:]+=rng.normal(0,1.2,(o.shape[0]-T-y1,w,1))
    f=int(.05*h)   # costura suave
    u=np.linspace(0,1,f)[:,None,None]; o[T:T+f]=topo*(1-u)+o[T:T+f]*u; q=T+y1; o[q-f:q]=o[q-f:q]*(1-u)+base*u
    Image.fromarray(o.clip(0,255).astype(np.uint8)).save(f'fotos/{n}-x.jpg',quality=92); print(n,o.shape)
