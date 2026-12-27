"""Som da versão 4: samba de cabula a 120 bpm do começo ao fim, com subida, parada antes da foto e 4 impactos graves. python3 som.py loja|whats -> provas/<v>.wav e legendas"""
import sys,json,os,re,subprocess,numpy as np,scipy.signal as sig
from scipy.io import wavfile
sys.path.insert(0,'toques'); import toques
from voz import limita
SR=48000; v=sys.argv[1]; T=json.load(open(f'site/tempo-{v}.json')); c=T['c']; dur=T['dur']; N=int(dur*SR); rnd=np.random.default_rng(7); q=np.arange(N)/SR
def ler(a,vel=1.): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',a,'-ac','1','-af',f'aresample={SR},asetrate={int(SR*vel)},aresample={SR}','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
def mede(p):
    e=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1])
A=lambda k:c[k]['a']; B=lambda k:c[k]['b']
# voz: cada fala no seu tempo
x=ler(f"audio/voz/{T['leitura']}.wav"); x=sig.sosfiltfilt(sig.butter(2,65/(SR/2),'high',output='sos'),x); e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same')); x*=.13/np.sqrt(np.mean(x[e>.12*e.max()]**2)); e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same'))
voz=np.zeros(N); trechos=[]
for a0,b0,t in T['voz']:
    pre,pos=.05,.14; qq=x[int(a0*SR):int(b0*SR)]; w=e[int(a0*SR):int(b0*SR)]>.12*e.max(); g=float(np.clip((.13/np.sqrt(np.mean(qq[w]**2)))**.6,.85,1.4)) if w.any() else 1.
    y=g*x[int(max(0,a0-pre)*SR):int((b0+pos)*SR)].copy(); n=int(.025*SR); m=int(.10*SR); y[:n]*=np.linspace(0,1,n); y[-m:]*=np.cos(np.linspace(0,np.pi/2,m)); s=int(max(0,t-pre)*SR); voz[s:s+len(y)]+=y[:N-s]; trechos.append((t,t+b0-a0))
# efeitos
fx=np.zeros((N+SR*4,2)); G={}
def som(n,vel=1.):
    k=(n,round(vel,3))
    if k not in G: y=ler(f'sons/{n}.wav',vel); r=np.sqrt(np.convolve(y**2,np.ones(2400)/2400,'same')).max(); G[k]=y/r*.115
    return G[k]
def poe(n,t,g=1.,vel=1.,pan=0.,rev=False):
    y=som(n,vel); y=y[::-1] if rev else y; i=int(max(0,t-(len(y)/SR if rev else 0))*SR); th=(pan+1)*np.pi/4; fx[i:i+len(y)]+=np.outer(y,[np.cos(th),np.sin(th)])*g*1.41
conta=lambda t,g,pan=0.: poe(f'conta-{rnd.integers(1,5)}',t,g,float(rnd.choice([.95,1.,1.05])),pan)
def corre(t0,d,n,g0,g1,jit=.0):
    for i in range(n): u=i/(n-1); conta(t0+u*d+rnd.uniform(-jit,jit),g0+(g1-g0)*u,.5*np.sin(u*9))
def grave(t,g=1.):   # impacto grave: seno que desce de 90 a 38 Hz, com um estalo no ataque
    n=int(1.3*SR); tt=np.arange(n)/SR; f=38+52*np.exp(-tt*9); y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*3.4); k=int(.03*SR); y[:k]+=rnd.standard_normal(k)*np.exp(-np.arange(k)/(.006*SR))*.5; i=int(t*SR); fx[i:i+n]+=np.outer(y,[1,1])*.34*g
def subida(t,d=.6,g=1.):   # sopro que cresce até o tempo t
    n=int(d*SR); y=rnd.standard_normal(n); tt=np.arange(n)/n; z=np.zeros(n); B_=256
    for j in range(0,n,B_): u=j/n; sos=sig.butter(2,[(600+5200*u*u)/(SR/2),(1500+9000*u*u)/(SR/2)],'band',output='sos'); z[j:j+B_]=sig.sosfilt(sos,y[max(0,j-2048):j+B_])[-len(y[j:j+B_]):]
    z*=tt**2.2; z/=abs(z).max(); f=int(.012*SR); z[-f:]*=np.linspace(1,0,f); i=int((t-d)*SR); fx[i:i+n]+=np.outer(z,[1,1])*.085*g
# abertura: contas chegando cada vez mais depressa, firma encaixa, meia batida de silêncio, impacto
for d_ in range(29,-1,-1): conta(.12+1.33*((29-d_)/29)**.6-.05,.42+.4*(29-d_)/29,.5*np.sin(d_))
poe('firma-2',1.48,1.2); grave(2.0,.85); poe('cristal-2',2.0,.6); corre(1.62,.42,20,.3,.6,.006)
for k in range(5): corre(3.95+k*.5,.36,8,.34,.56); poe(f'cristal-{k%3+1}',4.0+k*.5,.5,[1,1.06,.95,1.03,1.1][k])
corre(6.45,.9,26,.36,.66,.008); poe('cristal-3',7.0,.75,1.08)
poe('punhado',8.5,.8); corre(8.78,.34,24,.4,.7,.006); poe('cristal-3',9.12,.6)
subida(10.0,.55); grave(10.0,1.); 
for k,t in enumerate([10.3,11,12,13]): poe(f'cristal-{[2,1,3,2][k]}',t,.9,[.94,1.06,1.12,1.][k])
corre(13.7,.45,10,.3,.5)
for k,t in enumerate([14.5,15.5]): poe(f'firma-{k+1}',t-.02,.95,[1.05,1.1][k])
for k in range(5): poe(f'firma-{k%2+1}',16.5+k*.25-.02,.6 if k<4 else 1.,[1.12,1.04,1.16,1.08,1.][k],[-.3,.3][k%2] if k<4 else 0)
subida(18.0,.45,.9); grave(18.0,.55)
for k,t in enumerate([18.5,19.5]): poe(f'firma-{k+1}',t-.02,1.,[1.04,.96][k])
for k in range(5): poe(f'firma-{k%2+1}',20.5+k*.25-.02,.66 if k<4 else 1.1,[1.1,1.02,1.14,.96,1.][k],[-.3,.3][k%2] if k<4 else 0)
subida(22.0,.6); grave(22.0,1.)
for k,t in enumerate([22.5,23.5,24.5]): poe('pingente-1',t-.03,.85,[.9,1.05,1.12][k],[-.2,.2,-.2][k])
for k in range(4): poe('pingente-1',25.5+k*.25-.03,.5,[1.06,1.16,.96,1.22][k],[-.3,.3][k%2])
poe('pingente-1',26.47,1.,1.); poe('pingente-1',26.97,.8,1.12,-.4); poe('pingente-1',27.47,.8,.94,.4)
grave(28.0,.5)
for t in (28.5,29.0,29.5): corre(t-.08,.30,9,.42,.62)
corre(30.46,.6,30,.4,.7,.01); poe('firma-2',30.52,.8)
poe('punhado',33.0,.9); corre(33.2,.5,34,.3,.6,.006); poe('pingente-1',33.5,.6); subida(34.0,.75,1.2); grave(34.0,1.15); poe('guia-pronta',34.0,.9); poe('cristal-2',37.0,.6); grave(40.0,.45)
for i in range(4): conta(40.1+i*.125,.5,.4*(i%2*2-1))
poe('cristal-1',A('11b')-.05,.6)
fx=fx[:N]
# toque: samba de cabula contínuo a 120 bpm; só o volume muda. Para em 33 s e volta no impacto de 34 s
m=toques.toca('cabula',dur+.2,24,dict(frase=1.,segundo=.34,agogo=.15,caxixi=.10,palma=.20),True,entra=dict(segundo=2,agogo=2,palma=22),pulso=.125)[:N]; m=m/np.sqrt(np.mean(m**2))*.070
P=[(0,.50),(1.5,.50),(1.52,0),(1.99,0),(2.0,.62),(10.0,.66),(10.01,.86),(22.0,.90),(22.01,1.12),(32.98,1.16),(33.0,0),(33.99,0),(34.0,.95),(40.0,.95),(40.01,1.1),(dur-.62,1.1),(dur-.6,0)]
m*=np.interp(q,[a for a,_ in P],[b for _,b in P])[:,None]
K=toques.kit(); h=K['TUM'][0]; h=h/abs(h).max(); i=int((dur-.6)*SR); tb=np.zeros((N+SR,2)); tb[i:i+len(h)]+=np.outer(h,[1,1])[:N+SR-i]*.42; tb=tb[:N]; f=int(.35*SR); tb[-f:]*=np.cos(np.linspace(0,np.pi/2,f))[:,None]; m+=tb
# abre espaço para a voz
en=np.abs(voz); kk=48; al,rl=np.exp(-1/(SR*.012)),np.exp(-1/(SR*.13)); ed=en[:N//kk*kk].reshape(-1,kk).max(1); g=np.zeros(len(ed)); y=0
for i,z in enumerate(ed): y=z+(y-z)*((al if z>y else rl)**kk); g[i]=y
gi=np.clip(np.interp(np.arange(N),np.arange(len(g))*kk,g)/.13,0,1)[:,None]; cama=fx*(1-.30*gi)+m*(1-.52*gi); mix=cama+voz[:,None]; Z=1.; p=f'provas/{v}.wav'
for _ in range(6):
    y=limita(mix*Z,.76); wavfile.write(p,SR,(y*32767).astype(np.int16)); L,pk=mede(p)
    if abs(L+14)<.2: break
    Z*=10**((-14-L)/20)
db=lambda z:20*np.log10(np.sqrt(np.mean(z**2))+1e-9); rel=[]
for t0,t1 in trechos: s=slice(int(t0*SR),int(t1*SR)); w=en[s]>.03; rel.append(f'{t0:.0f}s:{db(voz[s][w])-db(cama[s].mean(1)[w]):.0f}')
sec=' '.join(f'{a}-{z}s:{db(y[int(a*SR):int(z*SR)]):.0f}' for a,z in((0,2),(2,10),(10,22),(22,33),(33,34),(34,40),(40,46)))
print(v,dur,'s',L,'LUFS pico',pk,'| voz acima do resto, dB:',' '.join(rel),'| nível por parte, dB:',sec)
D=json.load(open('audio/falas.json')); FR=D['falas']+[D[v]]; M=[]
for i,f in enumerate(FR):
    for j,s in enumerate(f): k=f'{i+1}{"abcd"[j]}'; M.append([A(k),B(k)+.25,s])
for i in range(len(M)-1): M[i][1]=min(M[i][1],M[i+1][0])
h=lambda t,s:f'{int(t//3600):02}:{int(t//60)%60:02}:{int(t)%60:02}{s}{int(round(t%1*1000))%1000:03}'; o=f"../entrega-v4/legendas/personalize-{'tiktok-shop' if v=='loja' else 'whatsapp'}"; os.makedirs('../entrega-v4/legendas',exist_ok=True)
open(o+'.srt','w').write('\n'.join(f'{i+1}\n{h(a,",")} --> {h(z,",")}\n{s}\n' for i,(a,z,s) in enumerate(M))); open(o+'.vtt','w').write('WEBVTT\n\n'+'\n'.join(f'{h(a,".")} --> {h(z,".")}\n{s}\n' for a,z,s in M))
