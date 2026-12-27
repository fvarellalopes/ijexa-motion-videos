"""Legendas SRT/VTT, roteiros.md e catalogo.json a partir das falas e dos tempos reais."""
import json,glob,os,motor,videos as v
v.Foto=lambda *a,**k:None
F=json.load(open('audio/falas.json')); FT=json.load(open('audio/falas-tiktok.json')); C=v.C
P=dict(
 mul=('1739364666370590670','Brajá Imperial Pombagira Maria Mulambo – 7 Fios de Cristais, Chicote Artesanal e 3 Pingentes Dourados – Umbanda','R$ 329,00',['IMG_5651','IMG_5652','IMG_5653','IMG_5654','IMG_5655','IMG_5656','IMG_5657'],['fios roxos, pretos e brancos','chicote trançado em roxo e preto','3 pingentes: caveira com rosa roxa, tridente e pentagrama'],'Contados na filmagem: 3 fios roxos, 3 pretos e 1 branco (7).'),
 cig=('1739361965216925646','Guia de Pombagira Cigana – Cristais Irisados, Moedas Douradas, Rosas e Tridente Exclusivo – Umbanda Artesanal','R$ 129,90',['IMG_5605','IMG_5606','IMG_562','F8D1','66080B31','7C73','97DF','9272','D457','copy_5A36'],['cristais irisados cor de vinho, dourados e pretos','moedas douradas e rosas pelo fio','rosa vermelha grande com tridente dourado na ponta'],None),
 pom=('1739361950421911502','Guia de Pombagira Cristais 8mm Vermelho e Preto – 3 Pingentes de Pombagira, Rosa e Tridente – Umbanda Artesanal','R$ 119,90',['IMG_5604','IMG_5607','IMG_5608','IMG_5614','IMG_5615','IMG_5616','IMG_5617','IMG_5618','IMG_5619','E39D','5226','2154','83E1','9F40','C063','copy_09D4'],['3 pingentes: tridente, Pombagira e rosa','cristais vermelhos e pretos','firma vermelha'],'8 mm vem do anúncio.'),
 mar=('1739361656207017934','Guia de Exu Marabô Cristais 10mm – Caveiras de Howlita, Caixões e Tridente Dourado 5,5cm – Umbanda Artesanal','R$ 139,90',['IMG_5592','IMG_5593','IMG_5594','IMG_5595','IMG_5596','IMG_5597','IMG_5598','664E','1BD1','3313','3308','CCE2','copy_0990'],['2 caveiras vermelhas','2 caixões: um vermelho e um preto','tridente dourado com detalhe preto','cristais pretos e vermelhos'],'10 mm, howlita e 5,5 cm vêm do anúncio.'),
 pad=('1739361488266102734','Guia de Pombagira Maria Padilha Cristais 10mm – Rosas Vermelhas, Coroas Douradas e Tridente 5,5cm – Umbanda Artesanal','R$ 139,90',['IMG_5586','IMG_5587','IMG_5588','IMG_5589','IMG_5590','IMG_5591','IMG_5632','C501','9CD2','4E0F','C023','0386','copy_B3F4'],['2 rosas vermelhas','2 coroas douradas entre cristais pretos','tridente dourado com pedra vermelha','cristais vermelhos e pretos'],'10 mm vem do anúncio.'))
def h(t,s): ms=int(round(t*1000)); return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02}{s}{ms%1000:03}'
R=['# Roteiros dos cinco lançamentos de 25/12','']; K=[]; TODAS=sorted([os.path.basename(x) for x in glob.glob('../originais/*')]+open('filmagens.txt').read().split())
for k,(id_,nm,pr,pref,ok,obs) in P.items():
    arq={}
    for loja in(False,True):
        motor.LOJA=loja; V,a=v.TODOS[k](); S='-loja' if loja else ''; T='-tiktok-shop' if loja else '-whatsapp'; tx=F[k][:5]+[FT[k+'L'] if loja else F[k][5]]; cor=C[v.LEITURA[k+S]]['falas']; q=[]
        for t,(f,i) in zip(tx,a['voz']): x,y=cor[f]; q.append([i+.03,i+.03+y-x+.15,t])
        for i in range(5): q[i][1]=min(q[i][1],q[i+1][0]-.02)
        assert q[-1][1]<=V.dur
        open(f'../entrega/legendas/{V.nome}{T}.srt','w').write('\n'.join(f"{i+1}\n{h(x,',')} --> {h(y,',')}\n{t}\n" for i,(x,y,t) in enumerate(q)))
        open(f'../entrega/legendas/{V.nome}{T}.vtt','w').write('WEBVTT\n\n'+'\n'.join(f"{h(x,'.')} --> {h(y,'.')}\n{t}\n" for x,y,t in q))
        arq['tiktok-shop' if loja else 'whatsapp']=f"{V.nome}{T}.mp4"
        if not loja: R+=[f'## {V.nome} · {V.dur:.1f} s','',nm,'','| Entra | Fala |','|---|---|']+[f'| {x:.1f} s | {t} |' for x,y,t in q]
    R+=['',f'Na versão TikTok Shop, a última fala é: "{FT[k+"L"]}"','']
    K.append(dict(nome=nm,id_tiktok_shop=id_,preco=pr,conferido_nas_fotos=ok,observacao=obs,originais_google_fotos=[x for x in TODAS if any(x.startswith(p) for p in pref)],videos=arq,cena_no_projeto=f'projeto/videos.py: {k}()'))
open('../roteiros.md','w').write('\n'.join(R)); json.dump(K,open('../catalogo.json','w'),ensure_ascii=False,indent=1)
for x in K: print(x['nome'][:40],len(x['originais_google_fotos']),x['videos'])
