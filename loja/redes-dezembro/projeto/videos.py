"""Os cinco Reels. python3 videos.py folha|render nome..."""
import sys
from motor import *
import motor
# versão 'loja' = TikTok Shop (motor.LOJA=True); a outra é a do WhatsApp. Toda peça sai nas duas.
def L(zap,loja): return loja if motor.LOJA else zap
def sobe(y,d=150): return y-d if motor.LOJA else y
AM=(255,205,96)
def v1():
    ts=[('IMG_3297.MOV',44.6,.5),('IMG_3305.MOV',17.2,.5),('IMG_3295.MOV',1.0,.5),('IMG_3315.MOV',5.0,.5),('IMG_3319.MOV',0.0,.47),('IMG_3318.MOV',34.2,.46)]
    c=[5,10,15,20,27,32,36,43,49]; T=[b(x) for x in c]; D=b(58)
    g=Grade(ts,0,T[0]+.5)
    cenas=[(0,g,'corte'),
     (T[0],Expande(g,seg('IMG_3297.MOV',T[0],T[1],[(0,37.4),(.45,38.6),(1,43.6)]),0,T[0]),'corte'),
     (T[1],seg('IMG_3305.MOV',T[1],T[2],[(0,12.9),(.4,13.9),(1,16.8)]),'l'),
     (T[2],seg('IMG_3295.MOV',T[2],T[3],(4.6,7.2),[(T[2],.5,.5,1.0),(T[3],.5,.55,1.05)]),'u'),
     (T[3],seg('IMG_3315.MOV',T[3],T[4],(5.0,7.6)),'l'),
     (T[4],seg('IMG_3319.MOV',T[4],T[5],(0.0,1.9)),'d'),
     (T[5],seg('IMG_3319.MOV',T[5],T[6],(4.4,6.2)),'corte'),
     (T[6],seg('IMG_3318.MOV',T[6],T[7],[(0,28.2),(.45,30.2),(1,34.6)]),'l'),
     (T[7],Grade(ts,T[7],T[8]),'d'),
     (T[8],seg('IMG_3295.MOV',T[8],D,(9.8,13.4)),'u')]
    def nome(i,a,z,l,y,tam=170,cx=.5,sx=130,sy=250): return [Selo(a+.12,z-.1,str(i),sx,sy,r=84),Texto(a+.2,z,l,y,tam,x=245,sombra=.8,fala=.25)]
    cam=[Texto(-1,T[0]+.12,['Qual dessas','é a *sua?*'],796,130,sombra=0)]
    for k,t0 in((0,-1),(1,T[7])):
        for i in range(6):
            X,Y,w,h=g.ret(i); cam.append(Selo(t0 if k==0 else T[7]+.2+b(.5)*i,(T[0]+.1) if k==0 else T[8]-.02,str(i+1),X+w/2,(Y+h-62) if i<3 else Y+62,r=50))
    cam+=nome(1,T[0]+.25,T[0]+1.62,['*Oxóssi*'],150,160)+nome(2,T[1],T[2]-.1,['*Iansã*'],150,160)+nome(3,T[2],T[3]-.1,['*Oxum*'],150,160)
    cam+=nome(4,T[3],T[4]-.1,['Maria *Mulambo*'],180,108)+nome(5,T[4],T[6]-.1,['Zé *Pilintra*'],168,130)+nome(6,T[6],T[7]-.1,['*Oxum*'],150,160)
    cam+=[Texto(T[7]+.15,T[8]-.05,['Comenta','o *número*'],796,130,sombra=0),Fecho(T[8]+.05,('Feita à mão.',L('*Chama!*','*Vem ver!*')),1090,tam=140,loja=('Loja do TikTok Shop','toque no link aqui embaixo'))]
    voz=[('cor1',.08),('cor2',T[0]+.2),('cor3',T[1]+.08),('cor4',T[2]+.12),('cor5',T[3]+.1),('cor6',T[4]+.05),('cor9',T[6]+.12),('cor7',T[7]+.08),(L('cor8','tk1'),T[8]+.12)]
    return Video('1-qual-dessas-e-a-sua',D,cenas,cam,[T[5]]),dict(voz=voz,off=31,ar=[T[0]+.15,T[1],T[2],T[3],T[4],T[6],T[7],T[8]],grave=[0,T[0]+.4,T[5],T[8]])
def v2():
    T=[b(x) for x in(7,15,22,28,35)]; D=b(48); A='IMG_3297.MOV'
    cenas=[(0,seg(A,0,T[0],(12.4,14.0)),'corte'),
     (T[0],seg(A,T[0],T[1],[(0,28.6),(.5,30.2),(1,34.4)]),'l'),
     (T[1],seg(A,T[1],T[2],[(0,5.6),(.35,7.4),(1,8.6)]),'u'),
     (T[2],seg(A,T[2],T[3],(54.9,56.6),[(T[2],.5,.75,1.0),(T[3],.5,.78,1.25)]),'l'),
     (T[3],seg(A,T[3],T[4],[(0,39.4),(.25,41.2),(.5,44.6),(1,46.2)]),'d'),
     (T[4],seg(A,T[4],D,(46.2,51.6)),'corte')]
    cam=[Texto(-1,T[0]-.05,['De quem é','esta *guia?*'],560,132,cx=.57),
     Selo(T[0]+.1,T[1]-.1,'1',150,250,r=96),Texto(T[0]+1.05,T[1]-.02,['*Verde*,','tons de *terra*'],165,118,x=275,sombra=.8),
     Selo(T[1]+.1,T[2]-.1,'2',150,250,r=96),Texto(T[1]+.95,T[2]-.02,['Uma *pena*'],160,150,x=275,sombra=.8),
     Selo(T[2]+.1,T[3]-.1,'3',150,250,r=96),Texto(T[2]+.9,T[3]-.02,['*Arco* e *flecha*'],175,122,x=275,sombra=.8),
     Texto(T[3]+.75,T[4]+.0,['*Oxóssi!*'],140,200),
     Fecho(T[4]+b(2),('Acertou?','*Comenta!*'),1090,tam=150,logo=not motor.LOJA)]
    return Video('2-de-quem-e-esta-guia',D,cenas,cam,[T[2]+1.0,T[4]]),dict(voz=[('pistas1',.08),('oxo1',T[0]+.1),('oxo2',T[1]+.1),('oxo3',T[2]+.08),('oxo4',T[3]+.4),(L('pistas6','tk2'),T[4]+.12)],off=22,ar=[T[0],T[1],T[2],T[3]],grave=[0,T[0]+.1,T[1]+.1,T[2]+.1,T[3]+.8,T[4]])
def v3():
    R=[(.10,.52),(.50,.345),(.71,.49),(.88,.50),(.58,.67),(.31,.51),(.20,.75)]
    N=[b(8+2*i) for i in range(7)]; T=[b(7),b(23),b(30),b(37)]; D=b(47)
    q=[(T[0]-.15,.45,.5,.62)]
    for i,(x,y) in enumerate(R): q+=[(N[i]-.06,x,y+.03,.34),(N[i]+.36,x,y+.03,.325)]
    q+=[(T[1]+.3,.20,.78,.31)]
    f=Foto('IMG_4339.JPG',q)
    cenas=[(0,Foto('IMG_4335.JPG',[(0,.51,.52,.70),(T[0]*.55,.51,.55,.72),(T[0]+.2,.5,.44,.42)]),'corte'),(T[0],f,'u'),
     (T[1],Foto('IMG_4336.JPG',[(T[1]-.15,.485,.80,.30),(T[1]+.25,.485,.80,.31),(T[1]+1.35,.48,.53,.70),(T[2]+.3,.48,.53,.72)]),'corte'),
     (T[2],Foto('IMG_4340.JPG',[(T[2]-.15,.42,.60,.74),(T[3]+.3,.36,.70,.60)]),'l'),
     (T[3],Foto('IMG_4335.JPG',[(T[3]-.15,.51,.60,.66),(D,.51,.64,.60)]),'corte')]
    cam=[Texto(-1,T[0]-.08,['Quantas *rosas*','tem aqui?'],900,140)]
    for i in range(7): cam.append(Selo(N[i]-.04,(N[i+1]-.06) if i<6 else T[1]-.05,str(i+1),540 if i<6 else 850,sobe(1500,90),r=170 if i<6 else 190))
    cam+=[Texto(T[1]+.8,T[2]-.05,['*Sete* rosas,','um fio *só*'],820,130),Texto(T[2]+.25,T[3]-.05,['Pombagira','*Sete Saias*'],150,150),Fecho(T[3]+.05,('Quer uma',L('feita *pra você?*','*dessas?*')),1090,tam=130)]
    return Video('3-conte-as-rosas',D,cenas,cam,N),dict(voz=[('rosas1',.08)]+[(f'num{i+1}',N[i]) for i in range(7)]+[('rosas3',T[1]+.12),('rosas4',T[2]+.12),(L('rosas5','tk3'),T[3]+.12)],off=17,ar=[T[0],T[1]+.8,T[2]]+[n-.12 for n in N[1:]],grave=[0]+N+[T[3]])
def v4():
    T=[b(x) for x in(3,6,8,11,15,18,23,27)]; D=b(37); A='IMG_1932.MOV'
    cenas=[(0,seg(A,0,T[0],(0.0,.85)),'corte'),(T[0],seg(A,T[0],T[1],(8.9,10.4)),'l'),
     (T[1],seg(A,T[1],T[2],(11.5,12.9)),'u'),(T[2],seg(A,T[2],T[3],(19.4,23.0)),'corte'),
     (T[3],seg(A,T[3],T[4],[(0,25.6),(.45,26.6),(1,28.4)]),'l'),(T[4],seg(A,T[4],T[5],(32.0,36.4),tapa=L(None,(690,1190,880,1280))),'d'),
     (T[5],L(seg(A,T[5],T[6],[(0,48.0),(.35,50.0),(1,52.4)]),seg(A,T[5],T[6],[(0,42.6),(1,46.0)],tapa=(680,1195,880,1285))),'u'),(T[6],seg(A,T[6],T[7],L([(0,83.0),(1,90.4)],[(0,83.0),(.6,87.2),(1,88.3)])),'l'),
     (T[7],L(seg(A,T[7],D,[(0,98.4),(1,103.4)]),Foto('guia-na-mao.png',[(T[7]-.2,.47,.62,.78),(D,.46,.64,.70)])),'corte')]
    cam=[Texto(-1,T[1]-.05,['Olha como a sua','*encomenda* sai'],sobe(1390),130),Texto(T[1]+.25,T[3]-.05,['No *saquinho*'],sobe(1500),160),Texto(T[3]+.1,T[4]-.05,['*Laço* amarrado'],sobe(1500),140),
     Texto(T[4]+.1,T[5]-.02,['*Papel* na caixa'],sobe(1500),140),Texto(T[5]+.15,T[6]-.05,L(['Um cartão de','*agradecimento*'],['A guia bem','*guardada*']),sobe(1380),135),Texto(T[6]+.15,T[7]-.05,['*Tampa* fechada'],sobe(1500),140),
     Fecho(T[7]+.35,('A próxima pode','ser a *sua*'),1130,tam=130,logo=False)]
    return Video('4-como-a-encomenda-sai',D,cenas,cam,[T[2],T[7]]),dict(voz=[('caixa1',.08),('caixa2',T[1]+.1),('caixa3',T[3]+.05),(L('caixa4','tk6'),T[4]+.08),('caixa5',T[6]+.2),(L('caixa6','tk4'),T[7]+.35)],off=71,ar=[T[0],T[1],T[3],T[4],T[5],T[6]],grave=[0,T[2],T[7]-.05])
def v5():
    T=[b(x) for x in(6,10,14,22,27,34)]; D=b(43); A='IMG_3313.MOV'
    cenas=[(0,seg(A,0,T[0],(0.0,2.4)),'corte'),(T[0],seg(A,T[0],T[1],(6.6,7.7),[(T[0],.6,.6,1.0),(T[0]+.7,.72,.66,1.5),(T[1]+.2,.72,.68,1.55)]),'l'),
     (T[1],seg(A,T[1],T[2],(7.7,8.7),[(T[1]-.2,.25,.68,1.4),(T[2]+.2,.2,.76,1.6)]),'l'),
     (T[2],seg(A,T[2],T[3],[(0,24.0),(.3,26.0),(.65,30.0),(1,33.0)]),'u'),
     (T[3],seg(A,T[3],T[4],(4.6,6.8)),'u'),(T[4],seg(A,T[4],T[5],[(0,34.0),(.35,37.2),(1,39.6)]),'d'),(T[5],seg(A,T[5],D,(39.6,43.4)),'corte')]
    cam=[Texto(-1,T[0]-.05,['Chega','bem mais','*perto*'],380,102,cx=.485),Texto(T[0]+.15,T[1]-.03,['*Arco* e *flecha*'],230,150),Texto(T[1]+.12,T[2]-.03,['A *serpente*'],230,160),
     Texto(T[2]+.15,T[3]-.05,['Conta','por *conta*'],700,112,cx=.71),Texto(T[3]+.3,T[4]-.05,['E as','*penas*'],170,150,cx=.47),Texto(T[4]+.9,T[5]+0,['Guia','Luxo','*Caboclo*'],560,118,cx=.47),
     Fecho(T[5]+.1,('Quer a *sua?*',),1190,tam=170)]
    return Video('5-chega-mais-perto',D,cenas,cam,[T[0]+.6,T[5]]),dict(voz=[('cab1',.08),('cab2',T[0]+.08),('cab3',T[1]+.12),('cab4',T[2]+.12),('cab5',T[3]+.12),('cab6',T[4]+.25),(L('ouro7','tk5'),T[5]+.15)],off=38,ar=T[:5],grave=[0,T[0]+.1,T[1]+.1,T[5]])
TODOS=dict(v1=v1,v2=v2,v3=v3,v4=v4,v5=v5)
if __name__=='__main__':
    motor.SALTO=sys.argv[1]!='render'
    if '--loja' in sys.argv: sys.argv.remove('--loja'); motor.LOJA=True
    S='-loja' if motor.LOJA else ''
    for n in sys.argv[2:]:
        v,_=TODOS[n]()
        if sys.argv[1]=='folha': v.folha(f'provas/{n}{S}.jpg',20,10)
        elif sys.argv[1]=='quadros': [Image.fromarray(v.quadro(float(t))).save(f'provas/{n}{S}-{t}.jpg') for t in sys.argv[3:]]; break
        else: v.render(f'provas/{n}{S}-mudo.mp4')
