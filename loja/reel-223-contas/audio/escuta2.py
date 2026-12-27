import subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('whisper-base',device='cpu',compute_type='int8',cpu_threads=4)
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','../entrega/Reel-223-contas-whatsapp.mp4','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
for q in m.transcribe(x,language='pt',beam_size=5,condition_on_previous_text=False)[0]:print(round(q.start,1),round(q.end,1),q.text)
