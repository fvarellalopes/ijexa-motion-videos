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
x=ler(T['arq']); x=sig.sosfiltfilt(sig.butter(2,65/(SR/2),'high',output='sos'),x); e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same')); x*=.13/np.sqrt(np.mean(x[e>.12*e.max()]**2)); e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same'))
voz=np.zeros(N); trechos=[]
for iv,(a0,b0,t) in enumerate(T['voz']):
    pre=min(.10,a0-T['voz'][iv-1][1]-.05) if iv else min(.10,a0); pos=min(.32,T['voz'][iv+1][0]-b0-.05) if iv+1<len(T['voz']) else .32;   # cada fala leva junto o respiro antes e o fim da última sílaba, sem pegar a fala vizinha
    qq=x[int(a0*SR):int(b0*SR)]; w=e[int(a0*SR):int(b0*SR)]>.12*e.max(); g=float(np.clip((.13/np.sqrt(np.mean(qq[w]**2)))**.6,.85,1.4)) if w.any() else 1.
    y=g*x[int(max(0,a0-pre)*SR):int((b0+pos)*SR)].copy(); n=int(.025*SR); m=int(min(.16,pos)*SR); y[:n]*=np.linspace(0,1,n); y[-m:]*=np.cos(np.linspace(0,np.pi/2,m)); s=int(max(0,t-pre)*SR); voz[s:s+len(y)]+=y[:N-s]; trechos.append((t,t+b0-a0))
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
# abertura calma (0 a 8 s): nota grave contínua, um toque grave em 0, 2,5 e 5 s, contas cada vez mais perto; sem percussão
def nota(t0,t1,g=1.):
    n=int((t1-t0)*SR); tt=np.arange(n)/SR; y=(np.sin(2*np.pi*55*tt)+.5*np.sin(2*np.pi*82.5*tt+.3)+.22*np.sin(2*np.pi*110*tt)*(1+.3*np.sin(2*np.pi*.35*tt)))*.5; e=np.clip(tt/1.2,0,1)*np.clip((t1-t0-tt)/.5,0,1); i=int(t0*SR); fx[i:i+n]+=np.outer(y*e,[1,1])*.045*g
K=toques.kit(); tum=K['TUM'][0]/abs(K['TUM'][0]).max()
def toque(t,g=1.): i=int(t*SR); fx[i:i+len(tum)]+=np.outer(tum,[1,1])*.20*g
nota(0,7.2,1.); [toque(t,g) for t,g in((0.02,.8),(2.5,.9),(5.0,1.))]
for t in np.linspace(.3,2.4,6): conta(t+rnd.uniform(-.1,.1),.22,rnd.uniform(-.6,.6))
for u in np.linspace(0,1,34): conta(2.6+2.3*u**.62,.25+.4*u,.5*np.sin(u*11))
poe('firma-2',5.52,1.2); poe('cristal-2',5.6,.7,.9); subida(8.0,.8,1.1); grave(8.0,1.); poe('cristal-2',8.0,.6)
# os oito nomes: um som de vidro diferente em cada troca
for k in range(8): t=10+k; corre(t-.02,.26,8,.3,.5); poe(f'cristal-{k%3+1}',t+.04,.75,[1,1.06,.94,1.12,.9,1.03,1.09,.97][k])
subida(19.0,.5); grave(19.0,1.)
for k in range(4): corre(18.95+k*.5,.34,8,.34,.56); poe(f'cristal-{k%3+1}',19.02+k*.5,.5,[1,1.06,.95,1.03][k])
for k,t in enumerate([21.0,21.65,22.3]): poe(f'cristal-{[2,1,3][k]}',t,.85,[.94,1.06,1.12][k])
corre(22.75,.4,9,.3,.5)
for k,t in enumerate([23.4,24.0]): poe(f'firma-{k+1}',t-.02,.95,[1.05,1.1][k])
for k,t in enumerate([24.5,24.65,24.8,24.95]): poe(f'firma-{k%2+1}',t-.02,.55 if k<3 else .95,[1.12,1.04,1.16,1.][k],[-.3,.3][k%2] if k<3 else 0)
for k,t in enumerate([25.4,26.0]): poe(f'firma-{k+1}',t-.02,1.,[1.04,.96][k])
for k,t in enumerate([26.5,26.65,26.8,26.95]): poe(f'firma-{k%2+1}',t-.02,.6 if k<3 else 1.05,[1.1,1.02,1.14,1.][k],[-.3,.3][k%2] if k<3 else 0)
grave(27.0,.55)
for k,t in enumerate([27.5,28.2,28.9]): poe('pingente-1',t-.03,.85,[.9,1.05,1.12][k],[-.2,.2,-.2][k])
for k,t in enumerate([29.6,29.8,30.0]): poe('pingente-1',t-.03,.5,[1.06,1.16,.96][k],[-.3,.3][k%2])
poe('pingente-1',30.17,1.,1.); poe('pingente-1',30.47,.8,1.12,-.4); poe('pingente-1',30.77,.8,.94,.4)
grave(31.0,.5)
for t in (31.5,32.0,32.5): corre(t-.08,.30,9,.42,.62)
corre(32.96,.6,30,.4,.7,.01); poe('firma-2',33.02,.8)
poe('cristal-1',34.08,.45,.9); subida(35.0,.7,1.2); grave(35.0,1.15); poe('guia-pronta',35.0,.9)
for t in (36.6,38.2): grave(t,.4); poe('cristal-2',t,.5)
grave(40.0,.6); nota(40.0,44.5,.9); poe('cristal-3',40.05,.5,.9); grave(44.5,.8)
for i in range(4): conta(44.6+i*.125,.5,.4*(i%2*2-1))
poe('cristal-1',47.98,.6)
fx=fx[:N]
# toque: samba de cabula contínuo a 120 bpm; começa no impacto de 8 s, para de 34 a 35 s e fica baixo com as mãos (40 a 43 s)
m=toques.toca('cabula',dur+.2,24,dict(frase=1.,segundo=.34,agogo=.15,caxixi=.10,palma=.20),True,entra=dict(segundo=8,agogo=8,palma=19),pulso=.125)[:N]; m=m/np.sqrt(np.mean(m**2))*.070
P=[(0,0),(7.99,0),(8.0,.66),(10.0,.70),(19.0,.80),(19.01,.95),(31.0,.98),(31.01,1.1),(33.98,1.15),(34.0,0),(34.99,0),(35.0,.98),(39.98,.98),(40.0,.42),(44.48,.42),(44.5,1.1),(dur-.62,1.1),(dur-.6,0)]
m*=np.interp(q,[a for a,_ in P],[b for _,b in P])[:,None]
h=tum; i=int((dur-.6)*SR); tb=np.zeros((N+SR,2)); tb[i:i+len(h)]+=np.outer(h,[1,1])[:N+SR-i]*.42; tb=tb[:N]; f=int(.35*SR); tb[-f:]*=np.cos(np.linspace(0,np.pi/2,f))[:,None]; m+=tb
# abre espaço para a voz
en=np.abs(voz); kk=48; al,rl=np.exp(-1/(SR*.012)),np.exp(-1/(SR*.13)); ed=en[:N//kk*kk].reshape(-1,kk).max(1); g=np.zeros(len(ed)); y=0
for i,z in enumerate(ed): y=z+(y-z)*((al if z>y else rl)**kk); g[i]=y
gi=np.clip(np.interp(np.arange(N),np.arange(len(g))*kk,g)/.13,0,1)[:,None]; cama=fx*(1-.40*gi)+m*(1-.62*gi); mix=cama+voz[:,None]; Z=1.; p=f'provas/{v}.wav'
for _ in range(6):
    y=limita(mix*Z,.76); wavfile.write(p,SR,(y*32767).astype(np.int16)); L,pk=mede(p)
    if abs(L+14)<.2: break
    Z*=10**((-14-L)/20)
db=lambda z:20*np.log10(np.sqrt(np.mean(z**2))+1e-9); rel=[]
for t0,t1 in trechos: s=slice(int(t0*SR),int(t1*SR)); w=en[s]>.03; rel.append(f'{t0:.0f}s:{db(voz[s][w])-db(cama[s].mean(1)[w]):.0f}')
sec=' '.join(f'{a}-{z}s:{db(y[int(a*SR):int(z*SR)]):.0f}' for a,z in((0,8),(8,19),(19,31),(31,34),(34,35),(35,40),(40,44.5),(44.5,49)))
print(v,dur,'s',L,'LUFS pico',pk,'| voz acima do resto, dB:',' '.join(rel),'| nível por parte, dB:',sec)
D=json.load(open('audio/falas.json')); FR=D['falas']+[D[v]]; M=[]
for i,f in enumerate(FR):
    for j,s in enumerate(f): k=f'{i+1}{"abcd"[j]}'; M.append([A(k),B(k)+.25,s])
for i in range(len(M)-1): M[i][1]=min(M[i][1],M[i+1][0])
h=lambda t,s:f'{int(t//3600):02}:{int(t//60)%60:02}:{int(t)%60:02}{s}{int(round(t%1*1000))%1000:03}'; o=f"../entrega-v5/legendas/conexao-{'tiktok-shop' if v=='loja' else 'whatsapp'}"; os.makedirs('../entrega-v5/legendas',exist_ok=True)
open(o+'.srt','w').write('\n'.join(f'{i+1}\n{h(a,",")} --> {h(z,",")}\n{s}\n' for i,(a,z,s) in enumerate(M))); open(o+'.vtt','w').write('WEBVTT\n\n'+'\n'.join(f'{h(a,".")} --> {h(z,".")}\n{s}\n' for a,z,s in M))
