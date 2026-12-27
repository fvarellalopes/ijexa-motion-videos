from PIL import Image
import sys
imgs=[Image.open('Oxum-'+k+'.jpg') for k in sys.argv[1:]]
m=Image.new('RGB',(1080,sum(i.height for i in imgs)))
y=0
for im in imgs:m.paste(im,(0,y));y+=im.height
m.thumbnail((900,1600));m.save('contato.jpg',quality=90)
