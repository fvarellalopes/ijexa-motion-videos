import json
cat=json.load(open('catalogo.json'))
css="""
@font-face{font-family:I;src:url(italico.otf)}@font-face{font-family:S;src:url(sans.otf)}@font-face{font-family:N;src:url(estreita.otf)}
*{box-sizing:border-box;margin:0}body{background:#16080a}main,section,div,img,b,svg{position:absolute;text-align:center}
main,section{width:1080px;height:1920px;overflow:hidden;color:#ffedd4;background:radial-gradient(ellipse at 30% 13%,#9f1526,#4c0712 46%,#190408 86%)}
.photo{width:1080px;height:1120px;overflow:hidden;top:0}
.photo img{width:100%;height:100%;object-fit:cover;left:0}
.full{width:840px;left:120px;top:56px;height:996px;border:5px solid #eac075;background:white;overflow:hidden;border-radius:430px 430px 10px 10px;outline:2px solid #efc987;outline-offset:14px}
.full img{object-fit:contain}
.dark .full{width:570px;left:255px;border-radius:290px 290px 10px 10px;background:#180609}
.dark .full img{object-fit:cover}.dark .full{width:506px;left:287px;height:895px;top:92px}.full{height:924px;top:65px}.full img{background:white}
.banner{width:1240px;left:-80px;height:600px;top:1010px;transform:rotate(-3deg);background:linear-gradient(108deg,#edcd99,#fff5e5 25%,#fff9ed 65%,#f5d8a1);color:#44121a;box-shadow:0 -12px 45px #14040745;border-block:8px double #be873f}
.odd .banner{transform:rotate(3deg)}
.art{width:884px;height:308px;object-fit:contain;left:178px;top:119px}
.lead,.end{width:100%;font:74px I;top:37px}.end{top:416px;font-size:93px;color:#94172a}
.brand{font:35px S;letter-spacing:10px;top:1660px;width:100%}
.badge{top:153px;left:70px;font:34px N;letter-spacing:4px;background:#30040bed;color:#ffe2a8;border:2px solid #e5be72;border-radius:55px;padding:16px 32px 11px}
.ring{width:1170px;height:1170px;top:17px;left:-45px}
.star{width:88px;height:88px;top:898px;left:891px;color:#f8ce79;font:96px I;text-shadow:1px 1px 8px #64121a}
.card{top:256px;left:335px;width:410px;height:620px;border-radius:34px;border:11px double #ba8b4d;background:#fff4e0;box-shadow:0 15px 46px #1c020aaa;transform-origin:50% 94%;font:90px I;color:#161012}
.card b{top:19px;left:28px;font:85px I}.card span{display:block;margin-top:103px;font:310px serif}
.panel{top:0;width:1080px;height:1920px;background:#fff1d7;color:#320b10}
.big{font:171px/.99 I;width:100%;letter-spacing:-6px}
.tag{width:100%;font:39px S;letter-spacing:7px}
.pill{width:850px;left:115px;padding:27px 0 18px;font:53px S;background:#ffdf9d;color:#400a12;border-radius:100px;top:1300px}
.logo{width:262px;left:409px;top:295px;border-radius:50%}
"""
out=f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Sua guia • Contas de Ijexá</title><script src="gsap.min.js"></script><style>{css}</style><main data-composition-id="rua" data-width="1080" data-height="1920" data-fps="24" data-duration="20">'
js='const t=gsap.timeline({paused:true});window.__timelines={rua:t};'
ring='<svg class="ring" viewBox="0 0 1000 1000">'+''.join(f'<circle cx="500" cy="{26 if i%2 else 52}" r="{7 if i%4 else 12}" fill="{"#f1c272" if i%2 else "#db4150"}" transform="rotate({i*4} 500 500)"/>' for i in range(90))+'</svg>'
def anim(c,fr,to,t):
 global js
 js+=f't.fromTo("#s{i} {c}",{{{fr}}},{{{to}}},{t});'
for i in range(8):
 a=i*2.5
 out+=f'<section id="s{i}" class="{"dark" if i<2 else ""} {"odd" if i%2 else ""}">'
 if i:
  start=['inset(0 100% 0 0)','circle(0% at 50% 45%)','inset(100% 0 0 0)','inset(0 0 0 100%)'][i%4]
  end='circle(90% at 50% 45%)' if i%4==1 else 'inset(0% 0% 0% 0%)'
  js+=f't.set("#s{i}",{{visibility:"hidden"}},0);t.set("#s{i}",{{visibility:"visible"}},{a-.18});'
  anim('',f'clipPath:"{start}"',f'clipPath:"{end}",duration:.41,ease:"power2.inOut"',a-.18)
 if i<6:
  g=cat[i];out+=ring
  if i!=2:
   one,two=g['fotos']
   out+=f'<div class="photo close"><img src="{one[0]}"></div><div class="photo full"><img src="{two[0]}"></div>'
   anim('.close img',f'scale:{1.55 if i!=1 else 1.26},rotation:{-7 if i%2 else 7},y:-80','scale:1.06,rotation:0,y:0,duration:1.28,ease:"power2.out"',a)
   anim('.close','scale:1,opacity:1','scale:.64,opacity:0,duration:.4,ease:"power2.inOut"',a+.76)
   anim('.full',f'y:88,scale:.62,rotation:{-11 if i%2 else 11},opacity:0','y:0,scale:1,opacity:1,rotation:0,duration:.5,ease:"power3.out"',a+.86)
   anim('.full img','scale:.965','scale:1,duration:1.48',a+1)
  else:
   for j,suit in enumerate('♣♥♠♦'):
    out+=f'<div class="card c{j}" style="color:{"#ae1326" if j%2 else "#1c1415"}"><b>A</b><span>{suit}</span></div>'
    anim('.c'+str(j),'rotation:0,y:835',f'rotation:{(j-1.5)*22},y:0,duration:.72,ease:"back.out(1.3)"',a+j*.09)
   anim('.card','y:0','y:-50,duration:.8,stagger:.09,yoyo:true,repeat:1',a+1)
  out+=f'<div class="banner"><div class="lead">Sua guia, como</div><img class="art" src="{g["arte"]}"><div class="end">merece!</div></div><div class="brand">CONTAS DE IJEXÁ</div><div class="star">✦</div>'
  anim('.ring','rotation:0','rotation:55,duration:2.8,ease:"none"',a)
  anim('.star','rotation:0,scale:0','rotation:180,scale:1.3,duration:.48,repeat:1,yoyo:true',a+1.17)
  anim('.banner',f'x:{(-1)**i*(180 if not i else 1030)}','x:0,duration:.48,ease:"power3.out"',a)
  anim('.art','clipPath:"inset(0 97% 0 0)"','clipPath:"inset(0 0% 0 0)",duration:.65,ease:"power2.out"',a+.05)
  anim('.end','scale:.5,opacity:0','scale:1,opacity:1,duration:.42,ease:"back.out(1.8)"',a+.41)
 elif i==6:
  out+='<div class="panel"><div class="tag" style="top:397px">CONTE PRA GENTE</div>'
  for j,name in enumerate(['A cor.','A medida.','O pingente.']):
   out+=f'<div class="big b{j}" style="top:{574+j*242}px;color:{"#ab1127" if j==1 else "#330c14"}">{name}</div>'
   anim('.b'+str(j),f'x:{(-1)**j*1090},rotation:{8*(-1)**j}','x:0,rotation:0,duration:.49,ease:"power3.out"',a+.43*j)
  out+='</div>'
 else:
  out+=ring+'''<img class="logo" src="logo.png"><div class="big" style="font-size:126px;top:661px">Crie uma guia<br>que represente<br><i style="color:#ffd484">sua entidade.</i></div><div class="pill">WhatsApp (46) 92000-2084</div>'''
  anim('.ring','scale:1.7,rotation:0','scale:1.54,rotation:42,duration:2.5',a)
  anim('.logo','scale:.1,rotation:-42','scale:1,rotation:0,duration:.48,ease:"back.out(1.5)"',a)
  anim('.big','y:100,opacity:0','y:0,opacity:1,duration:.34',a)
  anim('.pill','scale:.55,opacity:0','scale:1,opacity:1,duration:.38,ease:"back.out(1.6)"',a+.25)
 if i<7:js+=f't.set("#s{i}",{{visibility:"hidden"}},{a+2.78});'
 out+='</section>'
out+='<audio class="clip" id="trilha" data-start="0" data-duration="20" data-track-index="2" src="trilha.wav"></audio><script>'+js+'</script></main></html>'
open('index.html','w').write(out)
