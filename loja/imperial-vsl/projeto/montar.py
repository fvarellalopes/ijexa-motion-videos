import json,math
cues=[(0,'Quer uma peça'),(.79,'feita do seu jeito?'),(2.1,'Brajá Premium de Oxum'),(3.86,'Modelo Imperial'),(5.2,'com chicote em'),(5.91,'cristais âmbar'),(7.05,'e pérolas douradas'),(8.58,'unido a nove fios'),(10.15,'com detalhes em'),(10.97,'búzios naturais.'),(12.38,'Peça artesanal'),(13.48,'sob encomenda.'),(14.68,'Chama a gente no'),(15.68,'direct do Instagram'),(17.13,'ou no WhatsApp'),(18.29,'e conta como você'),(19.39,'quer a sua,'),(20.48,'seguindo a orientação'),(21.72,'da sua casa.')]
def tm(t):return f'00:00:{t:06.3f}'
s=''.join(f'{i+1}\n{tm(t)} --> {tm((cues+[(23,"")])[i+1][0])}\n{c}\n\n' for i,(t,c) in enumerate(cues))
import re
open('Imperial.srt','w').write(re.sub(r'(?<=\d)\.(?=\d)',',',s))
open('Imperial.vtt','w').write('WEBVTT\n\n'+s)
gold='#b97826'
rays='<svg class="rays" viewBox="0 0 1000 1000">'+''.join(f'<path d="M500 10V{100 if n%3==0 else 55}" transform="rotate({n*3} 500 500)"/>' for n in range(120))+'<circle cx="500" cy="500" r="392"/><circle cx="500" cy="500" r="385"/></svg>'
def pic(n,w,x,y,cls='p'):return f'<img class="{cls}" src="galeria-{n}.jpg" style="width:{w}px;left:{x}px;top:{y}px">'
def txt(c,y,size,cl='serif'):return f'<div class="{cl}" style="top:{y}px;font-size:{size}px">{c}</div>'
def tag(c,y):return txt(c,y,34,'tag')
def medal(n,w,x,y):return f'<div class="medal" style="left:{x}px;top:{y}px;width:{w}px;height:{w}px">{pic(n,w*1.24,-.12*w,-.28*w,"inset")}</div>'
scenes=[
(0,'cream',rays+pic(5,1450,-170,-140)+txt('Do seu <i>jeito?</i>',1220,160)+tag('CONTAS DE IJEXÁ',160)),
(2.08,'cream',rays+txt('Oxum',120,295)+pic(7,868,106,423)+tag('BRAJÁ PREMIUM',1556)),
(3.85,'wine',f'<div class="arch">{pic(1,840,36,0)}</div>'+txt('Imperial',1200,186)+tag('MODELO',1152)),
(5.18,'cream',pic(4,1470,-152,62)+tag('O CHICOTE',158)+txt('Cristais <i>âmbar</i>',1230,136)),
(7.05,'wine',medal(3,980,50,148)+txt('Pérolas',1230,152)+tag('DOURADAS',1396)),
(8.58,'cream',txt('9',56,526)+txt('fios',310,118)+pic(2,1350,-185,25)+tag('BRAJÁ DE OXUM',1395)),
(10.14,'cream',pic(5,1350,-80,245)+tag('DETALHES EM',148)+txt('Búzios naturais',217,132)),
(12.37,'cream',rays+pic(6,1030,25,132)+txt('Artesanal',1260,155)),
(14.66,'wine',medal(3,830,125,148)+txt('Vamos criar<br>a sua peça?',1010,132)+txt('@contasdeijexa',1335,72,'handle')),
(17.12,'cream',pic(4,1040,20,-150)+txt('Peça um orçamento',1060,96)+txt('WhatsApp   (46) 92000-2084',1275,57,'contact')),
(18.3,'wine',medal(6,670,205,112)+tag('ENVIE UMA MENSAGEM',857)+txt('“Quero encomendar<br>o Imperial de Oxum.”',946,97)+txt('WhatsApp   (46) 92000-2084',1255,57,'contact')+txt('@contasdeijexa',1418,50,'handle'))]
out='''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Imperial • Encomenda</title><script src="gsap.min.js"></script><style>
@font-face{font-family:I;src:url(italico.otf)}@font-face{font-family:S;src:url(sans.otf)}@font-face{font-family:N;src:url(estreita.otf)}
*{margin:0;box-sizing:border-box}main,section{position:absolute;inset:0;overflow:hidden;text-align:center;width:1080px;height:1920px;background:#fdf7ed;color:#511628}div,img,svg{position:absolute}div{width:100%}.cream{background:radial-gradient(ellipse at center,#fff 28%,#fffaf4 65%,#f5e4cc)}.wine{color:#fff3d8;background:radial-gradient(ellipse at 50% 12%,#882f40,#501324 58%,#240612)}
.rays{width:1390px;height:1390px;top:110px;left:-155px;stroke:#be8939;stroke-width:1.3;opacity:.49;fill:none}
.p,.inset{mix-blend-mode:multiply}.arch,.medal{overflow:hidden;background:#fffbf5;border:6px solid #e5b761;outline:1px solid #e5b761;outline-offset:15px}.arch{width:924px;left:78px;top:96px;height:1070px;border-radius:480px 480px 36px 36px}.medal{border-radius:50%}
.serif{font-family:I;line-height:1.05;letter-spacing:-3px}.serif i{color:#9d5516}.tag{font:34px S;letter-spacing:8px;color:#884412}.wine .tag{color:#f5c480}.handle{font-family:S;color:#f7d591}.contact{font:57px S;left:77px;width:890px;padding:24px 0 18px;background:#ffe0a1;color:#481326;border-radius:90px;box-shadow:0 10px 24px #2d0c151c}
#s0 .p{top:-326px!important}#s0 .tag{background:#591629;color:#fff2de;padding:16px 0 10px;left:254px;width:572px;border-radius:60px;letter-spacing:6px}
#s2 .tag{top:1205px!important}#s2 .serif{top:1270px!important}
#s3 .serif,#s0 .serif,#s5 .tag,#s7 .serif,#s9 .serif{background:linear-gradient(transparent,#fff9ef 26%,#fff9ef 80%,transparent);padding:100px 0;transform:translateY(-100px)}
#s5 .p{top:-175px!important;left:205px!important;width:1280px!important}#s5 .serif{width:320px;left:48px;top:340px!important}#s5 .serif:nth-child(2){top:814px!important}#s5 .tag{top:1330px!important}
#s6 .p{top:468px!important}
#s7 .serif{top:1180px!important}#s7 .tag{top:1395px!important}
.cap{font:58px S;color:white;top:1505px;left:42px;width:960px;white-space:nowrap}.cap span{display:inline-block;background:#240e17f5;padding:18px 34px 12px;border-radius:15px;border-bottom:4px solid #edbf6f}
#s1 .tag{top:365px!important;letter-spacing:10px}#s1 .serif{top:85px!important}#s1 .p{top:425px!important;width:836px!important;left:122px!important}
#s10 .handle{top:1403px!important}
#s10 .inset{width:484px!important;top:24px!important;left:87px!important}
#s9 .contact{top:1320px!important}
#s4 .serif{top:1190px!important}
#s4 .tag{top:1375px!important}
#s6 .p{transform-origin:50% 0}
#s3 .serif{padding-bottom:600px;background:linear-gradient(transparent,#fff9ef 10%,#fff9ef)}
#s2 .arch{height:1060px}
#s5 .serif{font-variant-numeric:lining-nums}
</style><main data-composition-id="vsl" data-width="1080" data-height="1920" data-fps="24" data-duration="23">'''
js='const t=gsap.timeline({paused:true});window.__timelines={vsl:t};'
for i,(a,cl,html) in enumerate(scenes):
 d=(scenes+[(23,)])[i+1][0]-a
 out+=f'<section id="s{i}" class="clip {cl}" data-start="{a}" data-duration="{d:.3f}" data-track-index="0">{html}</section>'
 q='#s'+str(i)
 if 'class="p"' in html:
  z,b=[(1.26,1.0),(1,.96),(1,.99),(1,1.19),(1,1),(1.12,1),(1.17,1.03),(.96,1),(1,1),(1.09,1),(1,1)][i]
  js+=f't.fromTo("{q} .p",{{scale:{z},rotation:{-5 if i in [0,3,6] else 0}}},{{scale:{b},rotation:0,duration:{d},ease:"power1.out"}},{a});'
 if 'rays' in html:js+=f't.to("{q} .rays",{{rotation:23,duration:{d},ease:"none"}},{a});'
 if 'medal' in html:js+=f't.fromTo("{q} .medal",{{scale:.77,rotation:-14}},{{scale:1,rotation:0,duration:.62,ease:"power3.out"}},{a});t.to("{q} .inset",{{scale:1.15,duration:{d}}},{a});'
 for c in ['serif','contact','handle','tag']:
  if f'class="{c}"' in html:
   js+=f't.fromTo("{q} .{c}",{{opacity:{.45 if not i else 0},y:48}},{{opacity:1,y:0,stagger:.1,duration:.38,ease:"power2.out"}},{a+(.15 if c=="contact" else 0)});'
 if i in [2,5,7,9]:
  js+=f't.fromTo("{q}",{{clipPath:"inset(0 0 95% 0)"}},{{clipPath:"inset(0 0 0% 0)",duration:.29,ease:"power2.out"}},{a});'
for i,(a,c) in enumerate(cues):
 d=(cues+[(23,'')])[i+1][0]-a
 out+=f'<div class="clip cap" id="c{i}" data-track-index="1" data-start="{a}" data-duration="{d:.3f}"><span>{c}</span></div>'
 js+=f't.fromTo("#c{i} span",{{scale:.95}},{{scale:1,duration:.17,ease:"back.out(2)"}},{a});'
out+='<audio id="voz" class="clip" data-track-index="2" data-start="0" data-duration="23" src="mix.wav"></audio><script>'+js+'</script></main></html>'
open('index.html','w').write(out)
json.dump(cues,open('roteiros.json','w'),ensure_ascii=False,indent=2)
