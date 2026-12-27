"""Tempos do filme a partir da voz: escolhe a leitura, dá as pausas entre as partes, abre um respiro entre as opções e grava site/tempo-<v>.json"""
import json
C=json.load(open('audio/voz/cortes.json')); LE={'loja':'loja-a','whats':'whats-d'}
PAUSA=[.30,.40,.65,.50,.70,.65,.65,.70,.55,.65,.50]; CAUDA=1.4
REF={'2b':[4.14,.78,1.64,2.37,2.98],'3b':[3.29,.88,1.89,2.75],'5b':[2.91,.78,1.47,2.49],'6b':[3.72,.64,1.59,2.38,3.2],'7b':[3.39,.80,1.43,2.20,2.93]}   # começo de cada palavra
MAIS={'2b':[0]*4,'3b':[.15]*3,'5b':[.1,.1,.5],'6b':[0,0,.45,.45],'7b':[.1]*4}
def linha(v):
    c=C[LE[v]]; g=sorted({int(k[:-1]) for k in c}); t=0; o={}; V=[]; pal={}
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
    pal['8b']=[round(o['8a']['b']-.29,3),o['8b']['a'],round(o['8b']['a']+.52,3)]   # a leitura diz 'fios, um' junto; 'três' e 'ou sete' vêm depois
    pal['2b'].append(round(o['2b']['b']-.70,3)); m=pal['5b']; pal['5b']=m[:3]+[round(m[3]-.66,3),m[3]]; m=pal['6b']; pal['6b']=m[:3]+[round(m[3]-.62,3),m[3],round(m[4]-.62,3),m[4]]
    return dict(dur=round(t+CAUDA,2),c=o,pal=pal,voz=V,leitura=LE[v])
if __name__=='__main__':
    for v in LE: d=linha(v); json.dump(d,open(f'site/tempo-{v}.json','w')); print(v,d['dur'],d['pal'])
