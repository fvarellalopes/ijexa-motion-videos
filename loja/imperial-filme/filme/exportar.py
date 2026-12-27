import json,subprocess as sp,pathlib,sys
from pathlib import Path
d=Path('..')
shots=json.load(open('roteiros.json'))
def run(args):sp.run(args,check=True)
for x in ['masters','leves','textos']: (d/x).mkdir(exist_ok=True)
for key,wh in [('9x16',(1080,1920)),('4x5',(1080,1350)),('1x1',(1080,1080)),('16x9',(1920,1080))]:
 w,h=wh
 for hook in 'AB':
  stem=f'Oxum-{key}-{hook}'
  if len(sys.argv)>1 and stem not in sys.argv:continue
  def clock(s):return f'00:00:{s:06.3f}'
  cues=''
  for i,shot in enumerate(shots[:-1]):
   a=shot[0];b=shots[i+1][0];title,sub=(shots[-1] if hook=='B' and i==0 else shot)[-2:]
   cues+=f'{i+1}\n{clock(a)} --> {clock(b)}\n{title}\n{sub}\n\n'
  (d/'textos'/(stem+'.vtt')).write_text('WEBVTT\n\n'+cues)
  (d/'textos'/(stem+'.srt')).write_text(cues.replace('.000',',000').replace('.500',',500').replace('.250',',250'))
  source=d/'final-1920-1080.mp4'
  master=d/'masters'/(stem+'.mp4')
  base=['ffmpeg','-y','-v','error','-threads','2','-i',str(source),'-i','trilha.wav','-filter_complex_threads','2']
  f='[0:v]trim=end_frame=480[v]' if hook=='A' else '[2:v]trim=end_frame=60,setpts=PTS-STARTPTS[r];[0:v]trim=start_frame=60:end_frame=480,setpts=PTS-STARTPTS[s];[r][s]concat=n=2:v=1:a=0[v]'
  if hook=='B':base+=['-ss','20','-threads','1','-i',str(source)]
  if key=='9x16':f+=';[v]null[out]'
  else:
   f+=';[v]split[im][type];[im]crop=1080:1296:0:0[photo];'
   if key=='16x9':
    f+='[photo]scale=900:1080,pad=1080:1080:90:0:0xfdfdfd[pic];[type]crop=1080:624:0:1296,scale=840:486,pad=840:1080:0:322:0x25150e,drawbox=x=0:y=320:w=840:h=2:c=0xb58245:t=fill,drawbox=x=0:y=808:w=840:h=2:c=0xb58245:t=fill[panel];[2:v]scale=184:184,format=rgba,geq=r=r(X\\,Y):g=g(X\\,Y):b=b(X\\,Y):a=255*lt(hypot(X-92\\,Y-92)\\,90)[logo];[panel][logo]overlay=328:90[tt];[pic][tt]hstack[out]'
    if hook=='B':f=f.replace('[2:v]scale','[3:v]scale')
    base+=['-i','logo.png']
   else:
    ph=960 if h==1350 else 720
    bottom=h-ph
    f+=f"[photo]split[full][close];[full]scale={int(ph*5/6)}:{ph},pad=1080:{ph}:(ow-iw)/2:0:0xfdfdfd,setsar=1[whole];[close]crop=1080:{ph}:0:{(1296-ph)//2}[macro];[whole][macro]overlay=enable='lt(t,10)+gte(t,17.5)'[pic];[type]crop=1080:{bottom}:0:{1296+266-bottom//2}[tt];[pic][tt]vstack[out]"
  run(base+['-filter_complex',f,'-map','[out]','-map','1:a','-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(master)])
  run(['ffmpeg','-v','error','-y','-threads','2','-i',str(master),'-vf',f'scale={w*2//3}:{h*2//3},setsar=1','-threads','3','-preset','veryfast','-crf','22','-c:a','copy','-movflags','+faststart',str(d/'leves'/master.name)])
  print(stem,flush=True)
