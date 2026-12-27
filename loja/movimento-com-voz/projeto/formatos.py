from pathlib import Path
import subprocess as sp
import json
root=Path('..')
def run(*args):
 sp.run(['ffmpeg','-nostdin','-v','error','-y',*map(str,args)],check=True)
def check(f,w,h):
 data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',f]))
 v,a=data['streams']
 assert (v['width'],v['height'],int(v['nb_frames']),a['codec_name'])==(w,h,480,'aac')
 assert abs(float(data['format']['duration'])-20)<.08
 run('-xerror','-i',f,'-f','null','-')
 print(f,w,h,v['nb_frames'],a['duration'],flush=True)
base=root/'Movimento.mp4'
check(base,1080,1920)
for w,h,fmt in [(1080,1920,'9x16'),(1080,1350,'4x5'),(1080,1080,'1x1'),(1920,1080,'16x9')]:
 f=root/f'Movimento-{fmt}.mp4'
 if w==1080 and h==1920:f=base
 else:
  sw={1350:838,1080:670}[h]
  x=(w-sw)//2
  vf=f'crop=1080:1740:0:0,scale={sw}:{h},setsar=1,pad={w}:{h}:{x}:0:0x330810'
  for j in [x-16,w-x+14]:
   vf+=f',drawbox=x={j}:y=0:w=2:h=ih:c=0xdba155:t=fill'
  if w==1920:
   vf+=",drawtext=fontfile=italico.otf:text='Sua guia,':fontcolor=0xffe8bf:fontsize=112:x=92:y=440,drawtext=fontfile=sans.otf:text='CONTAS DE IJEXÁ':fontcolor=0xeaba77:fontsize=36:x=118:y=592,drawtext=fontfile=italico.otf:text='do seu jeito.':fontcolor=0xffe8bf:fontsize=95:x=1375:y=450,drawtext=fontfile=sans.otf:text='(46) 92000-2084':fontcolor=0xeaba77:fontsize=40:x=1454:y=593"
  run('-i',base,'-vf',vf,'-c:v','libx264','-threads','3','-preset','veryfast','-crf',17,'-c:a','copy','-movflags','+faststart',f)
  check(f,w,h)
 light=root/f'Leve-{fmt}.mp4'
 run('-i',f,'-vf','scale=1280:720' if w>h else 'scale=720:-2','-c:v','libx264','-threads','3','-preset','veryfast','-crf',22,'-c:a','copy','-movflags','+faststart',light)
 check(light,w*2//3,h*2//3)
 for src in [f,light]:
  times=[.7,1.8,2.51,4.3,6.9,8.2,9.3,11.9,14.4,16.7,18.6,19.94] if src==f else [1.8,4.3,14.4,19.92]
  expr='+'.join('eq(n\\,'+str(round(t*24))+')' for t in times)
  run('-i',src,'-vf',f'select={expr},scale={300 if f==src else 160}:-2,tile=4x{len(times)//4}','-frames:v',1,'-q:v',2,src.with_suffix('.jpg'))
