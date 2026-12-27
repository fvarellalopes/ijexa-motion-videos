"""Separa as 6 falas da leitura inteira pelas pausas, sem transcrever: escolhe as 5 pausas que melhor casam com o tamanho de cada frase. python3 audio/corta.py"""
import json,glob,os,sys,itertools
import numpy as np
from scipy.io import wavfile
sys.path.insert(0,'audio'); from gera3 import G,T
C={}
for a in sorted(glob.glob('audio/voz3/*.wav')):
    k=os.path.basename(a)[:-4]; ids=G[k.rsplit('-',1)[0]]; sr,x=wavfile.read(a); x=x/32768.; h=sr//100
    e=20*np.log10(np.sqrt(np.convolve(x**2,np.ones(2*h)/(2*h),'same')[::h])+1e-6); lim=e.max()-38; z=e<lim; v=np.where(~z)[0]; ini,fim=v[0],v[-1]; P=[]; n=0
    for i in range(ini,fim+1):
        if z[i]: n+=1
        else:
            if n>=12: P.append((i-n,i))
            n=0
    tam=np.array([len(T[i]) for i in ids],float); best=None
    for c in itertools.combinations(P,5):
        I=[ini]+[q[1] for q in c]; F=[q[0] for q in c]+[fim]; d=np.array([f-i for i,f in zip(I,F)],float)
        if d.min()<=40: continue
        r=np.log((d/d.sum())/(tam/tam.sum())); s=(r**2).sum()*3-sum(q[1]-q[0] for q in c)/60
        if best is None or s<best[0]: best=(s,I,F,c)
    s,I,F,c=best; C[k]=dict(falas={n:[round(i/100,3),round(f/100+.02,3)] for n,i,f in zip(ids,I,F)},volta={n:[round((q[1]-i)/100,2) for q in P if i<q[0] and q[1]<f] for n,i,f in zip(ids,I,F)})
    print(k,C[k]['volta'])
json.dump(C,open('audio/voz3/cortes.json','w'),indent=0)
