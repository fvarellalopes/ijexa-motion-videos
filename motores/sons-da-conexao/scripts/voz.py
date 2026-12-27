import subprocess,numpy as np
from faster_whisper.vad import get_speech_timestamps,VadOptions
D='/caminho/compartilhado/prototipo-ijexa/sons/conexao/web/'
for f in('trilha-a-forte','aura','selo-1','selo-2'):
  a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+f+'.mp3','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy();a*=.5/abs(a).max()
  for c in(0,.7):
    s=get_speech_timestamps(a[int(c*16000):],VadOptions(threshold=.5));print(f,'cortando',c,[(round(x['start']/16000+c,2),round(x['end']/16000+c,2)) for x in s])
