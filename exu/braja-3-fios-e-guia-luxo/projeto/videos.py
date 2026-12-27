"""Brajá de Exu 3 fios e Guia Luxo Exu, só versão TikTok Shop. python3 videos.py folha|render|quadros nome... --loja   (rodar no PC desktop)"""
import sys,json,math
from motor import *
import motor
motor.LOJA=True
TINTA=(44,10,16); VERM=(196,16,30); BRANCO=(250,248,246); OURO=(255,205,96)
def claro(**k): return dict(cor=TINTA,dest=VERM,cs=BRANCO,sombra=.75)|k
C=json.load(open('audio/voz3/cortes.json'))
LEITURA={'lux':'lux-loja-a','lux-loja':'lux-loja-a','bra':'bra-loja-g','bra-loja':'bra-loja-g'}
MIN=dict(lux=[6,9,9,10,9,9],bra=[6,10,9,9,8,9])
def tempos(k):
    T=[0.]; F=C[LEITURA[k]]['falas']
    for i in range(6):
        a,z=F[k+(str(i+1) if i<5 else 'L')]; T.append(T[-1]+b(max(MIN[k][i],math.ceil((z-a+(.34 if i<5 else 1.5))/BT))))
    return T
def voz(k,T): return [(f'{k}{i+1}' if i<5 else k+'L',T[i]+(.06 if i==0 else .12)) for i in range(6)]
def fr(k,T,i,n):
    f,t=voz(k,T)[i-1]; return t+.03+C[LEITURA[k]]['volta'][f][n-1]
S=dict(sombra=.9)
def person(p,z,q): return [Texto(p,z,['*Personalize*'],128,122,fala=.3,**q),Texto(p+.35,z,['cores, pingentes, firmas e medida'],296,50,f='n',fala=.8,**q)]

def lux():
    k='lux'; T=tempos(k); X=lambda v:v/1400; Y=lambda v:v/1867; p2,p3=fr(k,T,2,1),fr(k,T,2,2); m3=fr(k,T,3,1)-.06; q=fr(k,T,4,1); m5=T[4]+b(2); p=fr(k,T,5,1)
    a=Foto('lux-manequim.jpg',[(-.1,.4985,.5335,.70),(T[1]+.3,.4985,.534,.692)])
    f=Foto('lux-perto.jpg',[(T[1]-.15,X(690),.47,.66),(T[1]+.5,X(730),.4517,.60),(T[2]+.3,X(730),.4517,.575)])
    c=Foto('lux-perto.jpg',[(m3-.15,X(800),.72,.50),(m3+.5,X(850),.76,.44),(T[3]+.3,X(850),.76,.42)])
    d=Foto('lux-queda.jpg',[(T[3]-.15,X(690),.28,.50),(T[3]+.45,X(690),.32,.50),(T[3]+1.7,X(755),.5,.75),(T[4]+.3,X(755),.5,.745)])
    e=Foto('lux-queda.jpg',[(T[4]-.15,X(660),Y(1230),.30),(m5+.3,X(660),Y(1235),.265)])
    w=Foto('lux-branco.jpg',[(m5-.15,.5,.47,.99),(T[5]+.3,.5,.47,.97)])
    z=Foto('lux-mesa.jpg',[(T[5]-.15,.5,.5705,1.0),(T[6],.5,.569,.985)])
    cenas=[(0,a,'corte'),(T[1],f,'u'),(T[2],seg('lux-2897.mp4',T[2],m3,(.35,1.95)),'l'),(m3,c,'u'),(T[3],d,'d'),(T[4],e,'u'),(m5,w,'corte'),(T[5],z,'u')]
    R=lambda t0,t1,x,y,r:Pino(t0,t1,f,X(x),Y(y),r)
    cam=[Texto(-1,T[1]-.05,['Quanto','*detalhe*','numa guia só?'],1140,80,sombra=.8,cx=.5),
     R(T[1]+.2,p2-.05,445,500,.085),R(p2,p3-.05,730,705,.115),R(p3,T[2]-.1,1010,490,.095),
     Texto(T[1]+.15,p2-.05,['O *sete*'],1270,150,sombra=.6),Texto(p2,p3-.05,['O *tridente*'],1270,150,sombra=.6),Texto(p3,T[2]-.05,['A *chave*'],1270,150,sombra=.6),
     Texto(T[2]+.2,m3-.03,['*Sete*','búzios','duplos'],1080,112,sombra=.7,cx=.61),
     Texto(m3+.08,T[3]-.05,['*Três* caveiras','vermelhas'],260,106,sombra=.7,cx=.40),
     Texto(T[3]+.75,q-.05,['*120 cm*','aberta'],1120,96,sombra=.85,cx=.80),Texto(q,T[4]-.05,['*60 cm*','fechada'],1120,96,sombra=.85,cx=.80),
     Texto(m5+.05,p-.05,['Guia Luxo','*de Exu*'],104,128,fala=.4,**claro())]+person(p,T[5]-.05,claro())+[Fecho(T[5]+.12,('Quer a *sua?*',),1300,tam=165,logo=False,fala=.4)]
    ef=[('contas-toque',.1,.17),('pingente',T[1]+.2,.2),('tridente',p2,.2),('pingente',p3,.2),('contas-escorrendo',T[2]+.1,.17),('pedra',m3+.15,.24),('mao-contas',T[3]+.2,.15),('pingente',T[4]+.2,.18),('pousa',m5+.05,.2)]
    return Video('guia-luxo-exu',T[6],cenas,cam,[m5,T[5]]),dict(voz=voz(k,T),T=T,ef=ef,grave=[0,m3,m5,T[5]])

def bra():
    k='bra'; T=tempos(k); X=lambda v:v/1400; Y=lambda v:(v/1867+.26)/1.26; U=lambda w:1-w*1400/1867*16/9/2/1.26; p2,p3=fr(k,T,2,1),fr(k,T,2,2); m3=fr(k,T,3,1)-.1; q=fr(k,T,4,1); p=fr(k,T,5,1)
    a=Foto('bra-alto.jpg',[(-.1,X(690),U(.94),.94),(T[1]+.3,X(690),U(.92),.92)])
    s=Foto('bra-alto.jpg',[(T[1]-.15,X(690),Y(620),.82),(T[1]+.4,X(690),Y(580),.78),(p3-.25,X(690),Y(580),.77),(p3+.4,X(670),Y(1500),.46),(T[2]+.3,X(670),Y(1500),.44)])
    f=Foto('bra-alto.jpg',[(T[2]-.15,X(640),Y(420),.34),(T[2]+.4,X(640),Y(470),.32),(m3-.45,X(640),Y(500),.31),(m3+.2,X(685),Y(880),.42),(T[3]+.3,X(685),Y(880),.41)])
    d=Foto('bra-alto2.jpg',[(T[3]-.15,X(660),U(.94),.94),(T[4]+.3,X(660),U(.92),.92)])
    n=Foto('bra-alto.jpg',[(T[4]-.15,X(670),Y(1560),.36),(T[4]+.35,X(670),Y(1540),.38),(T[4]+1.0,X(690),U(.94),.94),(T[5]+.3,X(690),U(.93),.93)])
    z=Foto('bra-branco.jpg',[(T[5]-.15,.5,.5,1.0),(T[6],.5,.496,.99)])
    cenas=[(0,a,'corte'),(T[1],s,'corte'),(T[2],f,'l'),(T[3],d,'u'),(T[4],n,'d'),(T[5],z,'u')]
    P=[(290,522,1),(480,285,1),(940,262,-1),(1080,555,-1)]; t0=T[1]+.2; dt=(p3-1.0-t0)/3
    cam=[Texto(-1,T[1]-.05,['Quantas *caveiras?*'],150,118,**S),Texto(T[1]+.1,p3-.3,['São *cinco*'],150,140,**S)]
    cam+=[Pino(t0+i*dt,p3-.2,s,X(x),Y(y),0,str(i+1),dx=98*o,r=42) for i,(x,y,o) in enumerate(P)]+[Pino(p3+.35,T[2]-.05,s,X(671),Y(1550),0,'5',dx=-150,r=58)]
    cam+=[Texto(p3+.3,T[2]-.05,['Uma no','*pingente*'],1440,84,sombra=.6,cx=.80),
     Texto(T[2]+.2,m3-.4,['*Três*','fios','torcidos'],860,120,sombra=.6,cx=.55),Texto(m3+.08,T[3]-.05,['Firma *preta*'],1420,92,sombra=.6,fala=.2),
     Texto(T[3]+.15,q-.05,['*120 cm* aberto'],150,122,**S),Texto(q,T[4]-.05,['*60 cm* fechado'],150,122,**S),
     Texto(T[4]+.4,p-.05,['Brajá *de Exu*'],140,130,fala=.4,**S)]+person(p,T[5]-.05,S)+[Fecho(T[5]+.12,('Quer o *seu?*',),1300,tam=165,logo=False,fala=.4)]
    ef=[('contas-escorrendo',.1,.17)]+[('pedra',t0+i*dt,.2) for i in range(4)]+[('pingente',p3+.35,.22),('mao-contas',T[2]+.1,.16),('murano',m3+.45,.18),('contas-toque',T[3]+.15,.17),('tridente',T[4]+.2,.2),('pousa',T[5]+.05,.2)]
    return Video('braja-de-exu-3-fios',T[6],cenas,cam,[T[1],T[5]]),dict(voz=voz(k,T),T=T,ef=ef,grave=[0,T[1],T[4]+1.0,T[5]])
TODOS=dict(lux=lux,bra=bra)
if __name__=='__main__':
    motor.SALTO=sys.argv[1]!='render'
    if '--loja' in sys.argv: sys.argv.remove('--loja')
    if sys.argv[1]=='quadros':
        v,_=TODOS[sys.argv[2]](); [Image.fromarray(v.quadro(float(t))).save(f'provas/{sys.argv[2]}-loja-{t}.jpg') for t in sys.argv[3:]]; sys.exit()
    for n in sys.argv[2:]:
        v,_=TODOS[n](); print(n,round(v.dur,2))
        if sys.argv[1]=='folha': v.folha(f'provas/{n}-loja.jpg',24,8)
        else: v.render(f'provas/{n}-loja-mudo.mp4')
