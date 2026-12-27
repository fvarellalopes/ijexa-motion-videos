import glob
from PIL import Image
m=Image.new("RGB",(1200,533))
for i,f in enumerate([251,313,401,457]):
 p=glob.glob('work-f74*/captured-frames/frame_%06d.jpg'%f)
 if p:m.paste(Image.open(p[0]).resize((300,533)),(i*300,0))
m.save("test2.jpg")
