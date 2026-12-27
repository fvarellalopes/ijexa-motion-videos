import json,sys,math
W,H=map(int,sys.argv[1:3]);wide=W>H
ph={1920:1296,1350:970,1080:1080 if wide else 780}[H]
pw=1080;tw=840 if wide else W;th=H if wide else H-ph
y=0 if wide else ph
size=1 if H==1920 else .81 if wide else .76 if H==1350 else .62
shots=[
(0,5,1.39,1.11,.59,.395,'Quantos fios?','BRAJÁ DE OXUM'),
(2.5,2,1.26,1.38,.51,.69,'Nove fios','MODELO IMPERIAL'),
(5,4,1.02,1.23,.51,.34,'Cristais âmbar','NO CHICOTE'),
(7.5,3,1.37,1.18,.63,.40,'Búzios naturais','NOS NOVE FIOS'),
(10,6,1.04,.91,.5,.5,'Oxum','BRAJÁ PREMIUM'),
(11.25,3,.94,1,.5,.5,'Oxum','BRAJÁ PREMIUM'),
(12.5,7,.94,.995,.5,.5,'Oxum','BRAJÁ PREMIUM'),
(15,1,.99,.945,.5,.5,'Imperial','BRAJÁ PREMIUM DE OXUM'),
(17.5,5,1.1,1.025,.5,.5,'Encomende o seu','contasdeijexa.com.br'),
(20,5,1.39,1.11,.59,.395,'Viu os búzios?','BRAJÁ DE OXUM')]
json.dump(shots,open('roteiros.json','w'),ensure_ascii=False,indent=2)
json.dump(dict(produto='Brajá Premium de Oxum • Modelo Imperial',url='https://contasdeijexa.com.br/product/braja-premium-de-oxum-modelo-imperial/',galeria=json.load(open('galeria-fontes.json'))),open('catalogo.json','w'),ensure_ascii=False,indent=2)
sun=''.join(f'<path transform="rotate({i*5} 540 540)" d="M540 40V{100 if i%3 else 155}"/>' for i in range(72))
out=f'''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Oxum • Imperial</title>
<style>
@font-face{{font-family:I;src:url(italico.otf)}}@font-face{{font-family:S;src:url(sans.otf)}}
*{{margin:0;box-sizing:border-box}}main,section,.photo,.copy{{position:absolute;overflow:hidden;inset:0}}
main{{width:{W}px;height:{H}px;background:#fdfdfd}}
.photo{{display:flex;align-items:center;justify-content:center;width:{pw}px;height:{ph}px;background:#fdfdfd}}
.photo img{{flex:none}}
.copy{{left:{pw if wide else 0}px;top:{y}px;width:{tw}px;height:{th}px;background:radial-gradient(ellipse at 52% -40%,#74401f,#30190f 57%,#1d100c);color:#fff6df;text-align:center}}
.words{{position:absolute;top:{'51%' if wide else '38%' if H==1920 else '48%'};width:100%;transform:translateY(-50%)}}
.title{{line-height:1.12;font-family:I;white-space:nowrap}}
.small{{font:{int(37*size)}px S;letter-spacing:{6*size}px;color:#f8ce89;margin-top:{int(15*size)}px}}
svg{{position:absolute;top:50%;left:50%;width:125%;transform:translate(-50%,-50%);stroke:#eebe74;stroke-width:1.6;fill:none;opacity:.32}}
.brand{{position:absolute;bottom:{'14%' if wide else '33%' if H==1920 else '8%'};width:100%;font:{int(26*size)}px S;letter-spacing:6px;color:#f3ead3}}
.line{{height:2px;width:65%;margin:0 auto 12px;background:linear-gradient(90deg,transparent,#edb868,transparent)}}
.seal{{position:absolute;top:12%;left:50%;transform:translateX(-50%);width:170px;border-radius:50%}}
</style><script src="gsap.min.js"></script><main data-composition-id="imperial" data-width="{W}" data-height="{H}" data-duration="22.5" data-fps="24">'''
js='const t=gsap.timeline({paused:true});window.__timelines={imperial:t};'
for i,(start,p,a,b,cx,cy,title,label) in enumerate(shots):
 d=1.25 if 4<=i<=5 else 2.5
 w=min(pw,ph*.8) if i in [4,5,6,7] else pw
 fs=min(149,1830/len(title))*size
 out+=f'''<section id="s{i}" class="clip" data-start="{start}" data-duration="{d}" data-track-index="0"><div class="photo"><img src="galeria-{p}.jpg" style="width:{w}px;transform-origin:{cx*100}% {cy*100}%"></div><div class="copy"><svg viewBox="0 0 1080 1080">{sun}<circle cx="540" cy="540" r="379"/><circle cx="540" cy="540" r="373"/></svg>{'<img class="seal" src="logo.png">' if wide else ''}<div class="words"><div class="title" style="font-size:{fs}px">{title}</div><div class="small" style="{'letter-spacing:2px;font-size:'+str(int(53*size))+'px' if i==8 else ''}">{label}</div></div><div class="brand"><div class="line"></div>CONTAS DE IJEXÁ</div></div></section>'''
 q='#s'+str(i)
 js+=f'''t.fromTo("{q} .photo img",{{scale:{a},y:{(cy-.5)*(ph-w*1.25)},rotation:{-3 if i in (0,9,3) else 0}}},{{scale:{b},rotation:0,duration:{d},ease:"power1.out"}},{start});
 t.fromTo("{q} svg",{{rotation:{start*5}}},{{rotation:{(start+d)*5},duration:{d},ease:"none"}},{start});'''
 if i not in (5,6):
  js+=f'''t.fromTo("{q} .title",{{y:28,opacity:.55}},{{opacity:1,y:0,duration:.46,ease:"power3.out"}},{start});t.fromTo("{q} .line",{{scaleX:0}},{{scaleX:1,duration:.65}},{start});'''
 if i in (1,3,8):
  js+=f'''t.fromTo("{q} .photo",{{clipPath:"circle(49% at 50% 50%)"}},{{clipPath:"circle(75% at 50% 50%)",duration:.42,ease:"power2.out"}},{start});'''
open('index.html','w').write(out+'<script>'+js+'</script></main></html>')
