"""Tempos fixos no pulso (120 bpm): pergunta, 12 Exus (um a cada 2 s), personalização (15 s), 10 Exus, fecho. Grava site/tempo-<v>.json e avisa se uma fala encostar na seguinte."""
import json
C=json.load(open('audio/voz/cortes.json')); F=json.load(open('audio/falas.json'))['falas']; X=json.load(open('src/pombagiras.json')); LE='a'
FORA=[sorted(C[LE])[9]]  # a fala "Maria Navalha" saiu do vídeo (pedido da equipe, 27/12)
DM,NA,TA,NX=2,9,5,len(X); TI1=TA+NA*DM; TB=TI1+15; TZ=TB+(NX-NA)*DM; TF=TZ+8; TG=TF+5; DUR=TG+5; tx=[s for f in F for s in f]
INI=[.30,3.0]+[TA+k*DM+.22 for k in range(NA)]+[TI1+.15,TI1+4.2,TI1+8.2,TI1+12.2]+[TB+k*DM+.22 for k in range(NX-NA)]+[TZ+.25,TZ+3.75,TF+.4,TG+.5,TG+2.5]
def linha(v):
    c=C[LE]; ks=[k for k in sorted(c) if k not in FORA]; assert len(ks)==len(INI)==len(tx),(len(ks),len(INI),len(tx)); o={}; V=[]
    for k,t in zip(ks,INI): a,b=c[k]['a'],c[k]['b']; o[k]=dict(a=round(t,3),b=round(t+b-a,3)); V.append((a,b,round(t,3)))
    for k,n in zip(ks,ks[1:]):
        if o[k]['b']>o[n]['a']-.6: print('APERTADO',v,k,o[k]['b'],'->',n,o[n]['a'])
    if o[ks[-1]]['b']>DUR-.7: print('FIM APERTADO',v,o[ks[-1]]['b'])
    return dict(dur=DUR,c=o,voz=V,leitura=LE,arq=f'audio/voz/{LE}.wav',txt=tx,DM=DM,NA=NA,TA=TA,NX=NX,TI1=TI1,TB=TB,TZ=TZ,TF=TF,TG=TG)
if __name__=='__main__':
    for v in ('loja','whats'): d=linha(v); json.dump(d,open(f'site/tempo-{v}.json','w'),ensure_ascii=False); print(v,d['dur'],len(d['voz']))
