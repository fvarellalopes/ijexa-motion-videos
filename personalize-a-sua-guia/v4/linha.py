"""Tempos fixos no pulso (120 bpm): cada fala entra no seu tempo. Grava site/tempo-<v>.json e avisa se uma fala passar da seguinte."""
import json
C=json.load(open('audio/voz/cortes.json')); LE={'loja':'loja-a','whats':'whats-d'}; DUR=46.5
INI={'1a':.10,'1b':2.12,'1c':2.75,'2a':4.10,'2b':6.55,'3a':8.05,'4a':10.15,'5a':14.10,'5b':16.55,'6a':18.15,'6b':20.55,'7a':22.15,'7b':26.50,'8a':28.10,'9a':32.03,'9b':33.05,'10a':34.35,'10b':37.05,'11a':40.30,'11b':42.80}
def linha(v):
    c=C[LE[v]]; o={}; V=[]; ks=list(INI)
    for k in ks: a,b=c[k]['a'],c[k]['b']; o[k]=dict(a=INI[k],b=round(INI[k]+b-a,3)); V.append((a,b,INI[k]))
    for k,n in zip(ks,ks[1:]):
        if o[k]['b']>o[n]['a']-.08: print('APERTADO',v,k,o[k]['b'],'->',n,o[n]['a'])
    if o[ks[-1]]['b']>DUR-.7: print('FIM APERTADO',v,o[ks[-1]]['b'])
    return dict(dur=DUR,c=o,voz=V,leitura=LE[v])
if __name__=='__main__':
    for v in LE: d=linha(v); json.dump(d,open(f'site/tempo-{v}.json','w')); print(v,d['dur'],{k:x['b'] for k,x in d['c'].items()})
