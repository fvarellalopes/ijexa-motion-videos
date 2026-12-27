"""3 tomadas de cada fala usada, na voz do locutor. python3 audio/gera2.py [ids]"""
import sys,json,os; sys.path.insert(0,'audio')
from voz2 import gera
from concurrent.futures import ThreadPoolExecutor
TAG='[voz clara, próxima do microfone, gravação de estúdio, sorrindo] '
F=json.load(open('audio/falas.json')); T={f'{k}{i+1}':t for k,v in F.items() for i,t in enumerate(v)}
json.dump(L:={
 # chamadas da versão TikTok Shop: nada fora da plataforma
 'tk1':'Feita à mão. Vem pra nossa loja no TikTok Shop.',
 'tk2':'Acertou? Então comenta, e toca no link aqui embaixo.',
 'tk3':'Quer uma dessas? Toca no link aqui embaixo.',
 'tk4':'A próxima pode ser a sua. Toca no link aqui embaixo.',
 'tk5':'Quer a sua? Toca no link aqui embaixo.',
 'tk6':'Papel na caixa, e a guia bem guardada.'},open('audio/falas-tiktok.json','w'),ensure_ascii=False,indent=1)
T.update(L)
U='cor1 cor2 cor3 cor4 cor5 cor6 cor7 cor8 cor9 pistas1 pistas6 oxo1 oxo2 oxo3 oxo4 rosas1 rosas2 rosas3 rosas4 rosas5 caixa1 caixa2 caixa3 caixa4 caixa5 caixa6 cab1 cab2 cab3 cab4 cab5 cab6 ouro7 tk1 tk2 tk3 tk4 tk5 tk6'.split()
V={'caixa2':1.1,'caixa3':1.1,'rosas2':1.1}
J=[(n,r) for n in(sys.argv[1:] or U) for r in 'abc']
with ThreadPoolExecutor(5) as e: r=list(e.map(lambda j:gera(T[j[0]],f'audio/voz2/{j[0]}{j[1]}.wav',speed=V.get(j[0],1.04),tag=TAG),J))
print(len(r),sum(r),'ok')
