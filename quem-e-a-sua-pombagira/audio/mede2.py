import json,re,sys,numpy as np
from scipy.io import wavfile
C=json.load(open('audio/voz2/cortes.json')); F=json.load(open('audio/falas.json')); tx=[s for f in F['falas']+[F['loja']] for s in f]
sil=lambda s: len(re.findall(r'[aeiouáéíóúâêôãõà]+',s.lower()))
for k,c in C.items():
    ks=list(c); sr,x=wavfile.read(f'audio/voz2/{k}.wav'); x=x/32768.; w=int(.02*sr); e=np.sqrt(np.convolve(x**2,np.ones(w)/w,'same')); pk=e.max()
    print(k,'| síl/s',' '.join('%s:%.1f'%(i,sil(t)/(c[i]['b']-c[i]['a'])) for i,t in zip(ks,tx)),'\n   pausas',' '.join('%.2f'%(c[ks[i+1]]['a']-c[ks[i]]['b']) for i in range(len(ks)-1)),'| pausas internas >0.3:',[(i,p) for i in ks for p in c[i]['pausas'] if p[1]-p[0]>.3])
