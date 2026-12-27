"""Tempos do filme a partir da voz: escolhe a leitura, dá as pausas entre as partes e grava site/tempo-<v>.json"""
import json
C=json.load(open('audio/voz/cortes.json')); LE={'loja':'loja-d','whats':'whats-a'}
PAUSA=[.30,.45,.95,.80,.75,.60,.95,.75,.80,.60]; CAUDA=1.5
def linha(v):
    c=C[LE[v]]; g=sorted({int(k[:-1]) for k in c}); t=0; o={}; V=[]
    for i,n in enumerate(g):
        ks=sorted(k for k in c if k[:-1]==str(n)); t+=PAUSA[i]; a=c[ks[0]]['a']
        for k in ks: o[k]=dict(a=round(t+c[k]['a']-a,3),b=round(t+c[k]['b']-a,3))
        V.append((ks[0],ks[-1],round(t,3))); t+=c[ks[-1]]['b']-a
    return dict(dur=round(t+CAUDA,2),c=o,voz=V,leitura=LE[v])
if __name__=='__main__':
    for v in LE: d=linha(v); json.dump(d,open(f'site/tempo-{v}.json','w')); print(v,d['dur'],{k:x['a'] for k,x in d['c'].items()})
