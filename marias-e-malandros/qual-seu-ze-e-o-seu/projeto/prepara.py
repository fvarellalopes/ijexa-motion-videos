"""Monta as fotos do vídeo: fundo branco prolongado (a peça não muda), cópias dos originais grandes. python3 prepara.py"""
from PIL import Image,ImageOps,ImageFilter
import numpy as np
G='../google-fotos/'; O='../fotos-originais/'; L='/caminho/compartilhado/ijexa-videos-nov18/assets/guia-luxo-ze-pilintra/'
def abre(a): return ImageOps.exif_transpose(Image.open(a)).convert('RGB')
def tela(a,saida,larg=1.,topo=.2,esc=1.6):
    """foto de fundo branco numa tela 9:16; larg = largura da tela em larguras da foto; topo = folga acima, em alturas da tela"""
    im=abre(a); im=im.resize((int(im.width*esc),int(im.height*esc)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,60,2)); w,h=im.size; W=int(w*larg); H=int(W*16/9)
    f=np.asarray(im,np.float32); b=np.array([252,252,252],np.float32); m=np.ones((h,w),np.float32); k=int(60*esc)
    r=np.linspace(0,1,k); m[:k]*=r[:,None]; m[-k:]*=r[::-1][:,None]
    if larg>1.01: m[:,:k]*=r; m[:,-k:]*=r[::-1]
    claro=f.min(2)>225; m=np.where(claro,m,1.)[...,None]; f=f*m+b*(1-m)
    t=Image.new('RGB',(W,H),(252,252,252)); t.paste(Image.fromarray(f.astype(np.uint8)),((W-w)//2,int(H*topo))); t.save('fotos/'+saida,quality=95); print(saida,t.size)
tela(L+'04.webp','luxo-abre.jpg',1.0,.27); tela(L+'04.webp','luxo-fim.jpg',1.215,.045)
tela(G+'57DC9ED5-3070-41DD-A029-EFDFC77A8AC8.jpg','miguel.jpg',1.0,.24)
tela(G+'E9D962BC-A23E-4E9D-822F-D34DEED1DA08.png','chapeu.jpg',1.0,.34,1.4)
for a in('IMG_3653','IMG_3655','IMG_3656','IMG_3879','IMG_5175'): abre(G+a+'.JPG').save(f'fotos/{a}.jpg',quality=93)
for a in('IMG_4433','IMG_4434','IMG_4435'):
    im=abre(O+a+'.JPG'); im.resize((im.width*3//2,im.height*3//2),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,60,2)).save(f'fotos/{a}.jpg',quality=93)
im=abre(G+'IMG_9332.jpg').resize((3024,3024),Image.LANCZOS); f=np.asarray(im,np.float32); q=np.percentile(f.reshape(-1,3)[::50],88,axis=0); f=f*(246/q); g=f.mean(2,keepdims=True); st=(f.max(2)-f.min(2))[...,None]/(g+1); k=np.clip((.42-st)/.14,0,1)*(1-np.clip((f[...,:1]-f[...,1:2]-8)/20,0,1)); f=f*(1-k)+g*k
Image.fromarray(np.clip(f,0,255).astype(np.uint8)).save('fotos/chapeu-perto.jpg',quality=93); print(q)
