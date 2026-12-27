"""Fotos do vídeo "Sem Exu, não se faz nada": escurece só o fundo da oficina (luz de vela). Dentro do contorno a peça fica com os pixels da foto. (roda no desktop)"""
from PIL import Image,ImageOps,ImageFilter,ImageDraw
import numpy as np
from concurrent.futures import ProcessPoolExecutor as P
L='../../exu-2612/baixados/luxo/'
C={'2894':[(.28,.07),(.2,.17),(.165,.3),(.165,.5),(.18,.62),(.21,.75),(.24,.87),(.3,.95),(.45,.99),(.62,.985),(.75,.88),(.78,.75),(.805,.6),(.84,.4),(.84,.2),(.77,.1),(.66,.05),(.4,.05)],
 '2895':[(.31,0),(.2,.07),(.165,.17),(.155,.35),(.165,.45),(.175,.55),(.185,.64),(.215,.7),(.215,.86),(.28,.93),(.42,.97),(.6,.96),(.74,.86),(.785,.75),(.815,.5),(.835,.3),(.835,.1),(.75,.04),(.66,0)],
 '2896':[(.22,0),(.115,.14),(.1,.25),(.105,.45),(.13,.55),(.155,.65),(.175,.78),(.22,.85),(.235,1),(.74,1),(.775,.88),(.795,.75),(.82,.65),(.845,.55),(.875,.4),(.9,.2),(.885,.07),(.72,0)],
 '2890':[(.6,.36),(.72,.40),(.9,.42),(1,.5),(1,.9),(.6,.9),(.45,.7)]}
def um(n):
    im=ImageOps.exif_transpose(Image.open(L+f'IMG_{n}.JPG')).convert('RGB'); w,h=im.size; m=Image.new('L',(w//4,h//4),0); ImageDraw.Draw(m).polygon([(x*w/4,y*h/4) for x,y in C[n]],fill=255)
    bl=18 if n!='2890' else 70; m=np.asarray(m.filter(ImageFilter.GaussianBlur(bl)).resize((w,h),Image.BILINEAR),np.float32)[...,None]/255; a=np.asarray(im,np.float32)
    g=a.mean(2,keepdims=True); f=(g*.55+a*.45)*np.array([1.05,.92,.78],np.float32)*(.24 if n!='2890' else .30); a=a*m+f*(1-m); Image.fromarray(a.clip(0,255).astype(np.uint8)).save(f'fotos/n-{n}.jpg',quality=94); return n
if __name__=='__main__':
    with P(4) as p: print(*p.map(um,C))
