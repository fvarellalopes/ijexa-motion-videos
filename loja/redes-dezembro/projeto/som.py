"""Mixagem: voz natural (leitura inteira, só corte de grave e volume) + atabaques + efeitos graves. python3 som.py v1 ... [--loja]  (--loja = versão TikTok Shop)"""
import sys,subprocess,re,json
import numpy as np, scipy.signal as sig
from scipy.io import wavfile
import motor
LOJA="--loja" in sys.argv
if LOJA: sys.argv.remove("--loja"); motor.LOJA=True
from videos import TODOS
from voz import limita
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
# leitura escolhida para cada vídeo (audio/voz3)
LEITURA={'v1':'v1-e','v1-loja':'v1-loja-a','v2':'v2-a','v2-loja':'v2-loja-b','v3':'v3-c','v3-loja':'v3-loja-b','v4':'v4-b','v4-loja':'v4-loja-b','v5':'v5-b','v5-loja':'v5-loja-c'}
CORTES=json.load(open('audio/voz3/cortes.json'))
def conta(x,a,b):
    """começo e fim dos sete números dentro da contagem: usa os 6 maiores silêncios"""
    h=SR//100; e=20*np.log10(np.sqrt(np.convolve(x**2,np.ones(2*h)/(2*h),'same')[::h])+1e-6); z=e[int(a*100):int(b*100)]<e.max()-34; r=[]; n=0
    for i,q in enumerate(list(z)+[False]):
        if q: n+=1
        else:
            if n: r.append((n,i-n,i))
            n=0
    r=sorted(sorted(r)[-6:],key=lambda q:q[1]); I=[a]+[a+q[2]/100 for q in r]; F=[a+q[1]/100 for q in r]+[b]; return list(zip(I,F))
def falas(nome):
    k=LEITURA[nome+SUF]; x=ler(f'audio/voz3/{k}.wav')[:,0]; x=sig.sosfiltfilt(sig.butter(2,65/(SR/2),'high',output='sos'),x)
    e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same')); x*=.13/np.sqrt(np.mean(x[e>.12*e.max()]**2))   # um volume só para a leitura toda: preserva a dinâmica natural
    L=dict(CORTES[k]['falas'])
    if 'rosas2' in L: L.update({f'num{i+1}':p for i,p in enumerate(conta(x,*L['rosas2']))}); del L['rosas2']
    o=sorted((p[0],p[1],i) for i,p in L.items()); R={}
    for j,(a,b,i) in enumerate(o):
        A=max(a-.06,(o[j-1][1]+a)/2 if j else 0); B=min(b+.22,(b+o[j+1][0])/2 if j+1<len(o) else len(x)/SR)
        y=x[int(A*SR):int(B*SR)].copy(); n=min(int(.025*SR),max(1,int((a-A)*SR))); m=max(1,int((B-b)*SR*.8)); y[:n]*=np.linspace(0,1,n); y[-m:]*=np.cos(np.linspace(0,np.pi/2,m)); R[i]=(y,a-A,b-a)
    return R
for nome in sys.argv[1:]:
    v,a=TODOS[nome](); N=int(v.dur*SR); voz=np.zeros(N); fx=np.zeros(N)
    fim=0; R=falas(nome)
    for f,t in a['voz']:
        x,pre,dl=R[f]; i=max(0,int((t+.03-pre)*SR)); n=min(len(x),N-i)
        if t+.03+dl>v.dur-.1 or t<fim+.05: print('AVISO voz',nome,f,round(t,2),'fim anterior',round(fim,2))
        voz[i:i+n]+=x[:n]; fim=t+.03+dl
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
        y=limita(mix*G); red=20*np.log10(np.abs(mix*G).max()/np.abs(y).max())
        p=f'provas/{nome}{SUF}.wav'; wavfile.write(p,SR,(y*32767).astype(np.int16)); L,P=mede(p)
        if abs(L+14)<.2: break
        G*=10**((-14-L)/20)
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'provas/{nome}{SUF}-mudo.mp4','-i',p,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',f'../entrega/{PASTA}/{v.nome}{FIM}.mp4'],check=True)
    print(nome+SUF,v.nome,round(v.dur,2),'s',L,'LUFS',P,'dBTP | limitador no pico',round(red,1),'dB')
