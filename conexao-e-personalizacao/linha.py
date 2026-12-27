"""Tempos fixos no pulso (120 bpm): cada fala entra no seu tempo. Grava site/tempo-<v>.json e avisa se uma fala passar da seguinte."""
import json
C=json.load(open('audio/voz2/cortes.json')); LE={'loja':'f','whats':'f'}; DUR=49.5
INI={'1a':.15,'1b':4.50,'2a':8.10,'2b':11.10,'2c':14.20,'3a':19.15,'3b':23.20,'3c':27.20,'3d':31.20,'4a':35.30,'5a':40.10,'6a':45.00,'6b':47.00}  # folga mínima entre falas: 0,6 s
def linha(v):
    c=C[LE[v]]; o={}; V=[]; ks=list(INI)
    for k in ks: a,b=c[k]['a'],c[k]['b']; o[k]=dict(a=INI[k],b=round(INI[k]+b-a,3)); V.append((a,b,INI[k]))
    for k,n in zip(ks,ks[1:]):
        if o[k]['b']>o[n]['a']-.6: print('APERTADO',v,k,o[k]['b'],'->',n,o[n]['a'])
    if o[ks[-1]]['b']>DUR-.7: print('FIM APERTADO',v,o[ks[-1]]['b'])
    return dict(dur=DUR,c=o,voz=V,leitura=LE[v],arq=f'audio/voz2/{LE[v]}.wav')
if __name__=='__main__':
    for v in LE: d=linha(v); json.dump(d,open(f'site/tempo-{v}.json','w')); print(v,d['dur'],{k:x['b'] for k,x in d['c'].items()})
