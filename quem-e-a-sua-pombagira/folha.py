import sys
from PIL import Image,ImageDraw
v,s,*ts=sys.argv[1:]; fs=[f'provas/{v}-{float(t):.2f}.png' for t in ts]; w=int(s); h=w*16//9; c=min(6,len(fs)); S=Image.new('RGB',(c*(w+6),((len(fs)-1)//c+1)*(h+6)),'gray')
for i,f in enumerate(fs): m=Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS); ImageDraw.Draw(m).text((6,4),ts[i],fill='yellow'); S.paste(m,((i%c)*(w+6),(i//c)*(h+6)))
S.save(f'provas/folha-{v}.jpg',quality=90)
