# selo-1, selo-2 e aura. Tudo na mesma afinacao (raiz 252 Hz), que combina com o tambor grave da trilha forte (63 Hz)
import sys;sys.path.insert(0,sys.path[0])
from base import *
D=3.4;M=int(D*SR);t=np.arange(M)/SR;R=.963   # -65 cents: do dos sons gerados -> 252 Hz
def toma(src,ini,dur,v=1.,ch=2):
    "v<1 = mais grave e longo"
    x=le(src,ch);a=int(ini*SR);x=np.r_[x,np.zeros((SR*2,ch))][a:a+int((dur*v+.2)*SR)];q=1000;return resample_poly(x,q,round(v*q),axis=0)[:int(dur*SR)]
def poe(y,x,em,g):
    a=int(em*SR);n=min(len(x),len(y)-a);y[a:a+n]+=x[:n]*g
nz=lambda x:x/abs(x).max()
env=lambda pts,n=M:np.interp(np.arange(n)/SR,*zip(*pts))[:,None]
def liso(e):return uniform_filter1d(e,int(.06*SR),axis=0,mode='nearest')
def ataque(src,perto):
    x=le(src)[:,0];i=int((perto-.05)*SR);s=abs(x[i:i+int(.2*SR)]);return (i+np.argmax(s>.1*s.max()))/SR
def corrida(src,ini,dur,v,g):
    "contas: a luz anda da direita (entidade) para a esquerda (medium), ficando um pouco mais macia"
    x=filt(toma(src,ini,dur,v,1),700,'hp')[:,0];x=biq(x,5500,-7,'hs');x=x/abs(x).max();n=len(x);p=np.linspace(.82,.18,n)*pi/2
    e=np.interp(np.arange(n)/n,[0,.12,.75,1],[0,1,.8,0]);return np.c_[x*np.cos(p),x*np.sin(p)]*e[:,None]*g
def fim(y,nome,alvo):
    y=filt(y,38,'hp');n=int(.001*SR);y[:n]*=np.linspace(0,1,n)[:,None];y*=env([(0,1),(1.5,1),(2.6,.55),(D-.02,0),(D,0)])
    # nivel ponderado maximo em 400 ms, igual nos dois
    def K(z):
        a=filt(z,90,'hp',1);a=a+.55*filt(a,1800,'hp',1);return 10*np.log10(np.convolve((a**2).sum(1),np.ones(19200)/19200).max()+1e-20)
    for _ in range(4):y=limita(y*10**((alvo-K(y))/20),-3.8)
    print(nome,'K400 %.1f ataque %.1f ms; nivel por 0,2 s'%(K(y),1e3*np.argmax(abs(y).max(1)>.12*abs(y).max())/SR),[int(round(dB(y[int(i*.2*SR):int((i+1)*.2*SR)].std()))) for i in range(int(D*5))])
    salva(nome,y,y,['-b:a','128k'])
def aura3(ini,dur,v=R*1.012):return toma('bruto/aura3.wav',ini,dur,v)
alvo=-16
# --- selo-1: quente. couro + brilho largo de cristal, contas claras
y=np.zeros((M,2));a=ataque('bruto/couro.wav',2.454)
c=nz(toma('bruto/couro.wav',a-.003,1.3,1.034));poe(y,c,0,.62)                   # 122 -> 126 Hz (oitava da raiz)
a3=ataque('bruto/s3.wav',.484);s=filt(toma('bruto/s3.wav',a3-.003,3.,R),60,'hp');poe(y,nz(s),0,.42)
b=nz(toma('bruto/brilho.wav',.85,D,R));poe(y,b*liso(env([(0,.12),(.5,1),(1.2,.9),(3.4,1.1)])),0,.36)
h=nz(filt(aura3(8,D),180,'hp'));poe(y,h*liso(env([(0,0),(.08,.15),(.5,1),(1.2,.75),(2.2,.4),(3.4,.12)])),0,.26)
poe(y,corrida('bruto/contas.wav',.318,.93,.92,.16),0,0);poe(y,corrida('bruto/contas.wav',3.10,.92,.8,.17),.3,1)
fim(y,'selo-1',alvo)
# --- selo-2: mais luminoso e aberto. golpe mais fundo, acorde de vibrafone com arco
y=np.zeros((M,2));a=ataque('bruto/couro.wav',6.484)
c=nz(toma('bruto/couro.wav',a-.003,1.5,.775));poe(y,c,0,.66)                    # 122 -> 94 Hz (quinta grave)
c=nz(filt(toma('bruto/couro.wav',a-.003,1.,1.034),110,'hp'));poe(y,c,0,.3)
v=nz(toma('bruto/brilho2.wav',.28,D,.909));poe(y,v*liso(env([(0,.35),(.45,1),(1.0,.8),(2,.6),(3.4,.4)])),0,.36)
b=nz(toma('bruto/brilho.wav',.5,D,R));poe(y,b*liso(env([(0,.3),(.5,1),(3.4,1)])),0,.24)
q=filt(toma('bruto/s2.wav',.14,D,R),2600,'hp',4);poe(y,nz(q)*env([(0,0),(.12,0),(.35,1),(1.2,1),(3,.5),(3.4,.3)]),0,.15)
poe(y,corrida('bruto/contas.wav',5.366,.9,.86,.42),.3,1)
fim(y,'selo-2',alvo)
# --- aura: volta de 8 s, cristais sustentados
N=8*SR;F=2*SR
def anel(x,g):   # cada camada fecha no ponto em que o fim mais se parece com o comeco
    m=filt(x.mean(1,keepdims=True),1200,'lp')[::8,0];n=N//8;f=F//8;best=max(range(0,len(m)-n-f,3),key=lambda s:float(np.dot(m[s:s+f],m[s+n:s+n+f])/np.sqrt((m[s:s+f]**2).sum()*(m[s+n:s+n+f]**2).sum()+1e-12)))
    s=best*8;y=x[s:s+N].copy();h,q=x[s:s+F],x[s+N:s+N+F];r=float((h*q).sum()/np.sqrt((h**2).sum()*(q**2).sum()));k=np.linspace(0,1,F)[:,None];p,o=np.sin(k*pi/2),np.cos(k*pi/2)
    y[:F]=(h*p+q*o)/np.sqrt(1+2*p*o*max(r,-.5));print('  camada: inicio %.2f s, semelhanca %.2f'%(s/SR,r));return y/y.std()*g
def nivela(x,j=1.2):   # segura as ondas de volume lentas
    e=np.sqrt(uniform_filter1d((x**2).mean(1),int(j*SR),mode='nearest'));return x/np.maximum(e,e.mean()*.25)[:,None]
corpo=nivela(filt(aura3(1.5,28),1500,'lp'));quinta=filt(aura3(2,28),[215,275],'bp',3);quinta=nivela(resample_poly(quinta,2,3,axis=0))
ar=nivela(biq(filt(aura3(1.5,28),[2200,8500],'bp'),3400,-6,'pk',1.5));ar2=nivela(filt(toma('bruto/aura1.wav',4,28*.99,.8),[2200,7000],'bp'))
y=anel(corpo,1)+anel(quinta,.35)+anel(ar,.13)+anel(ar2,.05)
y*=10**((-30-lufs(np.tile(y,(2,1)),'/tmp/cx-a.wav'))/20)
print('aura LUFS %.1f; nivel por 0,5 s'%lufs(np.tile(y,(2,1)),'/tmp/cx-a.wav'),[round(float(dB(y[i*24000:(i+1)*24000].std())),1) for i in range(16)])
salva('aura',y,np.concatenate([y[-24000:],y,y[:24000]]),['-b:a','64k'])
