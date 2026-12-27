"""Cinco lançamentos de 25/12. python3 videos.py folha|render|quadros nome... [--loja]   (rodar no PC desktop)"""
import sys,json,math
from motor import *
import motor
def sobe(y,d=130): return y-d if motor.LOJA else y
TINTA=(44,10,16); VERM=(196,16,30); BRANCO=(250,248,246)
def claro(**k): return dict(cor=TINTA,dest=VERM,cs=BRANCO,sombra=.75)|k
C=json.load(open('audio/voz3/cortes.json'))
NOMES=('mul','cig','pom','mar','pad')
LEITURA={k+s:k+s+'-a' for k in NOMES for s in('','-loja')}
MIN=dict(mul=[13,10,9,12,13,10],cig=[6,9,9,9,12,10],pom=[8,9,11,7,11,10],mar=[8,7,12,11,12,10],pad=[9,8,10,11,12,10])
def tempos(k,minimo):
    T=[0.]
    for i in range(6):
        d=max(z-a for a,z in [C[LEITURA[k+s]]['falas'][k+n] for s,n in(('',str(i+1)),('-loja',str(i+1) if i<5 else 'L'))])
        T.append(T[-1]+b(max(minimo[i],math.ceil((d+(.42 if i<5 else 1.6))/BT))))
    return T
def voz(k,T): return [(f'{k}{i+1}' if i<5 else k+('L' if motor.LOJA else '6'),T[i]+(.06 if i==0 else .14)) for i in range(6)]
def fr(k,T,i,n):
    """instante em que começa a n-ésima continuação da fala i (depois da pausa n), na leitura desta versão"""
    f,t=voz(k,T)[i-1]; return t+.03+C[LEITURA[k+('-loja' if motor.LOJA else '')]]['volta'][f][n-1]
def y_(v): return (v+.30)/2.4
def nome(k,T,l,tam,foto=False):
    p=fr(k,T,5,1); q={} if foto else claro(); s=dict(sombra=.85) if foto else {}
    return [Texto(T[4]+.55,p-.05,l,104,tam,fala=.5,**(q|s)),Texto(p,T[5]-.05,['*Personalize*'],128,122,fala=.3,**(q|s)),Texto(p+.35,T[5]-.05,['cores, pingentes, firmas e medida'],296,50,f='n',fala=.8,**(q|s))]
def busto(n,T,cx=.5,perto=(.5,.45,.34)):
    x,v,w=perto; return Foto(n+'-busto.jpg',[(T[4]-.15,x,y_(v-.04),w),(T[4]+.3,x,y_(v),w+.03),(T[4]+1.05,cx,.282,.76),(T[5]+.3,cx,.282,.75)])
def chao(n,T,cx=.5):
    c=.484 if motor.LOJA else .452; return Foto(n+'-chao.jpg',[(T[5]-.15,cx,c-.004,1.0),(T[6],cx,c,.985)])
def fim(T,l='Quer a *sua?*'): return Fecho(T[5]+.12,(l,),1300,tam=165,logo=False,fala=.4)
def anel(f,t0,t1,x,v,R): return Pino(t0,t1,f,x,y_(v),R)

def mul():
    k='mul'; T=tempos(k,MIN[k]); A='IMG_5655.MOV'; a1,a2,a3=[fr(k,T,1,n)-.1 for n in(1,2,3)]; m2=T[1]+b(5); m3=T[2]+b(4); p1,p2=fr(k,T,4,1),fr(k,T,4,2); p3=p2+.85
    i=Foto('mul-chao.jpg',[(a3-.15,.48,.46,.97),(T[1]+.3,.48,.46,.90)])
    p=Foto('mul-perto.jpg',[(T[3]-.15,.50,.50,.62),(T[3]+.6,.53,.50,.70),(T[4]+.25,.53,.50,.75)])
    cenas=[(0,seg(A,0,a1,(61.9,63.3)),'corte'),(a1,seg(A,a1,a2,(53.4,54.9)),'l'),(a2,seg(A,a2,a3,(.2,1.6)),'u'),(a3,i,'corte'),
     (T[1],seg(A,T[1],m2,(31.0,33.0)),'d'),(m2,seg(A,m2,T[2],(40.2,42.2)),'l'),
     (T[2],seg(A,T[2],m3,(23.4,25.2)),'u'),(m3,seg(A,m3,T[3],(56.0,58.4)),'l'),
     (T[3],p,'u'),
     (T[4],Foto('mul-busto.jpg',[(T[4]-.15,.47,.80,.40),(T[4]+.3,.47,.82,.44),(T[4]+1.1,.475,.503,.96),(T[5]+.3,.475,.503,.945)]),'d'),
     (T[5],Foto('mul-chao.jpg',[(T[5]-.15,.48,.575 if motor.LOJA else .55,.99),(T[6],.48,.575 if motor.LOJA else .55,.97)]),'corte')]
    R=lambda t0,t1,x,y,r:Pino(t0,t1,p,x,y,r,cor=(255,205,96)); z=T[4]-.12
    cam=[Texto(-1,a1-.05,['*Sete* fios'],150,175,sombra=.9),Texto(a1+.05,a2-.05,['*Um* chicote'],150,165,sombra=.9),Texto(a2+.05,a3-.05,['*Três* pingentes'],150,130,sombra=.9),Texto(a3+.1,T[1]-.05,['Numa *peça só*'],sobe(1500,150),140,sombra=.8),
     Texto(T[1]+.2,T[2]-.05,['Cristal *roxo*,','*preto* e *branco*'],150,128,sombra=.95,fala=1.6),
     Texto(T[2]+.2,T[3]-.05,['Chicote trançado','*à mão*'],150,118,sombra=.95,fala=1.2),
     R(p1,p2-.05,.33,.472,.125),R(p2,p3-.05,.532,.632,.155),R(p3,z,.732,.42,.13),
     Texto(p1,p2-.08,['*Caveira* com rosa'],sobe(1480),118,sombra=.95),Texto(p2,p3-.05,['*Tridente*'],sobe(1480),150,sombra=.95),Texto(p3,z,['*Pentagrama*'],sobe(1480),150,sombra=.95)]+nome(k,T,['Brajá Imperial','*Maria Mulambo*'],108,True)+[fim(T,'Quer o *seu?*')]
    ef=[('contas-escorrendo',.05,.18),('mao-contas',a1+.1,.15),('pingente',a2+.1,.20),('pousa',a3+.05,.20),('contas-escorrendo',m2,.17),('mao-contas',m3,.15),('pingente',p1,.2),('tridente',p2,.2),('pingente',p3,.2),('pousa',T[4]+.8,.2)]
    return Video('1-braja-imperial-maria-mulambo',T[6],cenas,cam,[a3,T[5]]),dict(voz=voz(k,T),T=T,ef=ef,grave=[0,a3,T[4]+1.0,T[5]])

def cig():
    k='cig'; T=tempos(k,MIN[k]); A='IMG_5605.MOV'; m2=fr(k,T,2,1)-.1; m3=T[2]+2.0; m4=T[3]+b(4)
    r=Foto('cig-chao.jpg',[(m4-.15,.30,y_(.62),.40),(m4+.4,.27,y_(.72),.44),(T[4]+.25,.27,y_(.80),.50)])
    cenas=[(0,seg('IMG_5625.MOV',0,T[1],(10.7,11.95)),'corte'),(T[1],seg(A,T[1],m2,(45.0,46.5),[(T[1],.5,.55,1.2),(m2,.5,.55,1.45)]),'l'),(m2,seg('IMG_5625.MOV',m2,T[2],(5.2,7.0)),'u'),
     (T[2],seg(A,T[2],m3,(63.6,65.4)),'l'),(m3,seg(A,m3,T[3],(37.2,38.9),[(m3,.45,.42,1.15),(T[3],.45,.40,1.4)]),'u'),
     (T[3],seg(A,T[3],m4,(.1,1.6)),'d'),(m4,r,'l'),(T[4],busto(k,T,perto=(.5,.53,.36)),'u'),(T[5],chao(k,T),'corte')]
    cam=[Texto(-1,T[1]-.05,['Repara na *cor*'],150,140,**claro()),Texto(T[1]+.1,m2-.03,['*Irisado*'],150,175,sombra=.95),Texto(m2+.08,T[2]-.05,['Muda com a *luz*'],104,122,**claro()),
     Texto(T[2]+.7,m3-.03,['*Moedas* douradas'],150,118,sombra=.95),Texto(m3+.08,T[3]-.05,['e *rosas*'],150,165,sombra=.95),
     Texto(T[3]+.4,m4-.03,['*Rosa* vermelha'],sobe(1510,20),120,sombra=.9),Texto(m4+.2,T[4]-.05,['com o','*tridente*'],sobe(1470),118,cx=.71,**claro())]+nome(k,T,['Pombagira','*Cigana*'],120)+[fim(T)]
    ef=[('contas-toque',.1,.17),('contas-escorrendo',T[1]+.1,.18),('mao-contas',m2,.15),('pingente',T[2]+.2,.2),('pingente',T[2]+1.0,.17),('contas-toque',m3,.18),('tridente',m4+.3,.2),('pousa',T[4]+.8,.2)]
    return Video('2-guia-pombagira-cigana',T[6],cenas,cam,[T[5]]),dict(voz=voz(k,T),T=T,ef=ef,grave=[0,T[4]+1.0,T[5]])

def pom():
    k='pom'; T=tempos(k,MIN[k]); A='IMG_5604.MOV'; q=fr(k,T,1,1); p1=T[1]+.2; p2,p3=fr(k,T,2,1),fr(k,T,2,2); m3=fr(k,T,3,1)-.1
    r=Foto('pom-rolo.jpg',[(T[1]-.15,.5,y_(.62),.80),(T[1]+.5,.5,y_(.52),1.0),(T[2]+.3,.5,y_(.52),.97)]); z=T[2]-.1
    cenas=[(0,seg(A,0,T[1],(.2,2.8)),'corte'),(T[1],r,'u'),(T[2],seg(A,T[2],m3,(19.2,21.0)),'l'),(m3,seg(A,m3,T[3],(31.0,33.0)),'u'),
     (T[3],seg(A,T[3],T[4],(26.0,27.7)),'d'),(T[4],busto(k,T,perto=(.5,.30,.40)),'u'),(T[5],chao(k,T),'corte')]
    cam=[Texto(-1,q-.05,['*Três* pingentes'],sobe(1450),135,sombra=.9),Texto(q,T[1]-.05,['Qual te *chama?*'],sobe(1450),135,sombra=.9),
     anel(r,p1,p2-.05,.24,.69,.105),anel(r,p2,p3-.05,.535,.742,.12),anel(r,p3,z,.83,.64,.11),
     Texto(p1,p2-.05,['O *tridente*'],sobe(1480),150,**claro()),Texto(p2,p3-.05,['a *Pombagira*'],sobe(1480),140,**claro()),Texto(p3,z,['ou a *rosa?*'],sobe(1480),150,**claro()),
     Texto(T[2]+.35,m3-.03,['*Vermelho* e *preto*'],150,122,sombra=.95),Texto(m3+.1,T[3]-.05,['Cristais de','*8 mm*'],150,155,sombra=.95),
     Texto(T[3]+.2,T[4]-.05,['Firma *vermelha*'],sobe(1450),128,sombra=.95)]+nome(k,T,['Guia de','*Pombagira*'],118)+[fim(T)]
    ef=[('pingente',.1,.2),('pingente',p1,.2),('pingente',p2,.2),('pingente',p3,.2),('contas-escorrendo',T[2]+.1,.18),('mao-contas',m3,.15),('murano',T[3]+.3,.2),('pousa',T[4]+.8,.2)]
    return Video('3-guia-pombagira-8mm',T[6],cenas,cam,[T[5]]),dict(voz=voz(k,T),T=T,ef=ef,grave=[0,T[4]+1.0,T[5]])

def mar():
    k='mar'; T=tempos(k,MIN[k]); A='IMG_5592.MOV'; m3=fr(k,T,3,2)-.1; p1,p2=fr(k,T,3,3),fr(k,T,3,4); m4=T[3]+b(5)
    r=Foto('mar-rolo.jpg',[(m3-.15,.5,y_(.60),.80),(m3+.5,.5,y_(.52),1.0),(T[3]+.3,.5,y_(.52),.98)]); z=T[3]-.1
    cenas=[(0,seg('IMG_5598.MOV',0,T[1],(.1,1.75)),'corte'),(T[1],seg(A,T[1],T[2],(14.8,17.0)),'l'),(T[2],seg(A,T[2],m3,(.1,1.5)),'u'),(m3,r,'corte'),
     (T[3],seg(A,T[3],m4,(31.7,33.3)),'l'),(m4,seg(A,m4,T[4],(43.6,45.2)),'d'),(T[4],busto(k,T,perto=(.5,.42,.36)),'u'),(T[5],chao(k,T),'corte')]
    cam=[Texto(-1,T[1]-.05,['Viu as *caveiras?*'],140,126,**claro()),Texto(T[1]+.2,T[2]-.05,['De *howlita*'],sobe(1480),165,sombra=.95),Texto(m3+.1,p1-.05,['Dois *caixões*'],sobe(1480),140,**claro()),
     anel(r,p1,p2-.03,.117,.627,.085),anel(r,p2,z,.904,.602,.085),Texto(p1,p2-.03,['Um *vermelho*'],sobe(1480),140,**claro()),Texto(p2,z,['e um *preto*'],sobe(1480),140,**claro(dest=TINTA)),
     Texto(T[3]+.2,m4-.03,['Cristais de','*10 mm*'],150,155,sombra=.95),Texto(m4+.15,T[4]-.05,['Tridente de','*5,5 cm*'],150,135,sombra=.95)]+nome(k,T,['Guia de Exu','*Marabô*'],122)+[fim(T)]
    ef=[('pedra',.15,.2),('pedra',T[1]+.15,.26),('pedra',T[1]+.15+b(1),.26),('pingente',p1,.2),('pingente',p2,.2),('contas-escorrendo',T[3]+.1,.18),('tridente',m4+.2,.2),('pousa',T[4]+.8,.2)]
    return Video('4-guia-exu-marabo',T[6],cenas,cam,[m3,T[5]]),dict(voz=voz(k,T),T=T,ef=ef,grave=[0,m3,T[4]+1.0,T[5]])

def pad():
    k='pad'; T=tempos(k,MIN[k]); A='IMG_5591.MOV'; a1,a2=[fr(k,T,1,n)-.1 for n in(1,2)]; m2=fr(k,T,2,1)-.1; m3=fr(k,T,3,1)-.1; m4=fr(k,T,4,1)-.1
    r=Foto('pad-busto.jpg',[(T[1]-.15,.506,y_(.30),.60),(T[1]+.4,.506,y_(.27),.56),(m2+.3,.506,y_(.27),.53)])
    c=Foto('pad-busto.jpg',[(m3-.15,.506,y_(.30),.72),(m3+.4,.506,y_(.36),.64),(T[3]+.3,.506,y_(.36),.61)])
    cenas=[(0,seg(A,0,a1,(4.9,6.3)),'corte'),(a1,seg(A,a1,a2,(14.8,16.2)),'l'),(a2,seg(A,a2,T[1],(.2,1.6)),'u'),
     (T[1],r,'d'),(m2,seg(A,m2,T[2],(27.6,28.5)),'l'),(T[2],seg(A,T[2],m3,(12.6,14.4)),'u'),(m3,c,'l'),
     (T[3],seg('IMG_5632.MOV',T[3],m4,(8.8,10.5)),'u'),(m4,seg(A,m4,T[4],(24.2,25.8)),'l'),(T[4],busto(k,T,perto=(.506,.55,.40)),'u'),(T[5],chao(k,T),'corte')]
    cam=[Texto(-1,a1-.04,['Duas *rosas*'],sobe(1480),150,sombra=.95),Texto(a1+.05,a2-.04,['Duas *coroas*'],sobe(1480),150,sombra=.95),Texto(a2+.05,T[1]-.05,['Um *tridente*'],sobe(1480),150,sombra=.95),
     anel(r,T[1]+.45,m2-.06,.367,.096,.05),anel(r,T[1]+.45+b(1),m2-.06,.645,.10,.05),Texto(T[1]+.3,m2-.05,['*Rosas* vermelhas'],140,118,**claro()),Texto(m2+.05,T[2]-.05,['uma de *cada lado*'],sobe(1480),120,sombra=.95),
     Texto(T[2]+.2,m3-.03,['*Coroas* douradas'],sobe(1480),124,sombra=.95),anel(c,m3+.35,T[3]-.08,.275,.228,.05),anel(c,m3+.35+b(1),T[3]-.08,.738,.27,.05),Texto(m3+.1,T[3]-.05,['entre os cristais','*pretos*'],120,96,**claro(dest=TINTA)),
     Texto(T[3]+.2,m4-.03,['Cristais de *10 mm*'],150,116,**claro()),Texto(m4+.05,T[4]-.05,['*Vermelhos* e *pretos*'],sobe(1480),112,sombra=.95)]+nome(k,T,['Guia de','*Maria Padilha*'],112)+[fim(T)]
    ef=[('contas-toque',.1,.17),('pingente',a1+.1,.18),('tridente',a2+.1,.2),('contas-toque',T[1]+.45,.18),('contas-toque',T[1]+.45+b(1),.18),('pingente',m3+.35,.17),('pingente',m3+.35+b(1),.17),('contas-escorrendo',T[3]+.1,.18),('mao-contas',m4,.15),('pousa',T[4]+.8,.2)]
    return Video('5-guia-maria-padilha',T[6],cenas,cam,[T[5]]),dict(voz=voz(k,T),T=T,ef=ef,grave=[0,T[4]+1.0,T[5]])
TODOS=dict(mul=mul,cig=cig,pom=pom,mar=mar,pad=pad)
if __name__=='__main__':
    motor.SALTO=sys.argv[1]!='render'
    if '--loja' in sys.argv: sys.argv.remove('--loja'); motor.LOJA=True
    S='-loja' if motor.LOJA else ''
    if sys.argv[1]=='quadros':
        v,_=TODOS[sys.argv[2]](); [Image.fromarray(v.quadro(float(t))).save(f'provas/{sys.argv[2]}{S}-{t}.jpg') for t in sys.argv[3:]]; sys.exit()
    for n in sys.argv[2:]:
        v,_=TODOS[n]()
        if sys.argv[1]=='folha': v.folha(f'provas/{n}{S}.jpg',27,9)
        else: v.render(f'provas/{n}{S}-mudo.mp4')
