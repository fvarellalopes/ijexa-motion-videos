"""Som do reel das 223 contas: voz inteira (pausas extras entre blocos), vento baixo, mar na travessia e toques de vidro. Sem musica.
python3 audio/mix.py -> mix/reel.wav (o mesmo para as duas versoes)"""
import sys,os,subprocess,re,json,numpy as np,scipy.signal as sig
from scipy.io import wavfile
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,B+'/../../cristais-10mm-2412/projeto')
from voz import limita
SR=48000;t=json.loads(subprocess.check_output(['node','-p',f"JSON.stringify(require('{B}/projeto/tempos.js'))"]));F,DUR=t['FALAS'],t['DUR'];N=int(DUR*SR)
def ler(a):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',a,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
x=ler(B+'/audio/a.wav');x=sig.sosfiltfilt(sig.butter(2,65/(SR/2),'high',output='sos'),x);e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same'));x*=.13/np.sqrt(np.mean(x[e>.12*e.max()]**2))
voz=np.zeros(N);i=0
while i<len(F):   # blocos com o mesmo deslocamento saem juntos, sem emenda no meio
    j=i
    while j+1<len(F) and F[j+1][2]==F[i][2]:j+=1
    a=max(0,(F[i-1][1]+F[i][0])/2 if i else 0);b=(F[j][1]+F[j+1][0])/2 if j+1<len(F) else len(x)/SR
    y=x[int(a*SR):int(b*SR)].copy();n=int(.03*SR);y[:n]*=np.linspace(0,1,n);y[-n:]*=np.linspace(1,0,n);k=int((a+F[i][2])*SR);y=y[:N-k];voz[k:k+len(y)]+=y;i=j+1
T=np.arange(N)/SR;r=np.random.default_rng(3);rampa=lambda a,b,c,d:np.interp(T,[a,b,c,d],[0,1,1,0])
def ruido(f0,f1):
    y=np.stack([r.standard_normal(N),r.standard_normal(N)],1);y=sig.sosfilt(sig.butter(2,[f0/(SR/2),f1/(SR/2)],'band',output='sos'),y,axis=0);return y/np.sqrt(np.mean(y**2))
vento=ruido(90,520)*(.6+.4*np.sin(2*np.pi*T/7.3+1)*np.sin(2*np.pi*T/11.1))[:,None]*.011
mar=ruido(140,1900)*((.35+.65*(.5-.5*np.cos(2*np.pi*(T-40)/4.65))**1.6)*rampa(39.6,41.4,45.6,48.2))[:,None]*.030
terra=ruido(60,900)*(rampa(12.8,15,19.5,22.4)*(.6+.4*np.abs(np.sin(T*2.3))))[:,None]*.017
fx=np.zeros((N,2));S='/caminho/compartilhado/prototipo-ijexa/sons/wav/';C=[ler(S+f'conta-{k}.wav') for k in(1,2,3,4)]
def toque(t0,g,pan):
    y=C[r.integers(4)];q=int(t0*SR);n=min(len(y),N-q);y=y[:n];fx[q:q+n,0]+=y*g*np.sqrt(1-pan);fx[q:q+n,1]+=y*g*np.sqrt(pan)
for k in range(16):toque(.02+2.9*(k/16)**1.7+r.uniform(0,.05),r.uniform(.05,.13)*(1-k/24),r.uniform(.2,.8))
for t0 in(27.6,28.0,28.7,29.6):toque(t0,.07,r.uniform(.3,.7))
for t0 in(41.0,42.35,43.4,44.6,45.5):toque(t0,.06,r.uniform(.3,.7))
toque(46.45,.16,.5)
rev=np.exp(-np.arange(int(1.3*SR))/SR/.32)[:,None]*r.standard_normal((int(1.3*SR),2));rev=sig.sosfilt(sig.butter(2,[300/(SR/2),5200/(SR/2)],'band',output='sos'),rev,axis=0);rev/=np.sqrt((rev**2).sum(0));fx+=.55*sig.fftconvolve(fx,rev,axes=0)[:N]
fim=np.interp(T,[0,.25,DUR-1.4,DUR],[0,1,1,0])[:,None];mx=(vento+mar+terra+fx)*fim+voz[:,None]
def mede(p):
    e=subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1])
G=1.;p=B+'/mix/reel.wav'
for _ in range(4):
    y=limita(mx*G);wavfile.write(p,SR,(y*32767).astype(np.int16));L,P=mede(p)
    if abs(L+15)<.2:break
    G*=10**((-15-L)/20)
print(round(len(y)/SR,2),'s',L,'LUFS',P,'dBTP');print('fundo contra voz (dB):',round(20*np.log10(np.sqrt(np.mean((mx-voz[:,None])**2))/np.sqrt(np.mean(voz[np.abs(voz)>.01]**2))),1))
