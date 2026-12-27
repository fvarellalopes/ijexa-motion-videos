"""Mixagem: voz tratada (voz.py) + atabaques + efeitos graves. python3 som.py v1 ... [--loja]  (--loja = versão TikTok Shop)"""
import sys,subprocess,re,json
import numpy as np, scipy.signal as sig
from scipy.io import wavfile
import motor
LOJA="--loja" in sys.argv
if LOJA: sys.argv.remove("--loja"); motor.LOJA=True
from videos import TODOS
from voz import trata,limita
PASTA,FIM=("tiktok-shop","-tiktok-shop") if LOJA else ("whatsapp","-whatsapp"); SUF="-loja" if LOJA else ""
SR=48000
def filt(x,f,tp,o=2):
    b,a=sig.butter(o,f/(SR/2),btype=tp); return sig.lfilter(b,a,x,axis=0)
def ler(arq,ss=0,d=None,ch=1):
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-i',arq]+(['-t',str(d)] if d else [])+['-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.float32).astype(float).reshape(-1,ch)
rng=np.random.default_rng(7)
def ar(d=.42):
    n=int(d*SR); q=rng.standard_normal(n); c=np.linspace(0,1,n)**1.6
    x=(filt(q,260,'low')*(1-c)+filt(filt(q,280,'high'),1400,'low')*c*.65)*np.hanning(n)**1.4; return x/abs(x).max()
def grave(d=.5):
    n=int(d*SR); t=np.arange(n)/SR; x=np.sin(2*np.pi*np.cumsum(96*(44/96)**(t/d))/SR)*np.exp(-t/.16)+.18*filt(rng.standard_normal(n),180,'low')*np.exp(-t/.04); x=np.tanh(x*1.25); return x/abs(x).max()
def mede(p):
    e=subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1])
for nome in sys.argv[1:]:
    v,a=TODOS[nome](); N=int(v.dur*SR); voz=np.zeros(N); fx=np.zeros(N)
    fim=0
    for f,t in a['voz']:
        x=trata(ler(f'audio/voz2/{f}.wav')[:,0])
        i=int(t*SR); n=min(len(x),N-i); 
        if n<len(x) or t<fim-.12: print('AVISO voz',nome,f,round(t,2),'fim anterior',round(fim,2))
        voz[i:i+n]+=x[:n]; fim=t+len(x)/SR
    for t in a['ar']:
        x=ar(); i=max(0,int((t-.22)*SR)); n=min(len(x),N-i); fx[i:i+n]+=x[:n]*.16
    for t in a['grave']:
        x=grave(); i=max(0,int(t*SR)); n=min(len(x),N-i); fx[i:i+n]+=x[:n]*.30
    m=ler('audio/flow_heavier_atabaques.m4a',.21+a['off']*1.63652,v.dur,2)[:N]; m=np.pad(m,((0,N-len(m)),(0,0))); m=filt(m,8500,'low'); m*=.078/np.sqrt(np.mean(m**2))
    np.save(f'provas/voz-{nome}{SUF}.npy',voz.astype(np.float32)); np.save(f'provas/fundo-{nome}{SUF}.npy',m[:,0].astype(np.float32)); e=np.abs(voz); al,rl=np.exp(-1/(SR*.015)),np.exp(-1/(SR*.24)); k=48; ed=e[:N//k*k].reshape(-1,k).max(1); g=np.zeros(len(ed)); y=0
    for i,z in enumerate(ed): y=z+(y-z)*((al if z>y else rl)**k); g[i]=y
    d=1-.60*np.clip(np.interp(np.arange(N),np.arange(len(g))*k,g)/.15,0,1); f=np.ones(N); nf=int(1.0*SR); f[-nf:]=np.cos(np.linspace(0,np.pi/2,nf))
    mix=(m*d[:,None]+fx[:,None])*f[:,None]+voz[:,None]
    G=1.
    for _ in range(4):
        y=limita(mix*G)
        p=f'provas/{nome}{SUF}.wav'; wavfile.write(p,SR,(y*32767).astype(np.int16)); L,P=mede(p)
        if abs(L+14)<.2: break
        G*=10**((-14-L)/20)
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'provas/{nome}{SUF}-mudo.mp4','-i',p,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',f'../entrega/{PASTA}/{v.nome}{FIM}.mp4'],check=True)
    print(nome+SUF,v.nome,round(v.dur,2),'s',L,'LUFS',P,'dBTP')
