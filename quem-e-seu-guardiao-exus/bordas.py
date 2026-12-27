"""Confere se alguma fala começa ou termina com som cortado: nível da leitura na borda de cada trecho, em dB abaixo do pico da voz."""
import json,numpy as np
from scipy.io import wavfile
T=json.load(open('site/tempo-loja.json')); sr,x=wavfile.read(T['arq']); x=x/32768.; w=int(.015*sr); e=np.sqrt(np.convolve(x**2,np.ones(w)/w,'same')); pk=e.max(); db=lambda t:20*np.log10(e[min(len(e)-1,max(0,int(t*sr)))]/pk+1e-7); V=T['voz']; ks=list(T['c'])
for i,(a,b,t) in enumerate(V):
    pre=min(.10,a-V[i-1][1]-.05) if i else min(.10,a); pos=min(.32,V[i+1][0]-b-.05) if i+1<len(V) else .32
    fol=(V[i+1][2]-(t+b-a)) if i+1<len(V) else T['dur']-(t+b-a)
    print(f"{ks[i]} entra {t:5.2f} sai {t+b-a:5.2f} | dura {b-a:.2f} | antes {pre:.2f}s ({db(a-pre):4.0f} dB) depois {pos:.2f}s ({db(b+pos):4.0f} dB) | silêncio até a próxima {fol:.2f}s")
