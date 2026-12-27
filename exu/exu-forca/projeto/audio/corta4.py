"""Separa cada frase da leitura inteira pelas pausas (programação dinâmica: as pausas que melhor casam com o tamanho de cada frase)."""
import json,glob,os,numpy as np
from scipy.io import wavfile
D=json.load(open('audio/falas.json')); C={}
for a in sorted(glob.glob('audio/voz3/*.wav')):
    k=os.path.basename(a)[:-4]; F=D['falas']+[D[k.split('-')[0]]]; ids=[f'{i+1}{"abc"[j]}' for i,f in enumerate(F) for j in range(len(f))]; tx=[s for f in F for s in f]
    sr,x=wavfile.read(a); x=x/32768.; h=sr//100; e=20*np.log10(np.sqrt(np.convolve(x**2,np.ones(2*h)/(2*h),'same')[::h])+1e-6); z=e<e.max()-38; v=np.where(~z)[0]; ini,fim=v[0],v[-1]; P=[]; n=0
    for i in range(ini,fim+1):
        if z[i]: n+=1
        else:
            if n>=8: P.append((i-n,i))
            n=0
    tam=np.array([len(s)+2 for s in tx],float); fala=(fim-ini-sum(q[1]-q[0] for q in P)); u=fala/tam.sum(); M=len(tx)
    nos=[(ini,ini)]+P+[(fim,fim)]; N=len(nos); best=np.full((M+1,N),1e9); de=np.zeros((M+1,N),int); best[0,0]=0
    for m in range(1,M+1):
        for j in range(1,N):
            for i in range(j):
                if best[m-1,i]>=1e9: continue
                d=nos[j][0]-nos[i][1]
                if d<15: continue
                c=best[m-1,i]+2.2*np.log(d/(u*tam[m-1]))**2-(min(nos[j][1]-nos[j][0],80)/45 if j<N-1 else 0)
                if c<best[m,j]: best[m,j]=c; de[m,j]=i
    j=N-1; cam=[j]
    for m in range(M,0,-1): j=de[m,j]; cam.append(j)
    cam=cam[::-1]; R={}
    for m in range(M):
        i,f=nos[cam[m]][1],nos[cam[m+1]][0]; R[ids[m]]=dict(a=round(i/100,2),b=round(f/100+.02,2),pausas=[(round((p-i)/100,2),round((q-i)/100,2)) for p,q in P if i<p and q<f])
    C[k]=R; print(k,round(best[M,N-1],2),' '.join(f"{n}:{r['a']}-{r['b']}({r['b']-r['a']:.1f})" for n,r in R.items())); print('   pausas da 6:',R['6a']['pausas'],'| 3b',R['3b']['pausas'],'| 5a',R['5a']['pausas'],'| 7c',R['7c']['pausas'],'| 8a',R['8a']['pausas'],'8b',R['8b']['pausas'])
json.dump(C,open('audio/voz3/cortes.json','w'),indent=0)
