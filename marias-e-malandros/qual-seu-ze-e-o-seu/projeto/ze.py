"""Qual Seu Zé é o seu? python3 ze.py folha|render|quadros loja|whats [tempos]   (gravação só no desktop)"""
import sys,json,math,re
from motor import *
import motor
CT=json.load(open('audio/voz/cortes.json')); LEITURA=dict(loja='loja-b',whats='whats-a')
P=.15; TINTA=(44,10,16); VERM=(196,16,30); CLARO=dict(cor=TINTA,dest=VERM,cs=(252,252,252),sombra=.6)
NOMES=[('Seu Zé','*das Almas*'),('Seu Zé','*do Morro*'),('Seu Zé','*da Lapa*'),('Seu Zé','*da Estrada*'),('Seu','*Zé Pretinho*'),('Seu','*Malandrinho*'),('Malandro','*Miguel*')]
FN=['2a','2b','2c','2d','3a','3b','3c']; SLOT=[1.35,.9,.9,1.05,1.05,1.05,1.35]
def ceil(x,g=P): return round(math.ceil(x/g-1e-6)*g,4)
def linha(k):
    """cada fala no pulso do tambor; a voz é uma leitura só, cortada nas pausas dela"""
    c=CT[LEITURA[k]]; d=lambda a,b=None:c[b or a]['b']-c[a]['a']; V=[]; T=dict(ini=0.)
    def poe(a,b,t): V.append((a,b,round(t,3))); return t+d(a,b)
    t=ceil(poe('1a','1a',.30)+.22); T['n']=[]
    for f,s in zip(FN,SLOT): T['n'].append(t); poe(f,f,t+.02); t=round(t+max(s,ceil(d(f)+.12)),4)
    T['cor']=t; t=ceil(poe('4a','4a',t+.05)+.1); T['casa']=t; t=ceil(poe('4b','4b',t+.05)+.12)
    T['per']=t; t=ceil(poe('5a','5a',t+.02)+.2)
    T['lista']=t; t=ceil(poe('6a','6a',t+.15)+.3); T['falta']=t; t=ceil(poe('6b','6b',t+.02)+.55)
    T['salve']=t; t=ceil(poe('7a','7a',t+.15)+.25); T['fim']=t; t=ceil(poe('7b','7b',t+.1)+.75); T['bat']=t; T['dur']=t+.75
    return c,T,V
def quando(c,V,fr,n=0.):
    for a,z,t in V:
        if a<=fr<=z: return t-c[a]['a']+c[fr]['a']+n
def depois(c,fr,alvo):
    """volta da voz na pausa mais próxima de alvo; sem pausa perto, o próprio alvo"""
    q=min((q[1] for q in c[fr]['pausas']),key=lambda x:abs(x-alvo)); return q if abs(q-alvo)<.3 else alvo
def ouro(l): return re.sub(r'\*([^*]+)\*',lambda m:' '.join(f'*{w}*' for w in m[1].split()),l)
class Escura(Foto):
    """a mesma foto, desfocada e escurecida, para a lista ficar legível"""
    def em(s,t):
        q=Image.fromarray(super().em(t)).resize((W//4,H//4),Image.BOX).filter(ImageFilter.GaussianBlur(5)).resize((W,H),Image.BICUBIC); return (np.asarray(q,np.float32)*.30+np.array([34,8,14],np.float32)*.62).astype(np.uint8)
class Veu:
    """véu suave atrás do texto do alto: escuro na madeira, branco no fundo branco"""
    def __init__(s,t0,t1,cor=(18,8,8),forca=.66,ate=640):
        s.t0,s.t1,s.cor=t0,t1,cor; y=np.arange(ate+260); s.a=np.repeat((forca*np.clip(1-(y-ate*.62)/(ate*.38+260),0,1)**1.4)[:,None],W,1).astype(np.float32)
    def desenha(s,f,t):
        if s.t0<=t<s.t1: mistura(f,s.cor,s.a,0,0)
class Linha:
    """uma linha da lista: número no círculo e nome, entra pela esquerda"""
    def __init__(s,t0,t1,n,nome,y,cor=CREME,r=46):
        s.t0,s.t1,s.y=t0,t1,y; F=fonte('s',84); im=Image.new('RGBA',(860,130),(0,0,0,0)); d=ImageDraw.Draw(im); g=Image.new('RGBA',(r*4,r*4),(0,0,0,0)); ImageDraw.Draw(g).ellipse((0,0,r*4-1,r*4-1),fill=(255,205,96,255)); g=g.resize((r*2,r*2),Image.LANCZOS); im.alpha_composite(g,(6,65-r))
        d.text((6+r,63),str(n),font=fonte('s',66),fill=(30,12,14,255),anchor='mm'); d.text((130,62),nome,font=F,fill=cor+(255,),anchor='lm'); s.im=np.asarray(im)
    def desenha(s,f,t):
        if t<s.t0 or t>s.t1: return
        u=sai((t-s.t0)/.3); mistura(f,s.im[...,:3],s.im[...,3].astype(np.float32)/255*u,int(130-90*(1-u)),s.y)
def video(k):
    motor.LOJA=k=='loja'; c,T,V=linha(k); N=T['n']; X=lambda fr,n=0.:quando(c,V,fr,n); fimn=N[1:]+[T['cor']]
    A=lambda t0,t1,y,*l,**q:Texto(t0,t1,[ouro(x) for x in l],y,**(dict(tam=120,sombra=.72,fala=.3)|q))
    F=lambda a,t0,t1,cx,cy,w,z=.94,dx=0.,dy=0.:Foto(a,[(t0-.15,cx,cy,w),(t1+.3,cx+dx,cy+dy,w*z)])
    r=lambda t:round(round(t/P)*P,4)
    c5,c6=r(X('4a',depois(c,'4a',.9))),r(X('4a',depois(c,'4a',2.1)))
    q=[r(X('5a',depois(c,'5a',a))) for a in(2.33,3.28)]; q.append(round(q[1]+.6,4)); tc=X('5a',depois(c,'5a',1.7))
    cenas=[(0,Foto('luxo-abre.jpg',[(-.01,.5,.5,1.),(N[0]+.3,.5,.5,.965)]),'corte'),
     (N[0],F('IMG_3656.jpg',N[0],N[1],.19,.70,.38),'corte'),(N[1],F('IMG_3653.jpg',N[1],N[2],.82,.715,.35),'corte'),(N[2],F('IMG_3656.jpg',N[2],N[3],.81,.655,.37),'corte'),(N[3],F('IMG_3656.jpg',N[3],N[4],.70,.33,.36),'corte'),
     (N[4],F('IMG_4434.jpg',N[4],N[5],.66,.62,.52),'corte'),(N[5],F('IMG_4435.jpg',N[5],N[6],.255,.665,.50),'corte'),(N[6],F('miguel.jpg',N[6],T['cor'],.5,.5,1.,.97),'corte'),
     (T['cor'],seg('IMG_5177.MOV',T['cor'],c5,(.05,1.15)),'u'),(c5,F('chapeu.jpg',c5,c6,.5,.52,1.,.98),'l'),(c6,F('luxo-abre.jpg',c6,T['casa'],.5,.5,1.,.96),'l'),
     (T['casa'],Percurso('luxo-abre.jpg',[(T['casa']-.15,.80,.42,.56),(T['casa']+.6,.72,.50,.56),(T['per']+.3,.47,.70,.60)]),'corte'),
     (T['per'],F('IMG_3655.jpg',T['per'],q[0],.5,.5,.75,.97),'u'),(q[0],F('miguel.jpg',q[0],q[1],.42,.66,.62,.95),'corte'),(q[1],F('IMG_5175.jpg',q[1],q[2],.70,.25,.36,.93),'corte'),(q[2],F('IMG_3879.jpg',q[2],T['lista'],.515,.5,.75,.985),'corte'),
     (T['lista'],Escura('IMG_3655.jpg',[(T['lista']-.15,.5,.5,.75),(T['salve']+.3,.5,.5,.68)]),'u'),
     (T['salve'],F('chapeu-perto.jpg',T['salve'],T['fim'],.29,.70,.42,.94),'corte'),(T['fim'],Foto('luxo-fim.jpg',[(T['fim']-.15,.5,.5,1.),(T['dur']*2-T['fim'],.5,.485,.90)]),'u')]
    cam=[A(-1,N[0]-.04,170,'Qual Seu Zé','é o *seu?*',tam=172,**CLARO)]
    BR=(252,252,252); cam+=[Veu(N[0],N[6]),Veu(c5*0+T['cor'],c5,forca=.45),Veu(T['casa'],T['per'],BR,.93,560),Veu(T['per'],q[0],forca=.6),Veu(q[0],q[1],BR,.93,430),Veu(q[1],T['lista'],forca=.5),Veu(T['salve'],T['fim'],BR,.93,560)]
    for i,(a,b) in enumerate(NOMES):
        cl_=CLARO if i==6 else {}; e=fimn[i]-.03
        cam+=[A(N[i]-.02,e,272,a,tam=84,fala=.05,**cl_),A(N[i]+.04,e,352,b,tam=158 if i not in(4,5) else 148,fala=.12,**cl_)]
        s=Selo(N[i],e,str(i+1),540,196,r=76); s.vel=.14; cam.append(s)
    cam+=[A(T['cor']+.1,c5-.04,190,'*Preto*','e branco',tam=150),A(c5+.05,c6-.04,190,'*Vermelho*','e branco',tam=150,**CLARO),A(c6+.05,T['casa']-.04,190,'As *três cores*','juntas',tam=138,**CLARO),
     A(T['casa']+.05,T['per']-.04,190,'Cada casa tem','o *seu jeito*',tam=132,**CLARO),
     A(T['per']+.05,q[0]-.04,150,'*Personalize*',tam=140,sombra=.85),A(tc-.05,q[0]-.04,310,'cores',tam=150,sombra=.85,fala=.05),
     A(q[0]+.03,q[1]-.04,210,'*pingentes*',tam=160,**CLARO),A(q[1]+.03,q[2]-.04,210,'*firmas*',tam=170,sombra=.85),A(q[2]+.03,T['lista']-.04,210,'e *medida*',tam=170,sombra=.9),
     A(T['lista']+.05,T['salve']-.04,150,'Comenta o *número*',tam=112,sombra=.2)]
    y0=350; dy=136
    cam+=[Linha(T['lista']+.12+.07*i,T['salve']-.04,i+1,n,y0+dy*i) for i,n in enumerate(['Zé das Almas','Zé do Morro','Zé da Lapa','Zé da Estrada','Zé Pretinho','Malandrinho','Malandro Miguel'])]
    cam+=[Linha(T['falta']+.02,T['salve']-.04,'?','Faltou o seu?',y0+dy*7+16,cor=(255,205,96))]
    cam+=[A(T['salve']+.08,T['fim']-.04,190,'Salve a','*malandragem!*',tam=146,**CLARO),
     Fecho(T['fim']+.1,('Quer a *sua?*',),1350 if k=='loja' else 1270,tam=140,logo=False,fala=.35)]
    bat=[.02]+N+[T['cor'],c5,c6,T['per'],q[0],q[1],q[2],T['salve'],T['bat']]
    return Video(f'qual-seu-ze-{"tiktok-shop" if k=="loja" else "whatsapp"}',T['dur'],cenas,cam,bat),dict(c=c,T=T,V=V,c5=c5,c6=c6,q=q)
if __name__=='__main__':
    m,k=sys.argv[1:3]; motor.SALTO=m!='render'; v,i=video(k); print(k,round(v.dur,2),i['T'],i['c5'],i['c6'],i['q'])
    if m=='quadros':
        for t in sys.argv[3:]: Image.fromarray(v.quadro(float(t))).save(f'provas/q-{k}-{t}.jpg',quality=92)
    elif m=='meio':   # um quadro no fim de cada cena, em miniatura (leve)
        ts=[max(0,(b[0] if b else v.dur)-.25) for a,b in zip(v.c,v.c[1:]+[None])]; v.folha(f'provas/m-{k}.jpg',len(ts),7,ts=ts)
    elif m=='render':
        import subprocess; a,n=(int(x) for x in sys.argv[3:5]); M=int(round(v.dur*FPS)); i0,i1=M*a//n,M*(a+1)//n
        import platform; assert not platform.node().startswith('vps-'),'gravação só no desktop'
        e=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-c:v','ffv1','-threads','2',f'/var/tmp/ze-{k}-{a}.mkv'],stdin=subprocess.PIPE)
        for j in range(i0,i1): e.stdin.write(v.quadro(j/FPS).tobytes())
        e.stdin.close(); assert e.wait()==0; [x[1].fecha() for x in v.c]; print('parte',a,i1-i0)
