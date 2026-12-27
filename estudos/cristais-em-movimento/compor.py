import subprocess as sp,json,math
from PIL import Image,ImageDraw,ImageFilter
F=sp.Popen(['ffmpeg','-y','-loglevel','error','-i','base.mp4','-f','rawvideo','-pix_fmt','rgba','-video_size','1080x1920','-framerate','24','-i','pipe:0','-filter_complex','[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]','-map','[v]','-map','0:a','-c:a','copy','-c:v','libx264','-crf','16','-preset','veryfast','-threads','3','-movflags','+faststart','Cristais-3D.mp4'],stdin=sp.PIPE)
P=sp.Popen(['node','cena.js'],stdout=sp.PIPE)
for n,line in enumerate(P.stdout):
 im=Image.new('RGBA',(1080,1920))
 for i,(z,x,y,r,opacity,faces) in enumerate(json.loads(line)):
  if opacity<.01 or x+r*2<0 or x-r*2>1080:continue
  s=2 if r<125 else 1
  pad=int(r*1.7)+3
  layer=Image.new('RGBA',(2*pad*s,2*pad*s))
  pen=ImageDraw.Draw(layer)
  glint=(0,0,0)
  for depth,R,G,B,*xy in faces:
   pts=[((xx-x+pad)*s,(yy-y+pad)*s) for xx,yy in zip(xy[::2],xy[1::2])]
   pen.polygon(pts,(R,G,B,255))
   if R+G+B>glint[0]:glint=(R+G+B,*pts[0])
  glow=max(0,math.cos(n*.18+i*2.4))**12
  if glow>.02:
   _,cx,cy=glint
   for length in range(1,14):
    L=r*s*glow*length/16
    pen.line((cx-L,cy,cx+L,cy),fill=(255,246,209,255),width=max(1,12//length))
    pen.line((cx,cy-L,cx,cy+L),fill=(255,249,234,255),width=max(1,12//length))
  if s>1:layer=layer.resize((pad*2,pad*2),Image.Resampling.LANCZOS)
  if z>5:layer=layer.filter(ImageFilter.GaussianBlur(1.25))
  if opacity<1:layer.putalpha(layer.getchannel('A').point(lambda a:a*opacity))
  im.alpha_composite(layer,(x-pad,y-pad))
 F.stdin.write(im.tobytes())
 if n%48==0:print(n,flush=True)
F.stdin.close()
assert F.wait()==P.wait()==0 and n==479
