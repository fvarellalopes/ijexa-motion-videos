"""Tratamento da voz: limpa, clara, sem saturação. trata(x,sr)->x a 48 kHz"""
import numpy as np, scipy.signal as sig
SR=48000
def _peq(x,f,db,q):
    A=10**(db/40); w=2*np.pi*f/SR; al=np.sin(w)/(2*q); c=np.cos(w); return sig.lfilter(np.array([1+al*A,-2*c,1-al*A])/(1+al/A),np.array([1+al/A,-2*c,1-al/A])/(1+al/A),x)
PRES=-7.5
def razao(x,a=2000,z=5000):
    F,P=sig.welch(x,SR,nperseg=4096); return 10*np.log10(P[(F>=a)&(F<z)].sum()/P[F<2000].sum()+1e-12)
def _env(x,at,rl,k=48):
    p=np.abs(x); m=len(p)//k*k; e=p[:m].reshape(-1,k).max(1); a,b=np.exp(-k/(SR*at)),np.exp(-k/(SR*rl)); y=0; o=np.empty(len(e))
    for i,z in enumerate(e): y=z+(y-z)*(a if z>y else b); o[i]=y
    return np.interp(np.arange(len(p)),np.arange(len(o))*k,o)
def abre(x):
    """devolve o brilho que o áudio de origem perdeu: replica 4–8 kHz em 8–14,5 kHz seguindo a própria voz (réplica espectral)"""
    f,t,Z=sig.stft(x,SR,nperseg=1024,noverlap=768); df=f[1]; M=np.abs(Z); a,b=int(4000/df),int(8000/df); O=Z.copy()
    hi=M[int(6000/df):b].mean(0)+1e-9
    for ini in(b,b+(b-a)):
        for k in range(b-a):
            j=ini+k
            if j*df>14500: break
            alvo=10**(-(5+9*(j*df-8000)/6500)/20); sb=M[a:b].mean(0)+1e-9; g=hi/sb*alvo*np.clip((j*df-7600)/900,0,1); n=Z[a+k]*g*np.exp(1j*2*np.pi*(ini-a)*256*np.arange(len(t))/1024)
            O[j]=Z[j]+n
    _,y=sig.istft(O,SR,nperseg=1024,noverlap=768); return np.r_[y,np.zeros(max(0,len(x)-len(y)))][:len(x)]
def trata(x):
    x=sig.sosfilt(sig.butter(3,80/(SR/2),'high',output='sos'),x); x=x/abs(x).max()*.5
    x=abre(x); x=_peq(x,240,-2,.9); x=_peq(x,6500,4,.8)
    for _ in range(3): x=_peq(x,3100,np.clip(PRES-razao(x),-6,4)*.9,.75)   # iguala a presença (2–5 kHz) entre as falas: clara, sem ficar estridente
    s=sig.sosfiltfilt(sig.butter(2,[5200/(SR/2),10500/(SR/2)],'band',output='sos'),x); es=_env(s,.002,.05); ev=_env(x,.005,.09)+1e-6; r=es/ev; g=np.minimum(1,(.34/np.maximum(r,1e-6))**.7); x=x-s*(1-g)   # segura os "s"
    e=_env(x,.006,.12); th=.30*e.max(); x=x*np.minimum(1,(th/np.maximum(e,1e-6))**(1-1/2.5))   # compressão leve 2,5:1
    e=_env(x,.01,.1); q=x[e>.12*e.max()]; return x*(.13/np.sqrt(np.mean(q**2)))
def limita(y,teto=.76):
    """limitador com antecipação (sem distorcer): y (n,2)"""
    from scipy.ndimage import maximum_filter1d,uniform_filter1d
    p=np.max(abs(sig.resample_poly(y,2,1,axis=0)),1)[:2*len(y)].reshape(-1,2).max(1); n=int(.004*SR); g=np.minimum(1,teto/np.maximum(maximum_filter1d(p,2*n+1),1e-9)); g=uniform_filter1d(g,n); 
    h=np.empty_like(g[::24]); r=1.; c=np.exp(-24/(SR*.06))
    for i,z in enumerate(np.minimum.reduceat(g,np.arange(0,len(g),24))): r=z if z<r else z+(r-z)*c; h[i]=r
    return y*np.minimum(g,np.interp(np.arange(len(g)),np.arange(len(h))*24,h))[:,None]
