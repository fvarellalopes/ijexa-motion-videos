"""Quatro lançamentos em cristal 10 mm. python3 videos.py folha|render|quadros nome... [--loja]"""
import sys,json,math
from motor import *
import motor
def L(zap,loja): return loja if motor.LOJA else zap
def sobe(y,d=150): return y-d if motor.LOJA else y
TINTA=(44,10,16); VERM=(196,16,30); BRANCO=(250,248,246)
def claro(**k): return dict(cor=TINTA,dest=VERM,cs=BRANCO,sombra=.75)|k   # letra escura sobre o fundo branco do estúdio
LEITURA={k+s:k+s+'-a' for k in('capa','cav','tran','tir') for s in('','-loja')}|{'cig':'cig-b','cig-loja':'cig-loja-b'}
def _c():
    try: return json.load(open('audio/voz3/cortes.json'))
    except Exception: return {}
def tempos(k,minimo):
    """cada cena dura a fala (a mais longa das duas versões), arredondada para a batida da música"""
    C=_c(); T=[0.]
    for i in range(6):
        d=[C[LEITURA[k+s]]['falas'][k+n] for s,n in(('',str(i+1)),('-loja',str(i+1) if i<5 else 'L')) if LEITURA[k+s] in C]
        d=max(z-a for a,z in d) if d else 2.2
        T.append(T[-1]+b(max(minimo[i],math.ceil((d+(.42 if i<5 else 1.5))/BT))))
    return T
def y_(v): return (v+.30)/1.92     # altura na foto com fundo estendido
def voz(k,T): return [(f'{k}{i+1}' if i<5 else k+L('6','L'),T[i]+(.06 if i==0 else .14)) for i in range(6)]
def nome(T,l,y,tam,**k): return Texto(T[4]+.8,T[5]-.04,l,y,tam,sombra=.5,fala=.4,**k)
class Segue(Selo):
    """número que acompanha o detalhe na filmagem; pontos (t,x,y) medidos num quadro de 300 px de largura"""
    def __init__(s,t0,t1,txt,pts,dx): super().__init__(t0,t1,txt,0,0,r=50); s.pts=pts; s.dx=dx
    def desenha(s,f,t): s.x,s.y=[3.6*float(np.interp(t,[p[0] for p in s.pts],[p[i] for p in s.pts])) for i in(1,2)]; s.x+=s.dx*3.6; super().desenha(f,t)
def fim(T,l1,tam=165): return Fecho(T[5]+.12,(l1,),1300,tam=tam,logo=False,fala=.4)

def capa():
    k='capa'; T=tempos(k,[9,9,10,8,7,9]); D=T[6]; A='capa-preta/IMG_5570.MOV'
    m2=T[1]+b(5); m3=T[2]+b(6); m4=T[3]+b(4)
    f=Foto('capa-chao-x.jpg',[(0,.5,y_(.45),1.0),(T[1],.5,y_(.41),1.0)])
    p=Foto('capa-rolo.jpg',[(T[1]-.15,.46,.84,.30),(T[1]+.5,.46,.83,.36),(m2+.2,.47,.80,.42)])
    u=Foto('capa-chao.jpg',[(m3-.15,.62,.40,.30),(m3+.35,.60,.43,.34),(T[3]+.25,.59,.44,.37)])
    cenas=[(0,f,'corte'),(T[1],p,'u'),(m2,seg(A,m2,T[2],(30.0,31.1)),'l'),
     (T[2],seg(A,T[2],m3,[(0,12.6),(.35,13.4),(1,14.4)]),'u'),(m3,u,'corte'),
     (T[3],seg(A,T[3],m4,[(0,18.0),(1,19.4)]),'l'),(m4,seg(A,m4,T[4],[(0,25.0),(1,26.6)],[(m4,.5,.5,1.0),(T[4],.6,.42,1.3)]),'d'),
     (T[4],Foto('capa-busto.jpg',[(T[4]-.15,.475,.24,.36),(T[4]+.35,.475,.30,.42),(T[4]+1.25,.485,.5,.75),(T[5]+.3,.485,.5,.74)]),'u'),
     (T[5],Foto('capa-rolo-x.jpg',[(T[5]-.15,.5,y_(.86),1.0),(D,.5,y_(.87),.97)]),'corte')]
    cam=[Texto(-1,T[1]-.05,['Acha as','*três cartolas?*'],190,142,**claro()),
     Selo(T[1]+.5,m2-.06,'1',890,1130,r=84),Texto(m2+.1,T[2]-.05,['*Prateada*'],150,150,sombra=.7),
     Segue(T[2]+.75,m3-.05,'2',[(8.55,100,0),(8.95,112,50),(9.35,104,55),(9.75,95,85),(10.15,110,108),(10.55,132,145)],-52),Segue(T[2]+.75+b(1),m3-.05,'3',[(8.55,220,-20),(8.95,227,30),(9.35,237,38),(9.75,224,60),(10.15,218,85),(10.55,217,125)],-50),
     Pino(m3+.4,T[3]-.05,u,.607,.487,.055),Pino(m3+.4+b(1),T[3]-.05,u,.606,.343,.05),
     Texto(m3+.15,T[3]-.03,['De','*murano*'],1330,140,cx=.40,**claro()),
     Texto(T[3]+.2,T[4]-.05,['Cristais de','*10 mm*'],150,150,sombra=.92),
     nome(T,['Exu','*Capa Preta*'],1075,104,cx=.49),fim(T,'Quer a *sua?*')]
    return Video('1-exu-capa-preta',D,cenas,cam,[m3,T[5]]),dict(voz=voz(k,T),off=31,ar=[T[1],m2,T[2],T[3],m4,T[4]],grave=[0,T[1]+.5,m3,T[4]+1.0,T[5]])

def tir():
    k='tir'; T=tempos(k,[6,8,11,7,7,9]); D=T[6]; A='tiriri/IMG_5569.MOV'
    m2=T[1]+b(4); m3=T[2]+b(6); m4=T[3]+b(3)
    cz=Foto('tir-chao.jpg',[(m3-.15,.66,.32,.26),(m3+.3,.62,.44,.36),(T[3]+.25,.60,.47,.40)])
    cenas=[(0,seg(A,0,T[1],(22.4,24.6)),'corte'),
     (T[1],seg(A,T[1],m2,[(0,5.2),(1,7.0)],[(T[1],.4,.35,1.25),(m2,.4,.35,1.55)]),'l'),(m2,seg(A,m2,T[2],(12.9,14.4),[(m2,.5,.5,1.0),(T[2],.62,.45,1.3)]),'u'),
     (T[2],seg(A,T[2],m3,[(0,8.7),(.3,9.5),(1,10.9)]),'l'),(m3,cz,'corte'),
     (T[3],Foto('tir-perto.jpg',[(T[3]-.15,.26,.62,.30),(T[3]+.4,.30,.80,.40),(m4+.2,.31,.80,.44)]),'d'),(m4,seg(A,m4,T[4],(24.9,25.9)),'l'),
     (T[4],Foto('tir-busto.jpg',[(T[4]-.15,.47,.28,.36),(T[4]+.35,.47,.34,.42),(T[4]+1.25,.49,.5,.75),(T[5]+.3,.49,.5,.74)]),'u'),
     (T[5],Foto('tir-rolo-x.jpg',[(T[5]-.15,.5,y_(.89),1.0),(D,.5,y_(.90),.97)]),'corte')]
    cam=[Texto(-1,T[1]-.05,['Olha esse','*vermelho*'],120,150,sombra=.9),
     Texto(T[1]+.2,T[2]-.05,['Cristais de','*10 mm*'],sobe(1330,130),165,sombra=.92),
     Texto(T[2]+.25,m3-.03,['Dois *caixões*'],150,146,sombra=.75),
     Pino(m3+.35,T[3]-.05,cz,.609,.345,.055),Pino(m3+.35+b(1),T[3]-.05,cz,.590,.503,.065),Texto(m3+.1,T[3]-.03,['De','*murano*'],1370,146,cx=.37,**claro()),
     Texto(T[3]+.25,T[4]-.05,['*Tridente* dourado'],150,122,sombra=.75),
     nome(T,['Exu','*Tiriri*'],1070,140,cx=.49),fim(T,'Quer a *sua?*')]
    return Video('2-exu-tiriri',D,cenas,cam,[m3,T[5]]),dict(voz=voz(k,T),off=38,ar=[T[1],m2,T[2],T[3],m4,T[4]],grave=[0,m3,T[4]+1.0,T[5]])

def cav():
    k='cav'; T=tempos(k,[7,8,8,10,7,9]); D=T[6]; A='caveira/IMG_5552.MOV'
    m3=T[2]+b(4); m4=T[3]+b(5)
    f=Foto('cav-chao-x.jpg',[(0,.5,y_(.49),1.0),(T[1]-.12,.5,y_(.46),1.0),(T[1]+.35,.265,y_(.85),.40),(T[2]-.12,.265,y_(.85),.385),(T[2]+.35,.60,y_(.57),.42),(m3+.3,.60,y_(.57),.40)])
    P=[(.136,.731,-70,-40),(.172,.760,-40,78),(.223,.768,0,-84),(.344,.752,40,78),(.376,.727,76,20),(.392,.695,76,-36)]
    cenas=[(0,f,'corte'),(m3,seg(A,m3,T[3],(17.0,18.0)),'l'),
     (T[3],seg(A,T[3],m4,[(0,33.0),(1,34.0)]),'u'),(m4,seg(A,m4,T[4],[(0,26.0),(1,28.6)]),'l'),
     (T[4],Foto('cav-busto.jpg',[(T[4]-.15,.50,.40,.40),(T[4]+.35,.50,.42,.46),(T[4]+1.25,.505,.5,.75),(T[5]+.3,.505,.5,.74)]),'u'),
     (T[5],Foto('cav-chao-x.jpg',[(T[5]-.15,.5,y_(.88),1.0),(D,.5,y_(.90),1.0)]),'corte')]
    N=[T[1]+.42+b(.5)*i for i in range(6)]
    cam=[Texto(-1,T[1]-.25,['Quantas','*caveiras?*'],230,170,**claro())]
    cam+=[Pino(N[i],T[2]-.12,f,x,y_(y),0,str(i+1),dx,dy,r=46) for i,(x,y,dx,dy) in enumerate(P)]
    cam+=[Texto(T[1]+.35,T[2]-.12,['*Seis* pequenas'],1400,130,**claro()),
     Pino(T[2]+.4,m3-.08,f,.539,y_(.465),.05,'7',-150,-40,r=62),Pino(T[2]+.4+b(1),m3-.08,f,.666,y_(.662),.055,'8',150,40,r=62),
     Texto(T[2]+.35,m3-.08,['*Duas* grandes'],sobe(1560,110),120,cx=.4,**claro()),
     Texto(T[3]+.1,m4-.03,['*8* de *howlita*'],150,146,sombra=.92),Texto(m4+.1,T[4]-.05,['Cristais de','*10 mm*'],sobe(1330,130),165,sombra=.92),
     nome(T,['Exu','*Caveira*'],1075,122,cx=.5),fim(T,'*Gostou?*')]
    return Video('3-exu-caveira',D,cenas,cam,[m3,T[5]]),dict(voz=voz(k,T),off=22,ar=[T[1],T[2],m3,T[3],m4,T[4]],grave=[0]+N+[T[2]+.4,T[2]+.4+b(1),T[4]+1.0,T[5]])

def tran():
    k='tran'; T=tempos(k,[8,9,11,7,7,9]); D=T[6]; A='tranca-rua/IMG_5533.MOV'
    m2=T[1]+b(5); m3=T[2]+b(4); n3=T[2]+b(8)
    f=Foto('tran-chao-x.jpg',[(0,.5,y_(.46),1.0),(T[1]-.12,.5,y_(.43),1.0),(T[1]+.4,.56,y_(.37),.42),(m2+.25,.56,y_(.37),.39)])
    cenas=[(0,f,'corte'),(m2,seg(A,m2,T[2],(21.6,23.0)),'l'),
     (T[2],seg(A,T[2],m3,(25.0,26.6)),'u'),(m3,seg(A,m3,n3,(16.6,19.4)),'l'),(n3,seg(A,n3,T[3],(47.0,48.2)),'corte'),
     (T[3],Foto('tran-mao.jpg',[(T[3]-.15,.45,.25,.55),(T[3]+.4,.45,.52,.62),(T[4]+.25,.45,.54,.68)]),'d'),
     (T[4],Foto('tran-busto.jpg',[(T[4]-.15,.46,.40,.38),(T[4]+.35,.46,.43,.44),(T[4]+1.25,.465,.5,.75),(T[5]+.3,.465,.5,.74)]),'u'),
     (T[5],Foto('tran-chao-x.jpg',[(T[5]-.15,.5,y_(.79),1.0),(D,.5,y_(.81),1.0)]),'corte')]
    cam=[Texto(-1,T[1]-.25,['Viu as','*caveiras?*'],110,150,cx=.37,**claro()),
     Pino(T[1]+.45,m2-.08,f,.502,y_(.288),.052),Pino(T[1]+.45+b(1),m2-.08,f,.596,y_(.451),.058),
     Texto(T[1]+.4,m2-.05,['*Duas*,','pretas'],sobe(1500,100),140,cx=.52,**claro()),
     Texto(m2+.1,T[2]-.05,['*Escondidas*'],150,150,sombra=.92),
     Texto(T[2]+.15,m3-.03,['*Preto*, *vermelho*','e *prateado*'],150,122,sombra=.92),Texto(m3+.15,T[3]-.05,['Cristais de','*10 mm*'],150,160,sombra=.85),
     Texto(T[3]+.4,T[4]-.05,['*Tridente* prateado'],sobe(1530,130),116,sombra=.7),
     nome(T,['Exu','*Tranca Rua*'],1075,100,cx=.49),fim(T,'Quer uma *dessas?*',124)]
    return Video('4-exu-tranca-rua',D,cenas,cam,[n3,T[5]]),dict(voz=voz(k,T),off=17,ar=[T[1],m2,T[2],m3,T[3],T[4]],grave=[0,T[1]+.45,T[1]+.45+b(1),n3,T[4]+1.0,T[5]])

def cig():
    """imagem única e ilustrativa (a do anúncio): uma tomada só, a câmera segue o fio dos pingentes até a firma"""
    k='cig'; T=tempos(k,[6,9,12,7,11,10]); D=T[6]
    p1,p2,p3=T[1]+.27,T[1]+1.33,T[1]+2.55; cr=T[2]+2.35; dx=-.05
    f=Percurso('cig-busto.jpg',[(-.2,.5,.5,.5625),(T[1]-.25,.5,.49,.545),(p1+.05,.475,.345,.20),(p2-.25,.480,.345,.195),(p2+.15,.510,.345,.19),(p3-.25,.514,.345,.19),(p3+.15,.548,.345,.19),(T[2]-.12,.553,.34,.19),
     (T[2]+.22,.60,.17,.24),(T[2]+.75,.655+dx,.33,.23),(T[2]+1.5,.685+dx,.42,.22),(cr,.664+dx,.555,.22),(cr+1.2,.660+dx,.585,.22),(T[3]-.05,.622+dx,.727,.23),(T[3]+.55,.50,.895,.26),(T[4]-.1,.498,.90,.245),(T[4]+.6,.5,.5,.5625),(T[4]+1.6,.5,.499,.555),(T[4]+3.2,.5,.497,.535),(T[5]+.4,.5,.495,.52)])
    m=1254; topo=70; cy=(376+.02*m-topo/1080*m+m*H/W/2)/2407
    cenas=[(0,f,'corte'),(T[5],Foto('cig-busto-x.jpg',[(T[5]-.9,.5,cy,1.0),(D+.9,.5,cy-.012,.93)]),'corte')]
    r=lambda t0,t1,x,y,R: Pino(t0,t1,f,x,y,R,cor=(255,205,96))
    cam=[Brilho(f,[(.15,1.5),(T[1]+.5,T[2]-.2),(T[2]+.8,T[2]+2.2),(cr,cr+1.5),(T[3]+.5,T[4]-.2),(T[4]+.7,T[4]+2.6)]),
     Texto(-1,T[1]-.12,['Olha o que vem'],930,80,sombra=.5),Texto(-.9,T[1]-.12,['*pendurado*'],1035,104,sombra=.5,fala=.2),
     r(p1,p2-.12,.450,.300,.030),r(p2,p3-.12,.512,.316,.032),r(p3,T[2]-.1,.567,.301,.030),
     Texto(p1,p2-.1,['*Tridente*'],1200,150,sombra=.5),Texto(p2,p3-.1,['*Pombagira*'],1200,150,sombra=.5),Texto(p3,T[2]-.08,['*Rosa*'],1200,150,sombra=.5),
     Texto(T[2]+.75,cr-.1,['Miçangas','*vermelhas*','e *pretas*'],930,108,cx=.33,sombra=.5,fala=.9),
     r(cr+.1,T[3]-.55,.661,.568,.036),Texto(cr,T[3]-.15,['*Cristais*','facetados'],930,112,cx=.33,sombra=.5,fala=.6),
     Texto(T[3]+.75,T[4]-.08,['*Firma*','dourada'],250,130,sombra=.4),
     Texto(T[4]+.55,T[5]-.04,['Pombagira','*Cigana*'],720,112,sombra=.4,fala=.4),Texto(T[4]+2.2,T[5]-.04,['feita à mão,','sob encomenda'],1030,72,sombra=.4,fala=.6),
     Aviso(['Imagem','ilustrativa']),fim(T,'Quer a *sua?*')]
    return Video('5-pombagira-cigana',D,cenas,cam,[T[5]]),dict(voz=voz(k,T),off=28,ar=[T[1],T[2]+.2,T[3]+.3,T[4]+.3],grave=[0,p1,p2,p3,cr+.1,T[3]+.6,T[4]+.6,T[5]])
TODOS=dict(capa=capa,tir=tir,cav=cav,tran=tran,cig=cig)
if __name__=='__main__':
    motor.SALTO=sys.argv[1]!='render'
    if '--loja' in sys.argv: sys.argv.remove('--loja'); motor.LOJA=True
    S='-loja' if motor.LOJA else ''
    for n in sys.argv[2:]:
        v,_=TODOS[n]()
        if sys.argv[1]=='folha': v.folha(f'provas/{n}{S}.jpg',18,9)
        elif sys.argv[1]=='quadros': [Image.fromarray(v.quadro(float(t))).save(f'provas/{n}{S}-{t}.jpg') for t in sys.argv[3:]]; break
        else: v.render(f'provas/{n}{S}-mudo.mp4')
