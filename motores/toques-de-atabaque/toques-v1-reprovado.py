"""Toques de terreiro montados nota por nota a partir de batidas avulsas.
Leitura: O = som aberto/grave (tum) · X = tapa (tá) · - = toque abafado de preenchimento · . = silêncio
         agogô/gã: A = campana aguda · G = campana grave
Fontes dos desenhos em GUIA-DE-TOQUES.md. python3 toques.py cabula 24 saida.wav"""
import sys,os,glob,subprocess
import numpy as np
SR=48000; AQUI=os.path.dirname(os.path.abspath(__file__))
# pulso = duração de cada casinha em segundos, para casar com os cortes dos vídeos (BT = 0,40913 s)
BT=.40913
T={
 'cabula':dict(pulso=BT/3,ferro='.G.G.G' 'G.G.GG.G.G',rumpi='OX-XOXXOO-XXXO-O',le='OX.OOX.OOX.OOX.O',rum='O..XO..OO..X.O.O',caxixi='x-x-x-x-x-x-x-x-',bpm='110, 4 tempos'),
 'congo':dict(pulso=BT/3,ferro='G..G..G...G.G...',rumpi='O.-XX.-OO.-XXX-O',le='O.O.X.X.O.O.X.X.',rum='O--XX--OO--XX--O',caxixi='x.-.x.-.x.-.x.-.',bpm='110, 4 tempos'),
 'barravento':dict(pulso=BT/3,ferro='G.G.G.GG.G.G',rumpi='O.XXOOOX.X.O',le='O.XX.OO.XX.O',rum='O-XX-OO-XX-O',caxixi='x--x--x--x--',bpm='147, ternário (12/8)'),
 'ijexa':dict(pulso=BT*.4,ferro='AA.G.GG.A.A.G.G.',rumpi='X...X.O.X...X.O.',le='X...X.O.X...X.O.',rum='O.....O.......O.',caxixi='x-x-x-x-x-x-x-x-',bpm='92, 4 tempos'),
 'nago':dict(pulso=BT/3,ferro='........',rumpi='O-XXOXXO',le='O-XXOXXO',rum='O-XXOXXO',caxixi='x-x-x-x-',bpm='110, 4 tempos'),
}
for n,t in T.items(): assert len({len(t[k]) for k in('ferro','rumpi','le','rum','caxixi')})==1,(n,{k:len(t[k]) for k in('ferro','rumpi','le','rum','caxixi')})
def ler(f):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float); return x
def fatias(nome,dur=.9,rel=.22):
    """separa as batidas do arquivo; todas com o mesmo volume de pico"""
    x=np.r_[np.zeros(4800),ler(f'{AQUI}/batidas/{nome}.wav')]; h=240; e=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1)); pk=e.max(); on=[]
    for i in range(1,len(e)):
        if e[i]>rel*pk and e[i]>2.5*e[max(0,i-5):i].min() and (not on or i-on[-1]>70): on.append(i)
    r=[]
    for j,o in enumerate(on):
        z=x[max(0,o*h-720):]; a=np.abs(z[:4800]); k=int(np.argmax(a>.08*a.max())); ini=max(0,o*h-720)+max(0,k-48); fim=min(ini+int(dur*SR),(on[j+1]*h-720) if j+1<len(on) else len(x)); s=x[ini:fim].copy()
        if len(s)<.12*SR: continue
        s*=np.exp(-np.arange(len(s))/SR/(.17 if nome=='rum-grave' else .30))
        n=min(len(s),int(.06*SR)); s[-n:]*=np.linspace(1,0,n); s[:24]*=np.linspace(0,1,24); r.append(s/np.abs(s).max())
    return r
_k={}
def kit(**troca):
    if not _k:
        for n in('rum-grave','rum-tapa','rumpi-aberto','rumpi-tapa','le-aberto','le-tapa','abafado','agogo-agudo','agogo-grave','caxixi','palma'): _k[n]=fatias(n)
    return _k
def sala(y,seg=.38,ganho=.10):
    """sala pequena de madeira"""
    r=np.random.default_rng(3); n=int(seg*SR); t=np.arange(n)/SR; o=np.zeros_like(y)
    for c in(0,1):
        h=r.standard_normal(n)*np.exp(-t/(seg/5)); h[:int(.008*SR)]=0; F=np.fft.rfftfreq(n,1/SR); H=np.fft.rfft(h); H[F>5200]*=.15; H[F<140]*=.1; h=np.fft.irfft(H,n); h/=np.sqrt((h**2).sum())
        L=len(y)+n; q=1<<int(np.ceil(np.log2(L))); o[:,c]=np.fft.irfft(np.fft.rfft(y.mean(1),q)*np.fft.rfft(h,q),q)[:len(y)]
    return y+ganho*o
def toca(nome,dur,seed=1,vol={},palmas=False,entra=None,repique=True):
    """devolve o toque em estéreo. vol: ganho por instrumento; entra: {instrumento: segundo em que começa}"""
    K=kit(); t=T[nome]; p=t['pulso']; N=int(dur*SR); y=np.zeros((N+SR,2)); r=np.random.default_rng(seed); n=len(t['rum']); G=dict(rum=.95,rumpi=.60,le=.42,ferro=.16,caxixi=.11,palma=.22)|vol; entra=entra or {}
    PAN=dict(rum=0,rumpi=-.35,le=.38,ferro=.5,caxixi=-.55,palma=.1); ult={}
    def bate(inst,am,q,v):
        L=K[am]; i=int(r.integers(len(L))); i=(i+1)%len(L) if len(L)>1 and ult.get(am)==i else i; ult[am]=i; s=L[i]; a=max(0,int((q+r.normal(0,.0035))*SR)); m=min(len(s),len(y)-a); th=(PAN[inst]+1)*np.pi/4
        if m>0 and q<dur: y[a:a+m]+=np.outer(s[:m],[np.cos(th),np.sin(th)])*v*G[inst]*r.normal(1,.07)
    ciclos=int(np.ceil(dur/(n*p)))
    for c in range(ciclos):
        for i in range(n):
            q=(c*n+i)*p; ac=1.0 if i%(3 if n==12 else 4)==0 else .84
            for inst,ab,tp in(('rum','rum-grave','rum-tapa'),('rumpi','rumpi-aberto','rumpi-tapa'),('le','le-aberto','le-tapa')):
                if q<entra.get(inst,0): continue
                s=t[inst][i]
                if repique and inst=='le' and c%4==3 and i>=n-4: s='XOXX'[i-n+4]     # repique curto no fim de cada quatro voltas
                if s=='O': bate(inst,ab,q,ac)
                elif s=='X': bate(inst,tp,q,ac*(.62 if inst=='rum' else .8))
                elif s=='-': bate(inst,'abafado',q,.26)
            s=t['ferro'][i]
            if s in'AG' and q>=entra.get('ferro',0): bate('ferro','agogo-agudo' if s=='A' else 'agogo-grave',q,ac)
            s=t['caxixi'][i]
            if s!='.' and q>=entra.get('caxixi',0): bate('caxixi','caxixi',q,1 if s=='x' else .45)
            if palmas and 'X..X..X.'[i%8]=='X' and q>=entra.get('palma',0): bate('palma','palma',q,ac)   # palma do samba de roda
    y=sala(y)[:N]; return y/np.abs(y).max()*.8
if __name__=='__main__':
    from scipy.io import wavfile
    y=toca(sys.argv[1],float(sys.argv[2])); wavfile.write(sys.argv[3],SR,(y*32767).astype(np.int16))
