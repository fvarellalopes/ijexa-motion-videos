"""Tempos do filme a partir da voz: escolhe a leitura, dá as pausas entre as partes, abre um respiro entre as opções e grava site/tempo-<v>.json"""
import json
C=json.load(open('audio/voz/cortes.json')); LE={'loja':'loja-c','whats':'whats-b'}
PAUSA=[.30,.40,.60,.50,.55,.60,.60,.60,1.0,.60,.45]; CAUDA=1.4
REFS={'loja-c':{'2b':[0,.79,1.65,2.44,3.08],'3b':[0,.88,1.85,2.73],'5b':[0,.78,1.49,2.59],'6b':[0,.71,1.63,2.45],'7b':[0,.84,1.47,2.27,3.06],'8b':[0,.51,1.15]},
 'whats-b':{'2b':[0,.82,1.66,2.45,3.22],'3b':[0,.90,1.94,2.85],'5b':[0,.80,1.50,2.64],'6b':[0,.66,1.61,2.42],'7b':[0,.80,1.39,2.13,2.91],'8b':[0,.50,1.16]}}   # começo de cada palavra na leitura
MAIS={'2b':[0]*4,'3b':[.10]*3,'5b':[.05,.05,.05],'6b':[.05,.08,.08],'7b':[.06]*4,'8b':[.10,.10]}
def linha(v):
    c=C[LE[v]]; REF=REFS[LE[v]]; g=sorted({int(k[:-1]) for k in c}); t=0; o={}; V=[]; pal={}
    for i,n in enumerate(g):
        ks=sorted(k for k in c if k[:-1]==str(n)); t+=PAUSA[i]; ini=c[ks[0]]['a']; x0=ini; d=t-ini   # d = tempo do filme menos tempo da leitura
        for k in ks:
            a,b=c[k]['a'],c[k]['b']; A=a+d
            if k in REF:
                pal[k]=[round(A,3)]
                for r,m in zip(REF[k][1:],MAIS[k]):
                    p=min(c[k]['pausas'],key=lambda q:abs(q[1]-r)); corte=a+(p[0]+p[1])/2
                    if m: V.append((round(x0,3),round(corte,3),round(x0+d,3))); x0=corte; d+=m
                    pal[k].append(round(a+p[1]+d,3))
            o[k]=dict(a=round(A,3),b=round(b+d,3))
        V.append((round(x0,3),round(c[ks[-1]]['b'],3),round(x0+d,3))); t=c[ks[-1]]['b']+d
    pal['2b'].append(round(o['2b']['b']-.70,3))
    return dict(dur=round(t+CAUDA,2),c=o,pal=pal,voz=V,leitura=LE[v])
if __name__=='__main__':
    for v in LE: d=linha(v); json.dump(d,open(f'site/tempo-{v}.json','w')); print(v,d['dur'],d['pal'])
