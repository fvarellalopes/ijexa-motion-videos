"""Monta as batidas TUM: ataque do atabaque (rumpi-aberto) + ressonância do rum afinada na mesma nota."""
import numpy as np, json
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
from toques import ler,SR
R=ler('batidas/rumpi-aberto.wav'); G=ler('batidas/rum-grave.wav'); lp=butter(2,260,'low',fs=SR,output='sos')
def ini(x,s): a=x[int(s*SR):int((s+.95)*SR)]; q=abs(a); return a[max(0,int(np.argmax(q>.25*q.max()))-60):]
for i,(r,g) in enumerate([(1,0),(3,2),(5,4)]):
    a=ini(R,r); c=ini(G,g); k=121/69.; c=np.interp(np.arange(int(len(c)/k))*k,np.arange(len(c)),c); c=sosfilt(lp,c)
    n=int(.6*SR); y=np.zeros(n); a=a[:n]/abs(a).max(); c=c[:n]/abs(c).max()
    # alinha a fase do grave com a do ataque, para somar em vez de cancelar
    al=sosfilt(lp,np.r_[a,np.zeros(n)])[:n]; best=max(range(0,400,8),key=lambda d:float(np.dot(al[d:4800],c[:4800-d]))); y[:len(a)]+=a*.62; m=min(n-best,len(c)); e=np.ones(m); e[:192]=np.linspace(0,1,192); y[best:best+m]+=c[:m]*.75*e
    y*=np.exp(-np.maximum(0,np.arange(n)/SR-.12)/.16); y/=abs(y).max(); wavfile.write(f'batidas/tum-{"abc"[i]}.wav',SR,(np.r_[np.zeros(480),y*.85]*32767).astype(np.int16)); print(i,'atraso',best)
json.dump(dict(TUM=[[f'tum-{c}.wav',0] for c in 'abc'],TA=[['ta-1.wav',t] for t in (2.0,4.01,6.01)],AGUDO=[['agogo-agudo.wav',t] for t in (1,2,3)],GRAVE=[['agogo-baixo.wav',2.0],['agogo-baixo.wav',4.0]],CAXIXI=[['caxixi.wav',t] for t in (.04,2.02,4.04)],PALMA=[['palma.wav',t] for t in (2.01,3.01,4.01)]),open('batidas/escolha.json','w'),indent=1)
# TÁ com corpo: o tapa + um pouco do couro abafado por baixo
A=ler('batidas/ta-1.wav'); B=ler('batidas/abafado.wav')
for i,(t,u) in enumerate([(2.0,2),(4.01,3),(6.01,4)]):
    a=np.r_[np.zeros(2400),A][int(t*SR):int((t+.4)*SR)]; q=abs(a); a=a[max(0,int(np.argmax(q>.25*q.max()))-60):]; c=ini(B,u); n=int(.28*SR); y=np.zeros(n); y[:min(n,len(a))]+=a[:n]/abs(a).max()*.8; y[:min(n,len(c))]+=c[:n]/abs(c).max()*.62
    y/=abs(y).max(); wavfile.write(f'batidas/ta-{"abc"[i]}.wav',SR,(np.r_[np.zeros(480),y*.85]*32767).astype(np.int16))
e=json.load(open('batidas/escolha.json')); e['TA']=[[f'ta-{c}.wav',0] for c in 'abc']; json.dump(e,open('batidas/escolha.json','w'),indent=1)
