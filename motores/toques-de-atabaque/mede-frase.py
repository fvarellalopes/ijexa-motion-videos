"""Ouve de volta: acha cada batida da amostra e diz TUM ou TÁ pelo som, sem olhar a partitura; depois compara."""
import sys,numpy as np
from scipy.signal import butter,sosfilt
from toques import T,ler,SR
lo=butter(2,180,'low',fs=SR,output='sos'); hi=butter(2,900,'high',fs=SR,output='sos'); H=240
for nome in T:
    x=ler(sys.argv[1]+f'/{nome}.wav'); p=T[nome]['pulso']; F=T[nome]['frase']; L=sosfilt(lo,x); A=sosfilt(hi,x); mid=x
    ok=tot=0; rt=[];ra=[]; lido=''; err=[]
    n=int(len(x)/SR/p)-1
    ev=np.array([np.sqrt((x[i:i+H]**2).mean()) for i in range(0,len(x)-H,H)])
    for i in range(n):
        s=int(i*p*SR); w=slice(max(0,s-300),s+int(min(p,.1)*SR)); e0=np.sqrt((x[max(0,s-1500):max(1,s-400)]**2).mean()) if s>1500 else 0; e1=np.sqrt((x[s:s+2400]**2).mean())
        c=F[i%len(F)]; r=np.sqrt((L[w]**2).mean())/np.sqrt((A[w]**2).mean()); hit=e1>1.25*e0 and e1>.03*abs(x).max()
        g='.' if not hit else ('TUM' if r>2 else 'TA'); esp='.' if c=='.' else ('TUM' if c in 'Oo' else 'TA')
        tot+=1; ok+=g==esp
        if g!=esp: err.append((i%len(F),c,g,round(r,1)))
        if esp=='TUM': rt.append(r)
        if esp=='TA': ra.append(r)
    print(nome,F,f'{ok}/{tot} iguais','grave/agudo TUM',round(np.median(rt),1),'min',round(min(rt),1),'TA',round(np.median(ra),2),'max',round(max(ra),2),err[:8])
