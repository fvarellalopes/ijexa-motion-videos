import numpy as np,subprocess as sp
from scipy.io.wavfile import write
from pathlib import Path
R=48000
voz=np.zeros(R*20)
def read(path,channels=1):
 raw=sp.check_output(['ffmpeg','-v','error','-i',path,'-ac',str(channels),'-ar',str(R),'-f','f32le','-'])
 return np.frombuffer(raw,dtype='<f4').copy()
cues=[]
for i,t in enumerate([.14,2.7,5.48,7.94,10.4,12.9,15.04,17.61]):
 a=read(f'fala{i}.wav')
 nz=np.where(abs(a)>.004)[0]
 a=a[max(0,nz[0]-960):nz[-1]+3600]
 a*=.115/np.sqrt(np.mean(a*a))
 a[:240]*=np.linspace(0,1,240);a[-960:]*=np.linspace(1,0,960)
 j=round(t*R);print(i,t,t+len(a)/R)
 assert j+len(a)<=(i+1)*120000
 voz[j:j+len(a)]=np.tanh(a)
 cues.append((t,t+len(a)/R))
write('voz.wav',R,(voz*32767).astype('int16'))
music=read('trilha.wav',2).reshape(-1,2)
x=np.arange(len(voz))/R
gain=np.full(len(voz),.23)
for start,end in cues:gain=np.minimum(gain,np.interp(x,[start-.22,start,end,end+.34],[.23,.115,.115,.23]))
mix=music*gain[:,None]+voz[:,None]
write('soma.wav',R,mix.astype('float32'))
sp.run(['ffmpeg','-v','error','-y','-i','soma.wav','-af','loudnorm=I=-16:TP=-2:LRA=7,aresample=48000','-t','20','mix.wav'],check=True)
import re
def tm(t):return f'00:00:{t:06.3f}'
s=''.join(f'{i+1}\n{tm(a)} --> {tm(b)}\n{line}\n\n' for i,((a,b),line) in enumerate(zip(cues,Path("fala.txt").read_text().splitlines())))
Path("Narracao.srt").write_text(re.sub(r'(?<=\d)\.(?=\d)',',',s))
Path("Narracao.vtt").write_text("WEBVTT\n\n"+s)
