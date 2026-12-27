"""Toques de terreiro, como os ogãs ensinam: a frase TUM/TÁ de UM atabaque na frente, o resto só acompanha.
O = TUM · o = tum leve · X = TÁ · x = tá leve · . = silêncio     agogô: A = agudo · G = grave
Desenhos medidos nas aulas do Ogã Raul Neves (ver GUIA-DE-TOQUES.md). python3 toques.py ijexa 24 saida.wav"""
import sys,os,json,subprocess
import numpy as np
SR=48000; AQUI=os.path.dirname(os.path.abspath(__file__)); BT=.40913   # BT = grade dos cortes dos vídeos
T={
 # TÁ TÁ · TUM · TÁ
 'ijexa':dict(frase='XX.O.X..',agogo='AA.G.GG.A.A.G.G.',caxixi='x.x.x.x.',pulso=BT*.4,fala='TÁ TÁ, TUM, TÁ'),
 # TUM, TÁ TÁ TUM, TÁ TUM TUM, TÁ TÁ TUM TUM TUM
 'cabula':dict(frase='OX.XO.XoO.XXOo.O',agogo='.G.G.GG.G.GG.G.G',caxixi='x.x.x.x.x.x.x.x.',pulso=BT*.4,fala='TUM TÁ TÁ, TUM TÁ TUM TUM, TÁ TÁ TUM TUM TUM'),
 # TUM, TÁ TÁ, TUM TUM, TÁ TÁ TÁ, TUM
 'congo':dict(frase='O..X..XoO.X.XX.o',agogo='G..G..G...G.G...',caxixi='x.x.x.x.x.x.x.x.',pulso=BT/3,fala='TUM TUM, TÁ TÁ, TUM TUM, TÁ TÁ TÁ'),
 # TUM TUM, TÁ TÁ (6/8, força no segundo de cada par)
 'barravento':dict(frase='O.xX.o',agogo='G.G.G.GG.G.G',caxixi='x..x..',pulso=BT/3,fala='TÁ TÁ, TUM TUM'),
 # TUM, TÁ TÁ TUM, TÁ TÁ TUM
 'nago':dict(frase='O.xXOxXo',agogo='',caxixi='x.x.x.x.',pulso=BT*.4,fala='TUM, TÁ TÁ TUM, TÁ TÁ TUM'),
}
def ler(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
_k={}
def kit():
    """só as batidas aprovadas em batidas/escolha.json: {'TUM':[[arquivo, segundo],...], ...}"""
    if not _k:
        for n,L in json.load(open(f'{AQUI}/batidas/escolha.json')).items():
            r=[]
            for arq,t in L:
                x=np.r_[np.zeros(2400),ler(f'{AQUI}/batidas/{arq}')]; a=int(t*SR); z=x[a:a+int(1.0*SR)]; p=int(np.argmax(np.abs(z[:7200]))); q=np.abs(z[:p+1]); k=int(np.argmax(q>.05*q.max())); s=z[max(0,k-24):].copy()
                d=dict(TUM=.55,TA=.30,AGUDO=.35,GRAVE=.40,CAXIXI=.12,ABAFADO=.10,PALMA=.30)[n]; m=int(d*SR); s=s[:m]; f=int(.35*len(s)); s[-f:]*=np.cos(np.linspace(0,np.pi/2,f))**2; s[:16]*=np.linspace(0,1,16); r.append(s/np.sqrt((s[:4800]**2).mean()))
            _k[n]=r
    return _k
def sala(y,seg=.30,ganho=.07):
    r=np.random.default_rng(3); n=int(seg*SR); t=np.arange(n)/SR; o=np.zeros_like(y); q=1<<int(np.ceil(np.log2(len(y)+n)))
    for c in(0,1):
        h=r.standard_normal(n)*np.exp(-t/(seg/5)); h[:int(.006*SR)]=0; F=np.fft.rfftfreq(n,1/SR); H=np.fft.rfft(h); H[F>5000]*=.15; H[F<180]*=.05; h=np.fft.irfft(H,n); h/=np.sqrt((h**2).sum()); o[:,c]=np.fft.irfft(np.fft.rfft(y.mean(1),q)*np.fft.rfft(h,q),q)[:len(y)]
    return y+ganho*o
def toca(nome,dur,seed=1,vol={},palmas=False,entra=None,pulso=None):
    """vol: frase, segundo (2º atabaque na mesma levada), agogo, caxixi, palma"""
    K=kit(); t=T[nome]; p=pulso or t['pulso']; y=np.zeros((int((dur+1)*SR),2)); r=np.random.default_rng(seed); G=dict(frase=1.,segundo=.22,agogo=.13,caxixi=.05,palma=.16)|vol; entra=entra or {}; ant={}
    def bate(som,q,v,pan,cala=None):
        L=K[som]; i=int(r.integers(len(L))); i=(i+1)%len(L) if len(L)>1 and ant.get(som)==i else i; ant[som]=i; s=L[i]; a=max(0,int(q*SR)); th=(pan+1)*np.pi/4; m=min(len(s),len(y)-a)
        if cala: m=min(m,int(cala*SR)); s=s[:m].copy(); f=min(m,int(.02*SR)); s[-f:]*=np.linspace(1,0,f)   # a mão seguinte abafa a pele
        if m>0: y[a:a+m]+=np.outer(s[:m],[np.cos(th),np.sin(th)])*v
    F=t['frase']; n=len(F); tot=int(np.ceil(dur/p))
    for i in range(tot):
        q=i*p; c=F[i%n]
        if c!='.':
            prox=next(j for j in range(1,n+1) if F[(i+j)%n]!='.')*p; v=(1. if c.isupper() else .55)*r.normal(1,.05); som='TUM' if c in'Oo' else 'TA'; g=1. if som=='TUM' else .92
            bate(som,q+r.normal(0,.003),v*g*G['frase'],0,prox+.015)
            if q>=entra.get('segundo',0): bate(som,q+.007+r.normal(0,.003),v*g*G['segundo'],-.6,prox+.015)
        A=t['agogo']
        if A and q>=entra.get('agogo',0) and A[i%len(A)]!='.': bate('AGUDO' if A[i%len(A)]=='A' else 'GRAVE',q+r.normal(0,.002),G['agogo']*r.normal(1,.06),.45)
        C=t['caxixi']
        if q>=entra.get('caxixi',0) and C[i%len(C)]!='.': bate('CAXIXI',q,G['caxixi']*(1. if i%4==0 else .6),-.4)
        if palmas and q>=entra.get('palma',0) and 'X..X..X.'[i%8]=='X': bate('PALMA',q,G['palma']*r.normal(1,.06),.2)
    y=sala(y)[:int(dur*SR)]; return y/np.abs(y).max()*.8
if __name__=='__main__':
    from scipy.io import wavfile
    y=toca(sys.argv[1],float(sys.argv[2])); wavfile.write(sys.argv[3],SR,(y*32767).astype(np.int16))
