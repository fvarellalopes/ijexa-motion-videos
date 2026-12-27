"""Guia Luxo Exu, "Sem Exu, não se faz nada". python3 forca.py folha|render|quadros loja|whats [tempos]   (no desktop)"""
import sys,json,math
from motor import *
import motor
CT=json.load(open('audio/voz3/cortes.json')); LEITURA=dict(loja='loja-c',whats='whats-c')
P=.15; Q=.6   # pulso do atabaque e batida
OURO=(255,205,96); TINTA=(44,10,16); VERM=(196,16,30); BRANCO=(250,248,246); CLARO=dict(cor=TINTA,dest=VERM,cs=BRANCO,sombra=.75)
def ceil(x,g): return round(math.ceil(x/g-1e-6)*g,4)
def linha(k):
    c=CT[LEITURA[k]]; d=lambda a,b:c[b]['b']-c[a]['a']
    V=[]; T=[0.]   # V: blocos de voz contínuos (primeira frase, última frase, início no vídeo)
    V.append(('1a','1b',1.35)); T.append(ceil(1.35+d('1a','1b')+.1,P))
    V.append(('2a','2b',T[1]+.15)); T.append(T[1]+ceil(.15+d('2a','2b')+.35,Q))
    V.append(('3a','3b',T[2]+.12)); T.append(T[2]+ceil(.12+d('3a','3b')+.1,Q))
    V.append(('4a','4b',T[3]+.12)); T.append(T[3]+ceil(.12+d('4a','4b')+.1,Q))
    V.append(('5a','5a',T[4]+.45)); T.append(T[4]+ceil(.45+d('5a','5a')+.2,Q))
    V.append(('6a','6a',T[5]+.04)); T.append(T[5]+ceil(.04+d('6a','6a')+.05,.48))
    V.append(('7a','7c',T[6]+1.0)); T.append(T[6]+ceil(1.0+d('7a','7c')+.25,P))
    V.append(('8a','8a',T[7]+.2)); T.append(T[7]+ceil(.2+d('8a','8a')+.02,P))          # T[8]: o tambor volta
    V.append(('8b','8b',T[8]+2*Q+.08)); T.append(T[8]+ceil(2*Q+.08+d('8b','8b')+.4,Q))   # T[9]: chamada
    V.append(('9a','9b',T[9]+.12)); f=T[9]+ceil(.12+d('9a','9b')+.9,Q); T.append(f+.9)   # f: batida final
    return c,T,V,f
def quando(c,V,fr,n=None,fim=False):
    """instante, no vídeo, em que começa a frase fr (ou o trecho depois da pausa n)"""
    for a,z,t in V:
        if a<=fr<=z:
            o=t-c[a]['a']+c[fr]['a']; return o if n is None else o+n
def depois(c,fr,alvo):
    """a volta da voz depois da pausa mais próxima de alvo segundos"""
    return min((q[1] for q in c[fr]['pausas']),key=lambda x:abs(x-alvo))
class Ceu(Clipe):
    """a cena do personagem, descida para dar lugar ao texto; o céu escuro de cima é prolongado"""
    def __init__(s,*a,D=0,**k): super().__init__(*a,**k); s.D=D
    def em(s,t):
        if getattr(s,'c2',None) and s.c2[0]==t: return s.c2[1]
        q=super().em(t); d=s.D
        if not d: return q
        e=np.asarray(Image.fromarray(q[:24]).resize((W//8,1),Image.BOX).filter(ImageFilter.GaussianBlur(3)).resize((W,d),Image.BICUBIC),np.float32)
        y=(np.arange(d)/d)[:,None,None]; f=np.empty_like(q); f[d:]=q[:H-d]; f[:d]=(e*(.45+.55*y)).astype(np.uint8)
        k=40; m=(np.arange(k)/k)[:,None,None]; f[d:d+k]=(e[-1:]*(1-m)+q[:k]*m).astype(np.uint8); s.c2=(t,f); return f
class Noite(Clipe):
    """clipe real da peça com o fundo da oficina escurecido"""
    def em(s,t):
        q=super().em(t)
        if not hasattr(s,'m'):
            from PIL import ImageDraw as D
            pol=[(.2,0),(.14,.1),(.115,.3),(.125,.45),(.17,.6),(.2,.72),(.2,.8),(.13,.88),(.13,1),(.76,1),(.79,.8),(.77,.6),(.775,.4),(.755,.15),(.62,.0)]
            m=Image.new('L',(W//4,H//4),0); D.Draw(m).polygon([((x*1080-20)/810*W/4,y*H/4) for x,y in pol],fill=255); s.m=np.asarray(m.filter(ImageFilter.GaussianBlur(16)).resize((W,H),Image.BILINEAR),np.float32)[...,None]/255
        a=q.astype(np.float32); g=a.mean(2,keepdims=True); f=(g*.55+a*.45)*np.array([1.05,.92,.78],np.float32)*.24; return (a*s.m+f*(1-s.m)).astype(np.uint8)
BUZ=[(.262,.075),(.18,.165),(.152,.295),(.158,.42),(.185,.53),(.205,.638),(.23,.742)]; TUNS=[0,4,7,8,12,13,15]
def ouro(l):
    """*trecho com várias palavras* -> destaque em cada palavra"""
    import re; return re.sub(r'\*([^*]+)\*',lambda m:' '.join(f'*{w}*' for w in m[1].split()),l)
def video(k):
    motor.LOJA=k=='loja'; c,T,V,fim=linha(k); X=lambda fr,n=None:quando(c,V,fr,n)
    A=lambda t0,t1,y,*l,**q:Texto(t0,t1,[ouro(x) for x in l],y,**(dict(tam=100,sombra=.72,fala=.35)|q))
    # 1 personagem encara: peça inteira desde o primeiro quadro
    c1=Ceu('rei-a.mp4',[(-.01,.17),(.93,1.1),(T[1]+.4,3.7)],D=100)
    # 2 a câmera corre pelo fio preto
    c2=Percurso('n-2896.jpg',[(T[1]-.2,.80,.20,.40),(T[1]+.9,.765,.36,.36),(T[1]+2.0,.725,.58,.36),(T[2]+.3,.675,.765,.38)])
    # 3 os sete búzios, um por batida
    c3=Foto('n-2896.jpg',[(T[2]-.15,.335,.41,.67),(T[2]+3.0,.33,.405,.63)]); m3=T[2]+18*P
    c3b=Noite('lux-2897.mp4',[(m3-.15,.1),(T[3]+.3,1.9)])
    # 4 preto e vermelho
    m4=T[3]+round((X('4b')-.06-T[3])/P)*P
    c4=Foto('n-2896.jpg',[(T[3]-.15,.42,.33,.36),(m4+.3,.415,.34,.33)]); c4b=Foto('n-2896.jpg',[(m4-.15,.655,.23,.35),(T[4]+.3,.665,.2,.31)])
    # 5 tridente
    c5=Foto('n-2896.jpg',[(T[4]-.2,.5185,.50,.17),(T[4]+.35,.5185,.50,.20),(T[4]+1.25,.517,.515,.44),(T[5]+.3,.517,.515,.42)])
    # 6 caveira, chave, sete, peça inteira
    g=.12; r6=lambda alvo:T[5]+round((X('6a')+alvo-T[5])/g)*g; a6,b6,d6=r6(depois(c,'6a',.95)),r6(depois(c,'6a',1.72)),r6(depois(c,'6a',2.8))
    c6=Foto('n-2895.jpg',[(T[5]-.15,.665,.78,.36),(a6+.2,.665,.79,.33)]); c6b=Foto('n-2896.jpg',[(a6-.1,.755,.37,.33),(b6+.2,.755,.37,.30)]); c6c=Foto('n-2896.jpg',[(b6-.1,.275,.375,.32),(d6+.2,.275,.375,.29)])
    c6d=Foto('n-2894.jpg',[(d6-.1,.4985,.5335,.70),(T[6]+.3,.4985,.534,.685)])
    # 7 silêncio, o olhar; depois a guia aberta
    m7=X('7c')-.08; c7=Ceu('olhar-c.mp4',[(T[6]-.1,.05),(m7+.3,3.95)])
    c7b=Foto('n-2890.jpg',[(m7-.2,.80,.45,.46),(m7+.8,.815,.425,.36),(T[7]+.3,.815,.425,.335)])
    # 8 Laroyê: o cumprimento; peça inteira no claro
    m8=T[8]+2*Q; c8=Ceu('chega-a.mp4',[(T[7]-.15,.1),(T[8]+.3,2.05)],[(T[7],.5,.33,1.18),(T[8],.5,.33,1.5)]); c8r=Ceu('rei-b.mp4',[(T[8]-.1,0),(m8+.3,1.6)],D=100); c8b=Foto('lux-branco.jpg',[(m8-.15,.5,.47,1.0),(T[9]+.3,.5,.47,.97)])
    c9=Foto('lux-mesa.jpg',[(T[9]-.15,.5,.5705,1.0),(T[10],.5,.569,.985)])
    cenas=[(0,c1,'corte'),(T[1],c2,'corte'),(T[2],c3,'l'),(m3,c3b,'corte'),(T[3],c4,'u'),(m4,c4b,'corte'),(T[4],c5,'corte'),(T[5],c6,'corte'),(a6,c6b,'corte'),(b6,c6c,'corte'),(d6,c6d,'corte'),(T[6],c7,'corte'),(m7,c7b,'u'),(T[7],c8,'corte'),(T[8],c8r,'corte'),(m8,c8b,'corte'),(T[9],c9,'u')]
    p3=X('3b')+depois(c,'3b',2.62); p8=X('8b')+depois(c,'8b',1.0)
    cam=[A(-1,T[1]-.05,112,'Sem Exu, *não se faz nada*',tam=90,sombra=.5),
     A(X('2a')+.45,X('2b')-.1,1250,'Mensageiro.',tam=104,x=54),A(X('2b')+.1,T[2]-.05,1250,'*Movimento.*',tam=104,x=54,fala=.2)]
    cam+=[Pino(T[2]+n*P,(T[2]+TUNS[i+1]*P+.08) if i<6 else m3-.03,c3,x+.012,y,.085) for i,(n,(x,y)) in enumerate(zip(TUNS,BUZ))]
    cam+=[Selo(T[2]+n*P,(T[2]+TUNS[i+1]*P) if i<6 else m3-.03,str(i+1),760,1540,r=125) for i,n in enumerate(TUNS)]
    for q in cam[-14:]: q.vel=.11
    cam+=[A(m3+.05,p3-.03,1120,'Leva a','*pergunta.*',tam=108,cx=.64),A(p3,T[3]-.05,1120,'Traz a','*resposta.*',tam=108,cx=.64),
     A(T[3]+.12,m4-.02,190,'*Preto*','da terra',tam=140,cx=.6),A(m4+.02,T[4]-.05,560,'*Vermelho*','da vida',tam=116,cx=.31,dest=(255,92,84)),
     A(X('5a')+depois(c,'5a',1.1),T[5]-.05,1340,'Símbolo sagrado','*de Exu*',tam=112),
     A(d6+.05,T[6]-.02,1130,'Cada casa','*lê do seu*','*jeito*',tam=92),
     A(X('7a'),m7-.1,118,'E o *fundamento?*',tam=112,sombra=.6),A(X('7c')+depois(c,'7c',1.62)-.05,T[7]-.05,190,'Quem amarra','*é a sua casa*',tam=128,sombra=.85),
     A(X('8a'),m8-.05,112,'Laroyê, *Exu*',tam=116,sombra=.6),
     A(m8+.02,p8-.05,104,'Guia Luxo','*de Exu*',tam=128,**CLARO),A(p8,T[9]-.05,128,'*Personalize*',tam=122,**CLARO),A(p8+.3,T[9]-.05,296,'cores, pingentes, firmas e medida',tam=50,f='n',**(CLARO|dict(fala=.6))),
     Pino(X('7c')+.35,T[7]-.05,c7b,.793,.437,.05),
     Fecho(T[9]+.12,('Quer a *sua?*',),1300 if k=='loja' else 1170,tam=165,logo=False,fala=.4)]
    bat=[.03,.48,.93,T[1],m3,m4,T[4],T[5],a6,b6,d6,T[8],m8,fim]
    inf=dict(c=c,T=T,V=V,fim=fim,m3=m3,m4=m4,a6=a6,b6=b6,d6=d6,m7=m7,m8=m8)
    return Video(f'guia-luxo-exu-forca-{"tiktok-shop" if k=="loja" else "whatsapp"}',T[10],cenas,cam,bat),inf
if __name__=='__main__':
    m,k=sys.argv[1:3]; motor.SALTO=m!='render'; v,i=video(k)
    print(k,round(v.dur,2),{a:(b if not isinstance(b,list) else [round(x,2) for x in b]) for a,b in i.items() if a not in('c','V')})
    if m=='quadros': [Image.fromarray(v.quadro(float(t))).save(f'provas/q-{k}-{t}.jpg',quality=92) for t in sys.argv[3:]]
    elif m=='folha':   # partes em paralelo: folha loja 0 4
        a,n=(int(x) for x in sys.argv[3:5]); ts=[round((j+.5)*v.dur/40*30)/30 for j in range(40)]; ts[0]=0; v.folha(f'provas/f-{k}-{a}.jpg',40//n,10,ts=ts[a*40//n:(a+1)*40//n])
    elif m=='render':   # partes em paralelo: render loja 0 6
        a,n=(int(x) for x in sys.argv[3:5]); N=int(round(v.dur*FPS)); i0,i1=N*a//n,N*(a+1)//n
        e=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-c:v','ffv1','-threads','2',f'/var/tmp/forca-{k}-{a}.mkv'],stdin=subprocess.PIPE)
        for q in range(i0,i1): e.stdin.write(v.quadro(q/FPS).tobytes())
        e.stdin.close(); assert e.wait()==0; [x[1].fecha() for x in v.c]; print('parte',a,i1-i0)
