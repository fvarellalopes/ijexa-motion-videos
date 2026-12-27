import glob,sys
from PIL import Image
f=sorted(glob.glob('provas/q-*.jpg'));w=int(sys.argv[1]) if len(sys.argv)>1 else 360;c=int(sys.argv[2]) if len(sys.argv)>2 else 6;h=w*16//9
im=Image.new('RGB',(c*(w+6),((len(f)+c-1)//c)*(h+6)),'gray')
for i,x in enumerate(f):im.paste(Image.open(x).resize((w,h),Image.LANCZOS),(i%c*(w+6),i//c*(h+6)))
im.save('provas/folha.png');print([x[9:-4] for x in f])
