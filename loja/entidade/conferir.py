from pathlib import Path
import subprocess as s,json,os,time
from PIL import Image
for fmt,w,h in [('9x16',1080,1920),('4x5',1080,1350),('1x1',1080,1080),('16x9',1920,1080)]:
 for k in 'AB':
  for folder in ['masters','leves']:
   f=Path(folder)/('Entidade-'+fmt+'-'+k+'.mp4')
   while not f.exists() or s.run(['ffprobe','-v','error',str(f)],stderr=s.DEVNULL).returncode:time.sleep(3)
   j=json.loads(s.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(f)]))
   v,a=j['streams'];dims=(w,h) if folder=='masters' else (w*2//3,h*2//3)
   assert (v['width'],v['height'])==dims and int(v['nb_frames'])==480 and v['codec_name']=='h264' and a['codec_name']=='aac' and abs(float(j['format']['duration'])-20)<.06
   s.run(['ffmpeg','-v','error','-xerror','-i',str(f),'-f','null','-'],check=True)
   print(f,dims,v['nb_frames'],a['duration'],flush=True)
   times=[.4,2.2,3.55,4.6,6.6,9,11.6,13.4,15.45,16.7,17.95,19.8] if k=='A' and folder=='masters' else [.5,2.15,6.5,19.2]
   size=320 if folder=='masters' else 160
   expr='+'.join('eq(n\\,'+str(round(t*24))+')' for t in times)
   s.run(['ffmpeg','-v','error','-y','-i',str(f),'-vf',f'select={expr},scale={size}:-2,tile=4x{len(times)//4}','-frames:v','1','-q:v','2',folder+f.stem+'.jpg'],check=True)
