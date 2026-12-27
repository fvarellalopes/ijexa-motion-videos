import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('whisper-base',device='cpu',compute_type='int8',cpu_threads=4)
for f in sys.argv[1:]:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
    s,_=m.transcribe(x,language='pt',beam_size=5,condition_on_previous_text=False);print(f,'|',' '.join(q.text.strip() for q in s),flush=True)
