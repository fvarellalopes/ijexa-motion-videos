from pathlib import Path
import json,subprocess as sp
def hashv(f):return sp.check_output(['ffmpeg','-v','error','-i',f,'-map','0:v','-c','copy','-f','hash','-'])
for f in sorted(Path('../movimento-rua').glob('*.mp4'),reverse=True):
 target=Path('saida')/((f.stem if f.stem!='Movimento' else 'Movimento-9x16')+'-voz.mp4')
 sp.run(['ffmpeg','-y','-v','error','-i',f,'-i','projeto/mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',target],check=True)
 assert hashv(f)==hashv(target)
 j=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',target]))
 v,a=j['streams']; assert int(v['nb_frames'])==480 and float(a['duration'])==20 and a['codec_name']=='aac'
 sp.run(['ffmpeg','-v','error','-xerror','-i',target,'-f','null','-'],check=True)
 print(target,v['width'],v['height'],flush=True)
