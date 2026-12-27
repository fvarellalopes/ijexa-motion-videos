import sys,subprocess
import numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('/caminho/compartilhado/ijexa-videos-nov18/producao-motion/qa/whisper-base',device='cpu',compute_type='int8',cpu_threads=3)
for f in sys.argv[1:]:
    s,_=m.transcribe(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy(),language='pt',beam_size=5,condition_on_previous_text=False)
    print(f.split('/')[-1],'|',' '.join(x.text.strip() for x in s),flush=True)
