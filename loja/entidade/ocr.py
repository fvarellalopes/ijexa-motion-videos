import json,subprocess as sp,os
from PIL import Image
from io import BytesIO
os.environ['OMP_THREAD_LIMIT']='1'
for k in 'AB':
 cues=json.load(open('projeto/roteiros.json'))[1]
 lines=cues[:17] if k=='A' else [[a-20,c] for a,c in cues[17:]]
 for i,(a,c) in enumerate(lines):
  t=(a+(lines+[[20 if k=='A' else 3.5]])[i+1][0])/2
  raw=sp.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',f'masters/Entidade-9x16-{k}.mp4','-vf','crop=1080:116:0:1438,format=gray,negate','-frames:v','1','-f','image2pipe','-vcodec','png','-'])
  result=sp.run(['tesseract','stdin','stdout','-l','por','--psm','7'],input=raw,capture_output=True).stdout.decode().strip()
  print(c,'=',result,flush=True)
