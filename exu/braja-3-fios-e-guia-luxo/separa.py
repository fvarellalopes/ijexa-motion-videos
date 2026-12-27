"""Separa as fotos reais por peça, na ordem da proposta. Só gira pela marca da câmera e recorta; nada é retocado."""
from PIL import Image,ImageOps,ImageDraw
import json,glob
o=lambda p:ImageOps.exif_transpose(Image.open('baixados/'+p)).convert('RGB')
I=[]
def s(arq,orig,cx=None,cy=None,l=None,a=None,nota=''):
    """cx,cy,l,a em pixels da foto reduzida a 1400 de largura"""
    im=o(orig); k=im.width/1400
    if cx: im=im.crop([int(v*k) for v in (cx-l/2,cy-a/2,cx+l/2,cy+a/2)])
    if max(im.size)>3000: im.thumbnail((3000,3000),Image.LANCZOS)
    im.save('fotos/'+arq,quality=94); I.append(dict(arquivo=arq,original=orig,tamanho=im.size,mostra=nota)); print(arq,im.size)
L='luxo-exu/'; B='braja-exu-3-fios/'
s(L+'02-no-manequim.jpg','luxo/IMG_2894.JPG',700,983,1326,1766,nota='peça inteira, dobrada no manequim')
s(L+'03-comprimento.jpg','luxo/IMG_2893.JPG',nota='queda longa, aberta')
s(L+'04-pingentes.jpg','luxo/IMG_2895.JPG',730,600,740,740,nota='7, tridente com pedra preta e chave')
s(L+'05-buzios.jpg','luxo/IMG_2895.JPG',375,760,700,933,nota='búzios duplos com contas pretas e vermelhas')
s(L+'06-caveiras-e-firma.jpg','luxo/IMG_2895.JPG',800,1547,640,640,nota='3 caveiras vermelhas e firma preta')
s(L+'07-firma-de-perto.jpg','luxo/IMG_2888.JPG',1050,860,420,420,nota='firma preta com ponto vermelho')
s(L+'08-nome-exu-gravado.jpg','luxo/IMG_2893.JPG',660,1185,430,430,nota='dois tubos dourados com EXU gravado')
s(L+'09-inteira-na-bancada.jpg','luxo/IMG_2891.JPG',nota='peça inteira, foto original')
s(B+'01-inteira-fundo-branco.jpg','braja-site-0.jpg',nota='versão tratada que já está no anúncio')
s(B+'02-no-manequim.jpg','braja/IMG_3829.JPG',nota='peça inteira, foto original')
s(B+'03-pingente.jpg','braja/IMG_3829.JPG',680,1530,620,620,nota='pingente de Exu, caveira e contas pretas com discos prateados')
s(B+'04-caveiras.jpg','braja/IMG_3829.JPG',690,465,920,920,nota='4 caveiras brancas no fio')
s(B+'05-firma.jpg','braja/IMG_3829.JPG',690,800,560,560,nota='firma preta e as sobras de fio para amarrar')
s(B+'06-fios-de-perto.jpg','braja/IMG_3828.JPG',310,700,460,460,nota='3 fios torcidos')
json.dump(I,open('fotos/origem.json','w'),ensure_ascii=False,indent=1)
for p in (L,B):
    fs=sorted(glob.glob('fotos/'+p+'*.jpg')); S=Image.new('RGB',(5*400,2*540),'white')
    for i,f in enumerate(fs):
        q=Image.open(f); q.thumbnail((390,520)); S.paste(q,(i%5*400,i//5*540)); ImageDraw.Draw(S).text((i%5*400+6,i//5*540+6),f.split('/')[-1],fill=(0,90,255))
    S.save('baixados/folhas/sep-'+p[:-1]+'.jpg',quality=88)
