import subprocess as sp,json,time
from pathlib import Path
for k,(w,h) in zip(['9x16','4x5','1x1','16x9'],[(1080,1920),(1080,1350),(1080,1080),(1920,1080)]):
 for a in 'AB':
  name=f'Oxum-{k}-{a}'
  if name!="Oxum-16x9-B":continue
  while name not in Path('export.log').read_text().splitlines():
   time.sleep(2)
  for folder in ['masters','leves']:
   p=Path(folder)/(name+'.mp4')
   info=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,codec_name,nb_frames,duration:format=duration','-of','json',p]))
   v,s=info['streams']
   assert (v['width'],v['height'])==((w,h) if folder=='masters' else (w*2//3,h*2//3)) and int(v['nb_frames'])==480 and s['codec_name']=='aac' and abs(float(info['format']['duration'])-20)<.05,info
   sp.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',p,'-f','null','-'],check=True)
   print(p,info,flush=True)
   if folder=='masters':
    sp.run(['ffmpeg','-loglevel','error','-threads','2','-i',p,'-vf',"select='eq(n,20)+eq(n,63)+eq(n,98)+eq(n,140)+eq(n,198)+eq(n,324)+eq(n,398)+eq(n,455)',scale=270:-2,tile=4x2",'-frames:v','1','-y',name+'.jpg'],check=True)
    sp.run(['ffmpeg','-loglevel','error','-ss','1','-i',p,'-vf','crop=816:300:1092:370' if k=='16x9' else 'crop=1080:300:0:'+str({1920:1410,1350:1000,1080:750}[h]),'-frames:v','1','-y','ocr.png'],check=True)
    print(sp.check_output(['tesseract','ocr.png','stdout','-l','por','--psm','6']).decode(),flush=True)
