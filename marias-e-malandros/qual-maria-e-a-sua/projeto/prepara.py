"""Monta as fotos do vídeo das Marias: fundo branco prolongado (a peça não muda) e cópias dos originais. python3 prepara.py"""
from PIL import Image,ImageOps,ImageFilter
import numpy as np, shutil
G='../google-fotos/'; O='../fotos-originais/'; Z='../../qual-ze-2612/fotos-originais/'; A='/caminho/compartilhado/ijexa-videos-nov18/assets/'
BR=np.array([252,252,252],np.float32)
def abre(a): return ImageOps.exif_transpose(Image.open(a)).convert('RGB')
def tela(im,saida,larg=1.,topo=.2,esc=1.6,lim=225,k0=60,nit=True,some=0):
    """foto de fundo branco numa tela 9:16; larg = largura da tela em larguras da foto; topo = folga acima, em alturas da tela"""
    im=im.resize((int(im.width*esc),int(im.height*esc)),Image.LANCZOS)
    if nit: im=im.filter(ImageFilter.UnsharpMask(1.6,60,2))
    w,h=im.size; W=int(w*larg); H=int(W*16/9); f=np.asarray(im,np.float32); m=np.ones((h,w),np.float32); k=int(k0*esc); r=np.linspace(0,1,k); m[:k]*=r[:,None]; m[-k:]*=r[::-1][:,None]
    if larg>1.01: m[:,:k]*=r; m[:,-k:]*=r[::-1]
    m=np.where(f.min(2)>lim,m,1.)
    if some: u=np.clip(np.arange(some)/some,0,1); m[:some]*=(u*u*(3-2*u))[:,None]   # o fio some no branco, sem corte reto
    m=m[...,None]; f=f*m+BR*(1-m); t=Image.new('RGB',(W,H),(252,252,252)); t.paste(Image.fromarray(f.astype(np.uint8)),((W-w)//2,int(H*topo))); t.save('fotos/'+saida,quality=95); print(saida,t.size)
def alveja(im,p=1.0):
    """fundo cinza-claro da mesa vira branco: divide pela luz do fundo (muito desfocada); a peça mantém a cor"""
    f=np.asarray(im,np.float32); q=im.resize((im.width//16,im.height//16),Image.BOX); a=np.asarray(q,np.float32); mx,mn=a.max(2),a.min(2); papel=(mx-mn<26)&(mn>150)
    w=papel.astype(np.float32); from scipy.ndimage import gaussian_filter as g
    n=g(w,14)+1e-4; L=np.stack([g(a[...,i]*w,14)/n for i in range(3)],-1); L=np.where(n[...,None]>.02,L,a[papel].mean(0)); L=np.asarray(Image.fromarray(np.clip(L,0,255).astype(np.uint8)).resize(im.size,Image.BICUBIC),np.float32)
    f=f*(251/L); mx,mn=f.max(2),f.min(2); k=(np.clip((mn-222)/22,0,1)*(mx-mn<24))[...,None]; f=f*(1-k)+BR*k
    return Image.fromarray(np.clip(f,0,252).astype(np.uint8))
if __name__=='__main__':
    P=A+'guia-luxo-pombagira/'
    tela(abre(P+'05.webp'),'abre.jpg',1.08,.295); tela(abre(P+'05.webp'),'fim.jpg',1.215,.045)
    tela(abre(A+'guia-premium-maria-padilha/02.webp'),'padilha.jpg',1.04,.295); tela(abre(A+'guia-premium-maria-navalha/04.webp'),'navalha-inteira.jpg',1.0,.29); tela(abre(A+'guia-luxo-maria-mulambo/04.webp'),'mulambo-inteira.jpg',1.0,.27)
    c=alveja(abre(G+'IMG_0229.jpg').resize((3024,3024),Image.LANCZOS)); tela(c,'caveira-inteira.jpg',1.0,.30,1.,238,90,False)
    c=alveja(abre(G+'IMG_0916.jpg')); tela(c,'salve.jpg',1.0,.24,1.,238,120,False,900)
    c=alveja(abre(G+'IMG_0232.jpg')); tela(c,'caveira.jpg',.92,.25,1.,238,120,False,620)
    tela(abre(G+'4921BFC6-04F3-4D4A-84B7-B4765764CC67.png'),'cores.jpg',1.0,.22)
    for a in('IMG_2819','IMG_3749'): abre(G+a+'.JPG').save(f'fotos/{a}.jpg',quality=93)
    for a in('IMG_4341','IMG_4342','IMG_4345','IMG_4346','IMG_4347','IMG_4358'): abre(O+a+'.JPG').save(f'fotos/{a}.jpg',quality=93)
    abre(Z+'IMG_4430.JPG').save('fotos/IMG_4430.jpg',quality=93)
