"""Linha do tempo de "A guia da Ana": onde cada cena começa, quando cada frase é falada e as legendas (uma a três palavras por vez).
Grava site/tempo-ana.json e avisa se uma fala encostar na seguinte. python3 linha-ana.py [leitura]"""
import json,sys
LE=sys.argv[1] if len(sys.argv)>1 else 'c'
C=json.load(open('audio/voza/cortes.json'))[LE]; F=json.load(open('audio/falas-ana.json'))['falas']; tx=[s for f in F for s in f]
# começo de cada cena (1 a 13) e fim do vídeo
T=[0,5.2,11.6,15.4,22.6,28.6,34.8,43.0,59.0,66.5,73.1,87.5,93.5,100.5]
# quando cada frase começa
INI=[.40,3.10, 5.60,7.10, 12.10, 15.90,18.20,20.30, 23.00,25.00,26.00,27.30, 29.00,31.90, 35.20,37.00,38.30,39.80,41.15,
     43.40,46.50,48.00,49.50,51.00,52.80,54.40, 59.40,62.90, 67.10,68.50, 73.60,81.60, 87.90,89.80, 93.90,95.80]
LEG=[["A guia","da Ana","chegou","aberta."],["E era","pra chegar","assim."],["Essa é","a Ana."],["Ela é médium","de Maria Navalha."],
 ["Quis uma guia","pra fortalecer","essa conexão."],["Foi numa loja","de macumba."],["Muita guia","bonita."],["Nenhuma","com a cara","das duas."],
 ["Procurou","na internet."],["Procurou."],["Procurou."],["E nada."],["Até que achou","um lugar","que perguntou:"],[],
 ["E a Ana","contou."],["As cores."],["Os materiais."],["Os símbolos."],["A relação","das duas."],
 ["E na conversa,","a guia","foi mudando."],["Mais branco."],["Menos branco."],["Outro pingente."],["Outra firma."],["Mais comprida."],["Agora sim."],
 ["Ana aprovou,","e a guia foi","pra casa dela."],["Sem fechar,","sem cruzar,","sem consagrar."],["E ela amou."],["Chegou neutra,","pra receber","o axé da Ana","e da Maria Navalha."],
 ["E no terreiro,","com quem","cuida dela..."],["a Ana","fechou a guia,","e consagrou","à sua Maria Navalha."],["A Ana","é inventada."],["A Contas de Ijexá","é de verdade."],
 ["E a sua,","como seria?"],["Conta aqui:"]]
ks=sorted(C); assert len(ks)==len(INI)==len(tx)==len(LEG),(len(ks),len(INI),len(tx),len(LEG))
c={}; V=[]; leg=[]
for k,t,L in zip(ks,INI,LEG):
    a,b=C[k]['a'],C[k]['b']; d=b-a; c[k]=dict(a=round(t,3),b=round(t+d,3)); V.append((a,b,round(t,3)))
    n=sum(len(x) for x in L); u=t
    for i,x in enumerate(L):
        f=u+d*len(x)/n; leg.append([round(u,3),round(f+(.35 if i==len(L)-1 else 0),3),x]); u=f
for k,n in zip(ks,ks[1:]):
    if c[k]['b']>c[n]['a']-.35: print('APERTADO',k,c[k]['b'],'->',n,c[n]['a'])
for i,k in enumerate(ks):
    cena=max(j for j in range(13) if T[j]<=c[k]['a']+1e-6)
    if c[k]['b']>T[cena+1]-.2: print('PASSA DA CENA',k,cena+1,c[k]['b'],T[cena+1])
json.dump(dict(dur=T[-1],T=T,c=c,voz=V,leg=leg,txt=tx,arq=f'audio/voza/{LE}.wav'),open('site/tempo-ana.json','w'),ensure_ascii=False)
print('duração',T[-1],'frases',len(V),'legendas',len(leg)); print(' '.join(f"{k}:{c[k]['a']}-{c[k]['b']}" for k in ks))
