import json
cat=json.load(open('catalogo.json'))
scenes=[
(0,0,'Cristais e cores','O que representa<br>sua entidade?',0),
(1.5,1,'Guia Premium','Cigana',1),
(3.5,3,'Guia Premium • Iansã','Qual é a cor?',0),
(5.75,2,'Guia Premium • Maria Padilha','E o pingente?',2),
(8,4,'Guia de Cristais • Oxóssi','Vamos conversar?',1),
(10.5,5,'Brajá Premium','Iemanjá',3),
(12.25,6,'Oxum Imperial','Búzios e cristais',0),
(14.5,7,'Brajá Premium de Oxum','Cada detalhe',1),
(16,9,'Maria Padilha','Você confirma',2),
(17.5,0,'Contas de Ijexá','Crie uma guia para<br>a sua entidade',2),
(20,10,'Guia de Cristais • Oxóssi','Outra cor?',2),
(21.5,4,'Contas de Ijexá','E a sua guia?',1)]
cues=[(0,'Sua guia é bonita.'),(1.2,'Mas ela foi feita'),(2.17,'para a sua entidade?'),(3.5,'Cor, medida e pingente'),(4.94,'de prateleira'),(5.9,'não nascem da orientação'),(7.08,'da sua casa.'),(8,'Aqui, a composição'),(9.2,'nasce de uma conversa.'),(10.5,'Entidade, cores,'),(12.1,'medidas e orientações'),(13.57,'da sua casa.'),(14.5,'Antes de montar,'),(15.43,'a gente confirma'),(16.28,'cada detalhe com você.'),(17.6,'Toque e monte a sua'),(18.82,'do seu jeito.'),(20,'Quando sua casa'),(20.84,'pede outra cor,'),(21.6,'a guia de prateleira'),(22.63,'não acompanha.')]
json.dump([scenes,cues],open('roteiros.json','w'),ensure_ascii=False,indent=2)
for key,lines in [('A',cues[:17]),('B',[(a-20,b) for a,b in cues[17:]]+cues[3:17])]:
 def tm(x):return f'00:00:{x:06.3f}'
 s=''.join(f'{i+1}\n{tm(a)} --> {tm((lines+[(20,)])[i+1][0])}\n{b}\n\n' for i,(a,b) in enumerate(lines))
 open(key+'.vtt','w').write('WEBVTT\n\n'+s)
 import re
 open(key+'.srt','w').write(re.sub(r'(?<=\d)\.(?=\d)',',',s))
out="""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><script src="gsap.min.js"></script><style>
@font-face{font-family:I;src:url(italico.otf)}@font-face{font-family:S;src:url(sans.otf)}
*{margin:0;box-sizing:border-box}main,section,div,img{position:absolute;text-align:center;width:1080px;overflow:hidden}
main,section{height:1920px;background:#400c20;color:#fff3db}
.photo{height:1080px;background:radial-gradient(#fff 60%,#f8ead5)}
.frame{width:1080px;height:1080px;background:white;left:0}
img{left:0;top:0;height:100%;object-fit:contain}
.k0 img,.k2 img{object-fit:cover;object-position:50% 72%}
.k1 .photo,.k2 .photo,.k3 .photo{background:radial-gradient(#8b3946,#410b20)}
.k1 .frame,.k3 .frame{width:890px;height:972px;left:95px;top:67px;border-radius:450px 450px 25px 25px;border:5px solid #efcf88;outline:1px solid #e7b66f;outline-offset:14px}
.k2 .frame{width:934px;height:934px;top:86px;left:73px;border-radius:50%;border:6px solid #eabc69;outline:2px solid #eabc69;outline-offset:15px}
.k3 .frame{width:645px;left:217px}.k3 img{object-fit:cover}
.info{top:1080px;height:840px;background:radial-gradient(ellipse at top,#792739,#340819 78%)}
.k1 .info,.k3 .info{background:radial-gradient(#fffaf3,#f8e9d3);color:#510f22}
.label{font:38px S;letter-spacing:5px;top:45px;color:#f8cd85;text-transform:uppercase}
.k1 .label,.k3 .label{color:#82440c}
.head{top:96px;height:236px;font:118px/1 I;display:flex;align-items:center;justify-content:center}
.cap{top:1440px;font:61px S;color:white}
span{display:inline-block;background:#240e17;padding:17px 27px 10px;border-radius:15px;border-bottom:4px solid #edbf6f}
.brand{top:578px;font:33px S;letter-spacing:7px}
#s9 .head{top:52px;font-size:91px}
#s9 .label{top:266px;background:#ffe0a1;color:#471122;border-radius:70px;width:890px;left:95px;padding:13px 0 8px;font:49px S;letter-spacing:1px;text-transform:none}
</style><main data-composition-id="entidade" data-width="1080" data-height="1920" data-duration="23.5" data-fps="24">"""
js='const t=gsap.timeline({paused:true});window.__timelines={entidade:t};'
for i,(a,n,l,h,k) in enumerate(scenes):
 d=(scenes+[(23.5,)])[i+1][0]-a
 if i==9:l='WhatsApp (46) 92000-2084'
 size=93 if '<br>' in h or len(h)>14 else 116
 out+=f'<section id="s{i}" class="clip k{k}" data-track-index="0" data-start="{a}" data-duration="{d}"><div class="photo"><div class="frame"><img src="{cat[str(n)][1]}"></div></div><div class="info"><div class="label">{l}</div><div class="head" style="font-size:{size}px">{h}</div><div class="brand">CONTAS DE IJEXÁ</div></div></section>'
 z,b=[(1.32,1.03),(.92,.997),(1.03,1.2),(1.07,1)][k]
 js+=f't.fromTo("#s{i} img",{{scale:{z},rotation:{-4 if k in [0,2] else 0}}},{{scale:{b},rotation:0,duration:{d},ease:"power1.out"}},{a});t.fromTo("#s{i} .head",{{y:30,opacity:.55}},{{y:0,opacity:1,duration:.33}},{a});'
 if k in [1,2,3]:js+=f't.fromTo("#s{i} .frame",{{scale:.85}},{{scale:1,duration:.5,ease:"power3.out"}},{a});'
for i,(a,c) in enumerate(cues):
 d=(cues+[(23.5,)])[i+1][0]-a
 out+=f'<div class="clip cap" id="c{i}" data-track-index="1" data-start="{a}" data-duration="{d:.3f}"><span>{c}</span></div>'
 js+=f't.fromTo("#c{i} span",{{scale:.96}},{{scale:1,duration:.13}},{a});'
open('index.html','w').write(out+'<script>'+js+'</script></main></html>')
