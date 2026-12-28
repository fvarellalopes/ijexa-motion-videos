"""Linha do tempo de "A guia arrebentou. Descarta ou refaz?": começo de cada cena, hora de cada frase e legendas SRT/VTT.
Grava site/tempo-arrebentou.json e as legendas. python3 linha-arrebentou.py [leitura] [pasta das legendas]"""
import json,sys,os
LE=sys.argv[1] if len(sys.argv)>1 else 'm'; SAI=sys.argv[2] if len(sys.argv)>2 else 'provas'
C=json.load(open('audio/vozr/cortes.json'))[LE]; F=json.load(open('audio/falas-arrebentou.json'))['falas']; tx=[s for f in F for s in f]
# começo de cada cena (1 a 9) e fim do vídeo
T=[0,4.6,11.6,19.0,28.0,38.0,48.0,53.6,59.2,64.0]
# quando cada frase começa
INI=[.50,2.60, 5.00,6.50, 12.60, 19.40,22.80, 28.50,33.60, 38.50,44.30, 48.40,49.90,51.20, 54.20, 59.70]
# trocas dentro das cenas: João para Ana na 3; mãos para trouxinha na 4; Ana para o fio novo na 6
CORTES={'3':15.3,'4':24.2,'5':33.5,'6':[43.9,46.0]}
# falas na tela, uma a quatro palavras por vez (a cena 1 não tem: o título fixo já é a fala)
LEG=[[],[],["Primeiro, calma."],["Às vezes","é só o fio","que cansou,","de tempo,","suor e atrito."],["Mas muita casa","ensina:","ela pode ter","segurado","algo ruim","no seu lugar."],
 ["Não dá nó","nem põe de volta","no pescoço."],["Junta as contas","num pano limpo","e leva pra quem","cuida de você","no terreiro."],["Na casa do João,","a guia é","descarregada","e despachada."],["Ela segurou","no lugar dele,","então ninguém","monta de novo."],
 ["Na casa da Ana,","a guia é","descarregada,","limpa, refeita","e consagrada."],["A carga já saiu,","então as contas","voltam a servir."],["Quem tá certo?"],["Os dois."],["Cada um ouviu|a sua casa."],["Se a sua casa","pedir uma guia nova,","a gente monta","do seu jeito."],["E na sua casa:","descarta ou refaz?"]]
# textos fixos no alto: entram depois que a fala parecida já passou
FIXO=[[8.9,11.6,"Pode ser só o fio"],[14.2,19.0,"Na fé de muitas casas, ela protegeu"],[22.2,24.2,"1 Junte"],[24.2,25.5,"2 Guarde"],[25.5,28.0,"3 Pergunte à sua casa"],[32.4,38.0,"Casa do João: despacha"],[42.4,48.0,"Casa da Ana: refaz"]]
SEGURA={12:51.1,13:T[7],14:T[8],15:T[9]}   # "Os dois." fica em destaque até a fala seguinte # a última legenda destas frases fica até o fim da cena
ks=sorted(C); assert len(ks)==len(INI)==len(tx),(len(ks),len(INI),len(tx)); c={}; V=[]
for k,t in zip(ks,INI): a,b=C[k]['a'],C[k]['b']; c[k]=dict(a=round(t,3),b=round(t+b-a,3)); V.append((a,b,round(t,3)))
for k,n in zip(ks,ks[1:]):
    if c[k]['b']>c[n]['a']-.3: print('APERTADO',k,c[k]['b'],'->',n,c[n]['a'])
for k in ks:
    cena=max(j for j in range(9) if T[j]<=c[k]['a']+1e-6)
    if c[k]['b']>T[cena+1]-.2: print('PASSA DA CENA',k,cena+1,c[k]['b'],T[cena+1])
leg=[]
for i,(k,L) in enumerate(zip(ks,LEG)):
    if not L: continue
    assert ' '.join(L).replace('|',' ').lower()==tx[i].lower(),(L,tx[i]); a,b=c[k]['a'],c[k]['b']; n=sum(map(len,L)); u=a
    for j,x in enumerate(L):
        f=u+(b-a)*len(x)/n; leg.append([round(u,3),round(SEGURA.get(i,f+.35) if j==len(L)-1 else f,3),x]); u=f
json.dump(dict(leg=leg,fixo=FIXO,dur=T[-1],T=T,c=c,voz=V,txt=tx,cortes=CORTES,arq=f'audio/vozr/{LE}.wav'),open('site/tempo-arrebentou.json','w'),ensure_ascii=False)
M=[[c[k]['a'],c[k]['b']+.25,s] for k,s in zip(ks,tx)]
for i in range(len(M)-1): M[i][1]=min(M[i][1],M[i+1][0])
h=lambda t,s:f'{int(t//3600):02}:{int(t//60)%60:02}:{int(t)%60:02}{s}{int(round(t%1*1000))%1000:03}'; os.makedirs(SAI,exist_ok=True); o=SAI+'/a-guia-arrebentou'
open(o+'.srt','w').write('\n'.join(f'{i+1}\n{h(a,",")} --> {h(z,",")}\n{s}\n' for i,(a,z,s) in enumerate(M))); open(o+'.vtt','w').write('WEBVTT\n\n'+'\n'.join(f'{h(a,".")} --> {h(z,".")}\n{s}\n' for a,z,s in M))
fala=sum(b-a for a,b,_ in V); print('duração',T[-1],'s | fala',round(fala,1),'s | leitura inteira',round(max(b for _,b,_ in V),1),'s | frases',len(V)); print(' '.join(f"{k}:{c[k]['a']}-{c[k]['b']}" for k in ks))
