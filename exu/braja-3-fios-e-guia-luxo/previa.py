"""Prévia única das fotos separadas (roda no desktop)"""
from PIL import Image,ImageDraw,ImageFont
import glob
F=lambda n,t:ImageFont.truetype({'s':'projeto/fontes/DMSerifDisplay-Regular.ttf','n':'projeto/fontes/NunitoSans-800.ttf'}[n],t)
L=[('braja-exu-3-fios','Brajá de Exu 3 fios',['1 Inteiro','2 No manequim','3 Pingente','4 Caveiras','5 Firma','6 Fios de perto']),
 ('luxo-exu','Guia Luxo Exu',['1 Inteira','2 No manequim','3 Comprimento','4 Pingentes','5 Búzios','6 Caveiras e firma','7 Firma de perto','8 Nome gravado','9 Na bancada'])]
W,c,a=2000,380,506; S=Image.new('RGB',(W,4000),(252,248,240)); d=ImageDraw.Draw(S); y=30
for p,t,N in L:
    d.text((30,y),t,font=F('s',70),fill=(120,16,28)); y+=100
    for i,(f,n) in enumerate(zip(sorted(glob.glob(f'fotos/{p}/*.jpg')),N)):
        q=Image.open(f); q.thumbnail((c,a),Image.LANCZOS); x=30+i%5*(c+10); Y=y+i//5*(a+70); S.paste(q,(x+(c-q.width)//2,Y+(a-q.height)//2)); d.text((x+c/2,Y+a+26),n,font=F('n',30),fill=(44,10,16),anchor='mm')
    y+=((len(N)-1)//5+1)*(a+70)+30
S.crop((0,0,W,y)).save('previa-fotos-separadas.jpg',quality=88); print(y)
