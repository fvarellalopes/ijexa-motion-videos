"""Gera legendas SRT/VTT, roteiros.md e catalogo.json a partir das falas e dos tempos reais dos vídeos."""
import json,glob,os,importlib,motor,videos as v
v.Foto=v.Percurso=v.Brilho=lambda *a,**k: None  # só os tempos interessam aqui; não carrega as fotos
F=json.load(open('audio/falas.json')); FT=json.load(open('audio/falas-tiktok.json')); C=json.load(open('audio/voz3/cortes.json'))
FUND="Não realizamos cruzamento ou consagração. A guia é enviada sem amarrar, para que cada cliente realize esses procedimentos conforme os fundamentos de sua casa e a orientação de sua entidade."
P=dict(
 capa=dict(id='1739345575777503182',nome='Guia de Exu Capa Preta Cristais 10mm com Pingente Cartola e Chapéus de Murano',orig='capa-preta',
  descricao="Este guia de Exu vem com uma capa preta e cristais de 10mm. Inclui um pingente em forma de cartola e chapéus de Murano. Perfeito para colecionadores e entusiastas de Exu. Características Principais: Capa preta elegante. Cristais de 10mm para brilho. Pingente em forma de cartola. Chapéus de Murano incluídos. Uso e Aparência: Ideal para exibições ou coleções. A combinação de capa preta e cristais cria um visual atraente. Os chapéus de Murano adicionam um toque especial. Acessório versátil para fãs de Exu.",
  conferido=['1 pingente de cartola prateada com tridente vermelho e a palavra EXU','2 cartolas pretas de murano com faixa branca','cristais pretos e vermelhos','firma preta com linhas brancas'],
  atencao='A descrição trata "capa preta" como um item que acompanha a guia. A peça não tem capa.'),
 tir=dict(id='1739345411953428430',nome='Guia de Exu Tiriri Cristais 10mm Vermelha e Preta com Caixões de Murano e Tridente',orig='tiriri',
  descricao="Guia de Exu Tiriri confeccionada artesanalmente em cristais facetados de 10 mm. Predominância do vermelho, sequências pretas e detalhes dourados. Dois caixões de murano pretos com detalhes vermelhos nas laterais. Finais com pingente de tridente dourado e detalhe preto. Modelo de um fio. Firma preta. Montagem artesanal da Contas de Ijexá. Não realizamos cruzamento ou consagração. A guia é enviada sem amarrar. Evite perfumes, produtos químicos, impactos e atrito. O anúncio corresponde a uma guia.",
  conferido=['2 caixões pretos de murano com cruz vermelha','tridente dourado com detalhe preto','cristais vermelhos e pretos, detalhes dourados','firma preta'],atencao=None),
 cav=dict(id='1739345075289229262',nome='Guia de Exu Caveira Cristais 10mm Preta e Branca com Caveiras de Howlita e Tridente',orig='caveira',
  descricao="Guia de Exu Caveira confeccionada artesanalmente em cristais facetados de 10 mm. Predominância do preto, sequências brancas e detalhes prateados. Caveiras em pedra howlita destacam o trabalho de montagem. Composição finalizada com um tridente prateado e detalhe preto. Modelo de um fio. Firma preta com detalhes brancos. Montagem artesanal da Contas de Ijexá. "+FUND+" O anúncio corresponde a uma guia.",
  conferido=['6 caveiras pequenas perto do tridente e 2 grandes no fio (8 no total)','tridente prateado com detalhe preto','cristais pretos e brancos, detalhes prateados','firma preta com linhas brancas'],atencao=None),
 tran=dict(id='1739344522086549454',nome='Guia de Exu Tranca Rua em Cristais 10mm Preta e Vermelha com Tridente Artesanal com Detalhes Prateados e Caveiras Pretas',orig='tranca-rua',
  descricao="Guia de Exu Tranca Rua confeccionada artesanalmente em cristais facetados de 10 mm. Predominância do preto, sequências vermelhas e detalhes prateados. Adornos em formato de chapéus pretos e pingente de tridente com acabamento prateado e detalhe preto. Modelo de um fio. Contas em formato de caveiras em howlitta preta. Firma preta com detalhe vermelho. Montagem artesanal da Contas de Ijexá. "+FUND+" O anúncio corresponde a uma guia.",
  conferido=['2 caveiras pretas no fio','tridente prateado com detalhe preto','cristais pretos e vermelhos, detalhes prateados','firma preta com detalhe vermelho'],
  atencao='A descrição cita "chapéus pretos", mas nas fotos e na filmagem não há chapéu: são duas caveiras pretas.'),
 cig=dict(id='1739342699665786830',nome='Guia de Pombagira Cigana em Miçangas e Cristais Vermelha e Preta com 3 Pingentes Pombagira Tridente e Rosa Artesanal Personalizada',orig='cigana',preco='R$ 79,90',
  descricao="""Guia de Pombagira em Miçangas e Cristais. Guia artesanal personalizada com predominância do vermelho, detalhes em preto e pequenas miçangas douradas. Os cristais facetados distribuídos ao longo da peça acrescentam brilho e destaque à composição. Miçangas vermelhas e pretas com detalhes dourados discretos. Cristais facetados vermelhos e pretos. Três pingentes: Pombagira, tridente e rosa. Firma cilíndrica dourada. Produção artesanal sob encomenda, conforme a personalização aprovada. Não realizamos cruzamento ou consagração. A guia é enviada sem amarrar, para que esses cuidados sejam realizados conforme a orientação do terreiro ou da entidade. Imagem ilustrativa da personalização aprovada. O anúncio corresponde a uma guia; busto expositor não incluso.""",
  conferido=['3 pingentes: tridente, Pombagira e rosa','miçangas vermelhas e pretas, detalhes dourados','cristais facetados vermelhos e pretos','firma cilíndrica dourada'],
  atencao='Não é de 10 mm. Só existe imagem ilustrativa da peça; não há foto real nem filmagem. O vídeo mostra o aviso "Imagem ilustrativa" o tempo todo.'))
def h(t,s): ms=int(round(t*1000)); return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02}{s}{ms%1000:03}'
os.makedirs('../entrega/legendas',exist_ok=True); R=['# Roteiros','']; K=[]
for k in('capa','tir','cav','tran','cig'):
    p=P[k]; arq={}
    for loja in(False,True):
        motor.LOJA=loja; V,a=v.TODOS[k](); S='-loja' if loja else ''; T='-tiktok-shop' if loja else '-whatsapp'
        txt=F[k][:5]+[FT[k+'L'] if loja else F[k][5]]; cor=C[v.LEITURA[k+S]]['falas']; cues=[]
        for t,(f,ini) in zip(txt,a['voz']): x,y=cor[f]; cues.append([ini+.03,ini+.03+y-x+.15,t])
        for i in range(5): cues[i][1]=min(cues[i][1],cues[i+1][0]-.02)
        assert cues[-1][1]<=V.dur,(k,loja,cues[-1],V.dur)
        open(f'../entrega/legendas/{V.nome}{T}.srt','w').write('\n'.join(f"{i+1}\n{h(x,',')} --> {h(y,',')}\n{t}\n" for i,(x,y,t) in enumerate(cues)))
        open(f'../entrega/legendas/{V.nome}{T}.vtt','w').write('WEBVTT\n\n'+'\n'.join(f"{h(x,'.')} --> {h(y,'.')}\n{t}\n" for x,y,t in cues))
        arq['tiktok-shop' if loja else 'whatsapp']=f"entrega/{'tiktok-shop' if loja else 'whatsapp'}/{V.nome}{T}.mp4"
        if not loja:
            R+=[f'## {V.nome} · {V.dur:.1f} s','',p['nome'],'','| Entra | Fala |','|---|---|']+[f'| {x:.1f} s | {t} |' for x,y,t in cues]
    R+=['',f'Na versão TikTok Shop, a última fala é: "{FT[k+"L"]}"','']
    K.append(dict(nome=p['nome'],id_tiktok_shop=p['id'],preco=p.get('preco','R$ 139,90'),estoque=10,situacao='Ativo',descricao_no_anuncio=p['descricao'],conferido_nas_fotos=p['conferido'],atencao=p['atencao'],
      fotos_do_anuncio=sorted(x[3:] for x in glob.glob(f"../tiktok-shop-fotos/{p['orig']}*")),originais_google_fotos=sorted(x[3:] for x in glob.glob(f"../originais/{p['orig']}/*")),videos=arq,cena_no_projeto=f'projeto/videos.py: {k}()'))
open('../roteiros.md','w').write('\n'.join(R)); json.dump(K,open('../catalogo.json','w'),ensure_ascii=False,indent=1)
for x in K: print(x['nome'][:32],len(x['fotos_do_anuncio']),len(x['originais_google_fotos']))
