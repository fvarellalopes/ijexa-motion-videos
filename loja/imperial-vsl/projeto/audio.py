import subprocess as sp,numpy as np
from scipy.io.wavfile import write,read
from scipy.signal import butter,sosfilt
R=48000
z=np.zeros(23*R)
for k,start,end,t,speed,gain in [(3,0,2.15,.08,1.065,1.12),(2,0,11.42,2.12,1.12,1),(2,17.65,19.97,12.35,1.04,1.08),(3,2.16,10.58,14.65,1.06,1.14)]:
 raw=sp.check_output(['ffmpeg','-v','error','-ss',str(start),'-t',str(end-start),'-i',f'bloco-0{k}.wav','-af',f'highpass=f=82,equalizer=f=320:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2.2,atempo={speed},acompressor=threshold=0.066:ratio=3:attack=6:release=90:makeup=2','-ar','48000','-f','f32le','-'])
 a=np.frombuffer(raw,dtype='<f4').copy()*gain
 a[:150]*=np.linspace(0,1,150);a[-500:]*=np.linspace(1,0,500)
 z[round(t*R):round(t*R)+len(a)]+=a
write('voz.wav',R,(np.tanh(z*1.6)*30000).astype('int16'))
sp.run(['python3','musica.py'],check=True)
_,music=read('trilha.wav');m=np.vstack([music[:15*R],music[12*R:]])/32768.
m[15*R-2400:15*R]*=np.linspace(1,0,2400)[:,None]
m[15*R:15*R+2400]*=np.linspace(0,1,2400)[:,None]
x=np.arange(len(m))/R
m*=np.interp(x,[0,.12,1.9,2.12,12.12,12.5,14.41,14.78,22.5,23],[.24,.12,.14,.105,.15,.11,.19,.11,.16,0])[:,None]
rng=np.random.default_rng(12)
for t in [2.1,5.18,8.6,12.34,14.65,18.25]:
 q=np.arange(16800)/R;j=round((t-.25)*R)
 s=sosfilt(butter(2,[550,4700],fs=R,btype='bandpass',output='sos'),rng.normal(size=len(q)))*np.sin(np.pi*q/.35)**3*.025
 m[j:j+len(s)]+=s[:,None]
for t,f in [(8.9,880),(14.68,660),(17.47,880),(18.38,1100),(18.51,1320)]:
 q=np.arange(24000)/R;j=round(t*R)
 m[j:j+len(q)]+=(np.sin(2*np.pi*f*q)*np.exp(-10*q)*(1-np.exp(-210*q))*.036)[:,None]
write('base.wav',R,(m*32767).astype('int16'))
sp.run(['ffmpeg','-v','error','-y','-i','voz.wav','-i','base.wav','-filter_complex','[0:a]pan=stereo|c0=c0|c1=c0[v];[v][1:a]amix=inputs=2:normalize=0,loudnorm=I=-15:LRA=7:TP=-1.8,aresample=48000','mix.wav'],check=True)
