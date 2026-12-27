"""Motor de Reels 9:16: filmagem com rampa de velocidade, foto com câmera, transições na batida e texto na fala."""
import subprocess, bisect, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
W,H,FPS=1080,1920,30
BT=0.40913
CREME=(252,245,230)
GF='../originais/'; SALTO=False
LOJA=False  # True = versão TikTok Shop: sem número, sem site, chamada para o link da loja; textos fora da área do app
def b(n): return n*BT
def cl(x,a=0.,c=1.): return max(a,min(c,x))
def suave(u): u=cl(u); return u*u*u*(u*(6*u-15)+10)
def sai(u): u=cl(u); return 1-(1-u)**4
def interp(ks,t):
    """keyframes [(t,v...)] com suavização entre eles"""
    if t<=ks[0][0]: return np.array(ks[0][1:],float)
    for p,q in zip(ks,ks[1:]):
        if t<=q[0]:
            u=suave((t-p[0])/(q[0]-p[0])); return np.array(p[1:],float)*(1-u)+np.array(q[1:],float)*u
    return np.array(ks[-1][1:],float)

def borra(f,cx):
    """desfoca o contato impresso na etiqueta branca (só onde é papel claro, para não borrar mão nem conta)"""
    x0,y0,x1,y1=cx; q=f[y0:y1,x0:x1]; g=np.asarray(Image.fromarray(q).filter(ImageFilter.GaussianBlur(9)),np.float32)
    m=((g.min(2)>120)&(g.max(2)-g.min(2)<70)).astype(np.uint8)*255; m=np.asarray(Image.fromarray(m).filter(ImageFilter.GaussianBlur(4)),np.float32)[...,None]/255
    h,w=m.shape[:2]; e=np.minimum(np.minimum(np.arange(w),np.arange(w)[::-1])[None],np.minimum(np.arange(h),np.arange(h)[::-1])[:,None]); m=m*np.clip(e/12,0,1)[...,None]
    f=f.copy(); f[y0:y1,x0:x1]=(q*(1-m)+g*m).astype(np.uint8); return f

class Clipe:
    """mapa: [(t_saida, t_fonte), ...] linear por trechos. quadro: [(t,cx,cy,zoom)]"""
    def __init__(s,arq,mapa,quadro=None,esc=1.0,tapa=None):
        s.tapa=tapa; s.mapa=mapa; s.q=quadro; s.w,s.h=int(W*esc),int(H*esc)
        s.t0=mapa[0][1]; d=mapa[-1][1]-s.t0+0.6
        s.arq=arq; s.p=None; s.cmd=(['ffmpeg','-v','fatal','-threads','2','-ss',f'{s.t0:.4f}','-i',GF+arq,'-t',f'{d:.3f}','-an','-vf',
            f'fps=60,scale={s.w}:{s.h}:flags=lanczos:in_color_matrix=bt709','-pix_fmt','rgb24','-f','rawvideo','-'])
        s.n=-1; s.ult=None; s.cache=None
    def _le(s):
        if s.p is None: s.p=subprocess.Popen(s.cmd,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,bufsize=0)
        r=bytearray(s.w*s.h*3); mv=memoryview(r); k=0
        while k<len(r):
            g=s.p.stdout.readinto(mv[k:])
            if not g:
                r=b''
                if s.p.wait()!=0: raise RuntimeError('leitura do vídeo interrompida: '+s.arq)   # evita imagem parada sem aviso
                break
            k+=g
        if len(r)==s.w*s.h*3: s.ult=np.frombuffer(r,np.uint8).reshape(s.h,s.w,3)
        s.n+=1
    def fonte(s,t):
        m=s.mapa
        if t<=m[0][0]: return m[0][1]
        for p,q in zip(m,m[1:]):
            if t<=q[0]: return p[1]+(q[1]-p[1])*(t-p[0])/(q[0]-p[0])
        return m[-1][1]
    def em(s,t):
        if s.cache and s.cache[0]==t: return s.cache[1]
        a=int(round((s.fonte(t)-s.t0)*60)); z=max(a+1,int(round((s.fonte(t+0.6/FPS)-s.t0)*60)))
        while s.n<a and not SALTO: s._le()
        if SALTO:
            s.ult=np.frombuffer(subprocess.run(['ffmpeg','-v','fatal','-threads','1','-ss',f'{s.fonte(t):.3f}','-i',GF+s.arq,'-frames:v','1','-vf',f'scale={s.w}:{s.h}','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE).stdout,np.uint8).reshape(s.h,s.w,3); s.n=1e9; z=0
        ac=None;k=1
        if z>a+1:
            ac=s.ult.astype(np.uint16);
            while s.n<z-1: s._le(); ac+=s.ult; k+=1
            f=(ac//k).astype(np.uint8)
        else: f=s.ult
        if s.tapa: f=borra(f,s.tapa)
        if s.q:
            cx,cy,zz=interp(s.q,t)
            if zz>1.001:
                w,h=s.w/zz,s.h/zz; x=cl(cx*s.w-w/2,0,s.w-w); y=cl(cy*s.h-h/2,0,s.h-h)
                f=np.asarray(Image.fromarray(f).resize((s.w,s.h),Image.BICUBIC,box=(x,y,x+w,y+h)))
        s.cache=(t,f); return f
    def fecha(s):
        if s.p: s.p.kill(); s.p.stdout.close(); s.p.wait(); s.p=None

class Foto:
    """quadro: [(t,cx,cy,largura)] em fração da foto"""
    def __init__(s,arq,quadro):
        s.arq=arq; s.q=quadro
        with Image.open('fotos/'+arq) as im: s.W,s.H=im.size   # só abre a foto quando a cena é usada (economiza memória)
    _mem={}
    @property
    def n(s):
        m=Foto._mem
        if s.arq not in m:
            im=ImageOps.exif_transpose(Image.open('fotos/'+s.arq)).convert('RGB'); m[s.arq]=[im,im.resize((s.W//2,s.H//2),Image.LANCZOS),im.resize((s.W//4,s.H//4),Image.LANCZOS)]
            while len(m)>2: m.pop(next(iter(m)))
        return m[s.arq]
    def _cx(s,t):
        cx,cy,w=interp(s.q,t); w*=s.W; w=min(w,s.W,s.H*W/H); h=w*H/W
        return cl(cx*s.W-w/2,0,s.W-w),cl(cy*s.H-h/2,0,s.H-h),w,h
    def _d(s,c):
        x,y,w,h=c; k=0 if w/W<1.9 else (1 if w/W<3.8 else 2); f=2**k
        return np.asarray(s.n[k].resize((W,H),Image.BICUBIC,box=(x/f,y/f,min((x+w)/f,s.n[k].width),min((y+h)/f,s.n[k].height))))
    def em(s,t):
        a,z=s._cx(t),s._cx(t+.55/FPS); mv=max(abs(a[0]-z[0]),abs(a[1]-z[1]),abs(a[2]-z[2]))*W/a[2]
        n=1 if mv<5 else min(18,2+int(mv/7))
        if n==1: return s._d(a)
        ac=np.zeros((H,W,3),np.uint16)
        for i in range(n): ac+=s._d(s._cx(t+.55/FPS*i/(n-1)))
        return (ac//n).astype(np.uint8)
    def fecha(s): pass

def varre(fa,fb,p,v,dr):
    """empurra com desfoque de movimento. p 0..1, v em px"""
    eixo=0 if dr in'ud' else 1; N=H if eixo==0 else W
    par=(fa,fb) if dr in'ul' else (fb,fa)
    st=np.concatenate(par,axis=eixo); off=p*N if dr in'ul' else (1-p)*N
    L=max(1,int(v)); o=int(cl(off-L/2,0,N-1)); L=min(L,2*N-(o+N))or 1
    if L<=2: return st[o:o+N] if eixo==0 else st[:,o:o+N]
    n=min(26,L); ac=None
    for i in range(n):
        k=o+int(i*L/n); q=(st[k:k+N] if eixo==0 else st[:,k:k+N]).astype(np.uint16); ac=q if ac is None else ac+q
    return (ac//n).astype(np.uint8)

_f={}
def fonte(n,t):
    k=(n,t)
    if k not in _f: _f[k]=ImageFont.truetype({'s':'fontes/DMSerifDisplay-Regular.ttf','n':'fontes/NunitoSans-800.ttf'}[n],t)
    return _f[k]

def mistura(f,cor,alfa,x,y):
    """cor tupla ou matriz rgb; alfa float HxW"""
    h,w=alfa.shape; x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    a=alfa[y0-y:y1-y,x0-x:x1-x,None]; r=f[y0:y1,x0:x1]
    c=np.array(cor,np.float32) if isinstance(cor,tuple) else cor[y0-y:y1-y,x0-x:x1-x].astype(np.float32)
    f[y0:y1,x0:x1]=(r*(1-a)+c*a).astype(np.uint8)

class Texto:
    """linhas: ['texto *destaque*'] ; palavras sobem de trás de uma máscara, no tempo da fala"""
    def __init__(s,t0,t1,linhas,y,tam=120,cor=CREME,dest=(255,205,96),fala=None,f='s',entre=1.04,x=None,sombra=.62,cx=.5,cs=(8,5,6)):
        s.cs=cs; s.t0,s.t1=t0,t1; F=fonte(f,tam); asc,desc=F.getmetrics(); lh=int((asc+desc)*entre*(.86 if f=='s' else .95)); s.p=[]
        tot=sum(len(l.replace('*','')) for l in linhas); c=0; mask=Image.new('L',(W,lh*len(linhas)+400),0); s.sy=y-200; esp=F.getlength(' ')
        for i,l in enumerate(linhas):
            ws=l.split(' '); lar=[F.getlength(w.replace('*','')) for w in ws]; T=sum(lar)+esp*(len(ws)-1)
            px=cx*W-T/2 if x is None else x
            if px<30 or px+T>W-30: print('AVISO largura',l,T,file=sys.stderr)
            for w,g in zip(ws,lar):
                tw=w.replace('*',''); pad=14; im=Image.new('L',(int(g)+2*pad+12,asc+desc+2*pad),0); ImageDraw.Draw(im).text((pad,pad),tw,font=F,fill=255)
                a=np.asarray(im,np.float32)/255; yy=y+i*lh
                mask.paste(255,(int(px)-pad,200+i*lh-pad),im)
                s.p.append((a,dest if '*' in w else cor,int(px)-pad,int(yy)-pad,t0+(fala or .35)*c/max(tot,1))); px+=g+esp; c+=len(tw)+1
        m=np.asarray(mask.filter(ImageFilter.GaussianBlur(46)),np.float32)/255; m2=np.asarray(mask.filter(ImageFilter.GaussianBlur(9)),np.float32)/255
        s.som=np.clip(m*1.5,0,1)*sombra; s.som=1-(1-s.som)*(1-np.clip(m2*1.3,0,1)*(.45 if sombra<.85 else .8))
        s.base=y+lh*len(linhas)
    def desenha(s,f,t):
        if t<s.t0-.05 or t>s.t1: return
        so=1-suave((t-(s.t1-.22))/.22); mistura(f,s.cs,s.som*sai((t-s.t0)/.4)*so,0,s.sy)
        for a,c,x,y,t0 in s.p:
            u=(t-t0)/.36
            if u<=0: continue
            h=a.shape[0]; d=int((1-sai(u))*h*.9)-int((1-so)*h*.35)
            if d>0: q=a[:h-d]; mistura(f,c,q*cl(u*3)*so,x,y+d)
            else: mistura(f,c,a*so,x,y+d)

class Selo:
    """número grande dentro de círculo"""
    def __init__(s,t0,t1,txt,x,y,r=92,cor=(255,205,96),tinta=(30,12,14)):
        s.t0,s.t1,s.x,s.y=t0,t1,x,y; S=r*2+20; im=Image.new('RGBA',(S*2,S*2),(0,0,0,0)); d=ImageDraw.Draw(im)
        d.ellipse((20,20,S*2-20,S*2-20),fill=cor+(255,)); F=fonte('s',int(r*2.6)); bb=d.textbbox((0,0),txt,font=F)
        d.text((S-(bb[0]+bb[2])/2,S-(bb[1]+bb[3])/2),txt,font=F,fill=tinta+(255,)); s.im=im; s.r=r
    def desenha(s,f,t):
        if t<s.t0 or t>s.t1: return
        u=cl((t-s.t0)/getattr(s,'vel',.3)); k=1+2.2*(u-1)**3+1.2*(u-1)**2; k*=(1-suave((t-(s.t1-.16))/.16)*.9) if not hasattr(s,'vel') else 1.
        if hasattr(s,'vel'): k=max(k,.72)
        n=max(4,int(s.im.width/2*k)); q=np.asarray(s.im.resize((n,n),Image.LANCZOS)); mistura(f,q[...,:3],q[...,3].astype(np.float32)/255*cl(k),int(s.x-n/2),int(s.y-n/2))

class Pino:
    """marca presa a um ponto da foto: anel que se desenha em volta do detalhe e/ou número; acompanha a câmera"""
    def __init__(s,t0,t1,foto,x,y,raio=0,txt=None,dx=0,dy=0,r=44,cor=(214,22,34)):
        s.t0,s.t1,s.f,s.x,s.y,s.raio,s.dx,s.dy,s.cor=t0,t1,foto,x,y,raio,dx,dy,cor; s.sel=Selo(t0+(.12 if raio else 0),t1,txt,0,0,r=r) if txt else None
    def desenha(s,f,t):
        if t<s.t0 or t>s.t1: return
        x0,y0,w,h=s.f._cx(t); k=W/w; px,py=(s.x*s.f.W-x0)*k,(s.y*s.f.H-y0)*k
        if s.raio:
            R=s.raio*s.f.W*k; n=int(2*R+40); u=sai((t-s.t0)/getattr(s,'vel',.45)); so=1-suave((t-(s.t1-.16))/.16) if not hasattr(s,'vel') else 1.; im=Image.new('L',(n*2,n*2),0)
            ImageDraw.Draw(im).arc((40,40,n*2-40,n*2-40),-110,-110+360*u,fill=255,width=22); a=np.asarray(im.resize((n,n),Image.LANCZOS),np.float32)/255*so; mistura(f,s.cor,a,int(px-n/2),int(py-n/2))
        if s.sel: s.sel.x,s.sel.y=px+s.dx,py+s.dy; s.sel.desenha(f,t)

class Fecho:
    """assinatura: logo, chamada e contato, com a peça ainda visível"""
    def __init__(s,t0,titulo=('Chama no','*WhatsApp*'),y=1080,fala=1.0,tam=150,tv=None,logo=True,loja=('Toque no link abaixo','loja Contas de Ijexá no TikTok Shop')):
        if LOJA: y-=130
        l1,l2=loja if LOJA else ('WhatsApp (46) 92000-2084','contasdeijexa.com.br')
        s.t0=t0; s.lg=logo; s.y=y; s.tx=Texto(tv or t0+.1,1e9,list(titulo),y,tam,fala=fala)
        g=np.linspace(0,1,H-(y-170))[:,None]; s.g=np.repeat(np.clip(g*3.4,0,1)**1.3*.93,W,1).astype(np.float32); s.gy=y-170
        F=fonte('n',62 if LOJA else 56); F2=fonte('n',44); w,h=(760 if LOJA else 860),122; im=Image.new('RGBA',(w*2,h*2),(0,0,0,0)); ImageDraw.Draw(im).rounded_rectangle((0,0,w*2-1,h*2-1),h,fill=(255,205,96,255)); im=im.resize((w,h),Image.LANCZOS)
        d=ImageDraw.Draw(im); d.text((w/2,h/2-3),l1,font=F,fill=(36,14,12,255),anchor='mm'); s.pil=np.asarray(im)
        im=Image.new('RGBA',(W,70),(0,0,0,0)); d=ImageDraw.Draw(im); d.text((W/2,35),l2,font=F2,fill=CREME+(255,),anchor='mm'); s.site=np.asarray(im)
        im=Image.new('L',(360,200),0); ImageDraw.Draw(im).line([(50,50),(180,150),(310,50)],fill=255,width=36,joint='curve'); s.seta=np.asarray(im.resize((90,50),Image.LANCZOS),np.float32)/255
        s.logo=Image.open('marca/logo.png').convert('RGBA'); bb=s.logo.getbbox(); s.logo=s.logo.crop(bb).resize((210,int(210*(bb[3]-bb[1])/(bb[2]-bb[0]))),Image.LANCZOS); mk=Image.new('L',(840,s.logo.height*4),0); ImageDraw.Draw(mk).ellipse((14,14,825,s.logo.height*4-15),fill=255); s.logo.putalpha(mk.resize(s.logo.size,Image.LANCZOS))
    def desenha(s,f,t):
        if t<s.t0: return
        u=t-s.t0; mistura(f,(14,6,8),s.g*suave(u/.5),0,s.gy); s.tx.desenha(f,t); yb=s.tx.base+34
        l=np.asarray(s.logo); a=sai((u-.05)/.45)*s.lg; mistura(f,l[...,:3],l[...,3].astype(np.float32)/255*a,(W-210)//2,int(s.y-l.shape[0]-10+30*(1-a)))
        for im,dt,y,x in((s.pil,.55,yb,(W-s.pil.shape[1])//2),(s.site,.8,yb+142,0)):
            a=sai((u-dt)/.4); mistura(f,im[...,:3],im[...,3].astype(np.float32)/255*a,x,int(y+40*(1-a)))
        if LOJA:
            a=sai((u-1.0)/.4); mistura(f,(255,205,96),s.seta*a,(W-s.seta.shape[1])//2,int(yb+242+12*np.sin(2*np.pi*u/.81826)))

_x=np.arange(256)/255.; _lut=np.clip((_x+.055*np.sin(2*np.pi*(_x-.5))*1.0*(_x*(1-_x)*4))*255,0,255).astype(np.uint8)
def grade(f): return _lut[f]

class Video:
    def __init__(s,nome,dur,cenas,camadas,batidas=()):
        """cenas: [(t_inicio, objeto, transicao)] transicao: corte|u|d|l|r|funcao"""
        s.nome,s.dur,s.c,s.cam,s.bat=nome,dur,cenas,camadas,batidas
    def quadro(s,t):
        i=max(k for k,c in enumerate(s.c) if c[0]<=t+1e-6); A,Z=.13,.19
        f=None
        for j in(i,i+1):
            if 0<j<len(s.c) and s.c[j][2] in('u','d','l','r'):
                T=s.c[j][0]
                if T-A<=t<T+Z:
                    p=lambda q:suave((q-(T-A))/(A+Z)); N=H if s.c[j][2] in'ud' else W
                    f=varre(s.c[j-1][1].em(t),s.c[j][1].em(t),p(t),abs(p(t+.7/FPS)-p(t))*N,s.c[j][2])
        if f is None: f=s.c[i][1].em(t)
        k=max([0]+[.05*np.exp(-(t-x)/.11) for x in s.bat if x<=t<x+.6])
        if k>.003:
            w,h=W/(1+k),H/(1+k); f=np.asarray(Image.fromarray(f).resize((W,H),Image.BICUBIC,box=((W-w)/2,(H-h)/2,(W+w)/2,(H+h)/2)))
        f=grade(f).copy()
        for c in s.cam: c.desenha(f,t)
        return f
    def render(s,saida,passo=1,so=None):
        import platform
        if platform.node().startswith('vps-'): sys.exit('Render bloqueado no servidor: deixa todos lentos. Use o PC desktop (modelo: cristais-10mm-2412/projeto/rende-no-desktop.sh).')
        n=int(round(s.dur*FPS)); e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','18','-maxrate','5300k','-bufsize','9000k','-threads','3','-x264-params','rc-lookahead=20','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',saida],stdin=subprocess.PIPE)
        for i in range(n):
            t=i/FPS; e.stdin.write(s.quadro(t).tobytes())
            for a,c in zip(s.c,s.c[1:]):
                if c[0]+.6<t<c[0]+.7: a[1].fecha()
        e.stdin.close()
        if e.wait()!=0: raise RuntimeError('gravação interrompida: '+saida)
        [c[1].fecha() for c in s.c]
    def folha(s,saida,n=16,col=8,ts=None):
        """prova rápida: quadros espalhados, sem codificar vídeo"""
        S=Image.new('RGB',(col*270,((n+col-1)//col)*480)); 
        for k in range(n):
            t=round((k+.5)*s.dur/n*FPS)/FPS if k else 0; t=ts[k] if ts else t; S.paste(Image.fromarray(s.quadro(t)).resize((270,480),Image.LANCZOS),((k%col)*270,(k//col)*480))
        S.save(saida,quality=88)

def seg(arq,a,z,pts,quadro=None,esc=1.0,tapa=None):
    """trecho a..z (s do vídeo) mostrando a fonte pts: (ini,fim) ou lista [(fracao,fonte)...]; sobra nas pontas para as transições"""
    if not isinstance(pts,list): pts=[(0,pts[0]),(1,pts[1])]
    m=[(a+f*(z-a),s) for f,s in pts]
    v=lambda p,q:(q[1]-p[1])/(q[0]-p[0])
    i=max(0,m[0][1]-v(m[0],m[1])*.15); m=[(a-.15,i)]+m+[(z+.22,m[-1][1]+v(m[-2],m[-1])*.22)]
    return Clipe(arq,m,quadro,esc,tapa)

class Grade:
    """6 peças vivas, 3x2, faixa no meio para a pergunta"""
    TH=780; FUNDO=(34,12,16)
    def __init__(s,fontes,a,z):
        # fontes: [(arq,ini,cx)]
        s.c=[Clipe(f,[(a-.15,i),(z+.6,i+(z-a)+.75)],esc=.5) for f,i,_ in fontes]; s.cx=[c for *_,c in fontes]; s.a=a
    def ret(s,i): return (i%3)*360,(0 if i<3 else H-s.TH),360,s.TH
    def em(s,t):
        f=np.empty((H,W,3),np.uint8); f[:]=s.FUNDO
        for i,c in enumerate(s.c):
            q=c.em(t); cw=q.shape[0]*360/s.TH; x=cl(s.cx[i]*q.shape[1]-cw/2,0,q.shape[1]-cw); X,Y,w,h=s.ret(i)
            p=np.asarray(Image.fromarray(q).resize((w,h),Image.BICUBIC,box=(x,0,x+cw,q.shape[0])))
            f[Y:Y+h,X:X+w]=p
            if X: f[Y:Y+h,X-3:X+3]=s.FUNDO
        return f
    def fecha(s): [c.fecha() for c in s.c]

class Expande:
    """o quadrinho i cresce até ocupar a tela"""
    def __init__(s,grade,clipe,i,T,dur=.46): s.g,s.c,s.i,s.T,s.d=grade,clipe,i,T,dur
    def em(s,t):
        u=suave((t-s.T)/s.d); q=s.c.em(t)
        if u>=1: return q
        f=(s.g.em(t)*(1-.75*u)).astype(np.uint8); X,Y,w,h=s.g.ret(s.i)
        x,y,ww,hh=X*(1-u),Y*(1-u),w+(W-w)*u,h+(H-h)*u; x0,y0,x1,y1=int(x),int(y),int(np.ceil(x+ww)),int(np.ceil(y+hh)); x1=min(x1,W); y1=min(y1,H)
        r=(x1-x0)/(y1-y0); cw=min(W,H*r); cx=cl(s.g.cx[s.i]*W-cw/2,0,W-cw)*(1-u)+(W-cw)/2*u
        f[y0:y1,x0:x1]=np.asarray(Image.fromarray(q).resize((x1-x0,y1-y0),Image.BICUBIC,box=(cx,0,cx+cw,H))); return f
    def fecha(s): s.c.fecha(); s.g.fecha()


class Percurso(Foto):
    """uma tomada só: a câmera segue o fio sem parar em cada ponto. pts: [(t,cx,cy,largura)]"""
    def __init__(s,arq,pts):
        super().__init__(arq,pts); from scipy.interpolate import PchipInterpolator as P
        T=[p[0] for p in pts]; s.ts=np.arange(T[0],T[-1]+.01,.01); v=np.array([p[1:] for p in pts],float); v[:,2]=np.log(v[:,2]); s.v=P(T,v)(np.clip(s.ts,T[0],T[-1]))
        from scipy.ndimage import gaussian_filter1d as g; s.v=g(s.v,7,axis=0,mode='nearest')
    def _cx(s,t):
        cx,cy,w=[float(np.interp(t,s.ts,s.v[:,i])) for i in range(3)]; w=min(float(np.exp(w))*s.W,s.W,s.H*W/H); h=w*H/W
        return cl(cx*s.W-w/2,0,s.W-w),cl(cy*s.H-h/2,0,s.H-h),w,h

class Brilho:
    """reflexo de luz que passa pelas contas (só onde há cor viva), preso à foto. passes: [(t0,t1)]"""
    def __init__(s,foto,passes,forca=.55):
        s.f,s.p,s.k=foto,passes,forca; a=np.asarray(foto.n[1],np.int16); mx,mn=a.max(2),a.min(2)
        s.m=Image.fromarray((((mx-mn>95)&(mx>120))*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))
    def desenha(s,f,t):
        for a,z in s.p:
            if a<=t<=z:
                x,y,w,h=s.f._cx(t); m=np.asarray(s.m.resize((W//2,H//2),Image.BILINEAR,box=(x/2,y/2,min((x+w)/2,s.m.width),min((y+h)/2,s.m.height))),np.float32)/255
                yy,xx=np.mgrid[0:H//2,0:W//2]; d=yy*2+xx*.7; c=-300+(H+1350)*(t-a)/(z-a); g=m*np.exp(-((d-c)/150.)**2)*s.k
                g=np.asarray(Image.fromarray(g).resize((W,H),Image.BILINEAR))[...,None]; f[:]=(f+(255-f)*g*np.array([1,.93,.8],np.float32)).astype(np.uint8)

class Aviso:
    """aviso pequeno e fixo, legível em fundo claro ou escuro"""
    def __init__(s,linhas,x=32,y=112,tam=30):
        F=fonte('n',tam); w=int(max(F.getlength(l) for l in linhas))+40; h=(tam+4)*len(linhas)+22; im=Image.new('RGBA',(w*2,h*2),(0,0,0,0)); ImageDraw.Draw(im).rounded_rectangle((0,0,w*2-1,h*2-1),44,fill=(30,12,14,205)); im=im.resize((w,h),Image.LANCZOS)
        for i,l in enumerate(linhas): ImageDraw.Draw(im).text((w/2,11+(tam+4)*(i+.5)-1),l,font=F,fill=CREME+(255,),anchor='mm')
        s.im=np.asarray(im); s.x,s.y=x,y
    def desenha(s,f,t): mistura(f,s.im[...,:3],s.im[...,3].astype(np.float32)/255,s.x,s.y)
