"""Som do filme: cada troca com o seu som, voz por cima, tambor leve só no fim. python3 som.py loja|whats -> provas/<v>.wav, legendas"""
import sys,json,os,re,subprocess,numpy as np,scipy.signal as sig
from scipy.io import wavfile
sys.path.insert(0,'toques'); import toques
from voz import limita
SR=48000; v=sys.argv[1]; T=json.load(open(f'site/tempo-{v}.json')); C=json.load(open('audio/voz/cortes.json'))[T['leitura']]; c=T['c']; dur=T['dur']; N=int(dur*SR); rnd=np.random.default_rng(5)
def ler(a,vel=1.): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',a,'-ac','1','-af',f'aresample={SR},asetrate={int(SR*vel)},aresample={SR}','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
def mede(p):
    e=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1])
A=lambda k:c[k]['a']; B=lambda k:c[k]['b']; W=T['pal']
# os mesmos tempos de src/filme.js
E=dict(heroSai=A('1a')+.5,hero=B('1a')-.28,fios=W['8b'][1],bra=A('8c')+.66,volta=A('9a')-.22,ff=A('9a')+(B('9a')-A('9a'))*.50,ffD=1.34,foto=A('9b')+.14,perto=A('10a')-.28,fim=A('11a')-.30,cad=A('7d')+.62,exu=A('7d')+1.0)
ents=[t+.06 for t in W['5b']]; firs=[t+.06 for t in W['6b']]; pins=[t+.06 for t in W['7b']]+[A('7d')+.14]; fila=lambda k,n:[A(k)+.10+j*.28 for j in range(n)]; entx=fila('5c',5); firx=fila('6c',5); pinx=fila('7c',4); seq=[B('4a')-.25,A('4b')+.40,A('4b')+1.18]
# voz
x=ler(f"audio/voz/{T['leitura']}.wav"); x=sig.sosfiltfilt(sig.butter(2,65/(SR/2),'high',output='sos'),x); e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same')); x*=.13/np.sqrt(np.mean(x[e>.12*e.max()]**2)); e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same'))
voz=np.zeros(N); trechos=[]; S_=T['voz']
for n_,(a0,b0,t) in enumerate(S_):   # trechos da leitura, com respiro entre as opções; emendas só nas pausas
    ja=n_ and abs(S_[n_-1][1]-a0)<.002; jb=n_+1<len(S_) and abs(S_[n_+1][0]-b0)<.002; pre=0 if ja else .06; pos=0 if jb else .16
    q=x[int(a0*SR):int(b0*SR)]; w=e[int(a0*SR):int(b0*SR)]>.12*e.max(); g=float(np.clip((.13/np.sqrt(np.mean(q[w]**2)))**.6,.85,1.4)) if w.any() else 1.; y=g*x[int(max(0,a0-pre)*SR):int((b0+pos)*SR)].copy(); n=int(.012*SR) if ja else int(.03*SR); m=int(.012*SR) if jb else int(.12*SR); y[:n]*=np.linspace(0,1,n); y[-m:]*=np.cos(np.linspace(0,np.pi/2,m)); s=int(max(0,t-pre)*SR); voz[s:s+len(y)]+=y[:N-s]; trechos.append((n_,t,t+b0-a0))
# efeitos: nível pela energia do ataque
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
conta(E['heroSai']+.03,1.); poe('cristal-2',E['hero']-.02,1.15)
for k,t in enumerate(W['2b'][1:]): corre(t-.08,.40,9,.34,.56); poe(f'cristal-{k%3+1}',t+.12,.62,[1,1.06,.95,1.03,1.][k])
corre(A('2c')-.02,.90,26,.36,.64,.008); poe('cristal-3',A('2c')+.88,.7,1.08)
for k,t in enumerate(W['3b']): corre(t-.05,.22,5,.4,.55); poe(f'cristal-{[2,1,3,2][k]}',t+.10,.85,[.94,1.06,1.12,1.][k])
for k,t in enumerate(seq): corre(t+.10,[.55,.55,.80][k],[18,18,28][k],.34,.60,.012)
poe('cristal-3',seq[2]+1.02,.75)
for k in range(3): conta(ents[0]-.60+k*.06,.55,.3*(k-1))
for k,t in enumerate(ents): poe(f'firma-{k%2+1}',t-.02,[.85,.8,.7,.8,1.05][k],[1.05,1.1,1.16,1.08,1.][k])
for k,t in enumerate(entx): poe(f'firma-{k%2+1}',t-.02,.62 if k<4 else 1.05,[1.12,1.04,1.16,1.08,1.][k],[-.3,.3][k%2] if k<4 else 0)
poe('cristal-1',entx[-1]+.03,.35)
for k,t in enumerate(firs[1:]): poe(f'firma-{k%2+1}',t-.02,.95,[1.04,.96,1.08][k])
for k,t in enumerate(firx): poe(f'firma-{k%2+1}',t-.02,.68 if k<4 else 1.15,[1.1,1.02,1.14,.96,1.][k],[-.3,.3][k%2] if k<4 else 0)
for k,t in enumerate(pinx): poe('pingente-1',t-.03,.52,[1.06,1.16,.96,1.22][k],[-.3,.3][k%2])
for k,t in enumerate(pins): poe('pingente-1',t-.03,.80 if k<5 else 1.0,[.9,.82,1.05,1.12,1.2,1.][k],[-.2,.2][k%2] if k<5 else 0)
poe('pingente-1',E['cad']-.03,.8,1.12,-.4); poe('pingente-1',E['exu']-.03,.8,.94,.4)
[corre(t-.08,.30,9,.42,.62) for t in (W['8b'][1],W['8b'][2],A('8c')-.02)]; corre(E['bra']-.04,.75,30,.4,.7,.01); poe('firma-2',E['bra']+.03,.7)
poe('punhado',E['volta']+.05,.55,1.,0,True)
r=lambda q:E['ff']+q*E['ffD']
corre(r(0),E['ffD']*.92,44,.34,.68,.008)
for q in(.34,.60,.88): poe('firma-1',r(q),.6)
for q,vel in((.36,.9),(.62,.84),(.90,1.),(.97,1.1)): poe('pingente-1',r(q),.6,vel)
poe('guia-pronta',r(1)-.55,.9); poe('cristal-2',E['foto']+.5,.5)
for i in range(8): conta(E['fim']+.5+i*.12,.5,.4*(i%2*2-1))
poe('cristal-1',A('11b')-.02,.55)
fx=fx[:N]
# cama calma (trilha do montador) e tambor leve do convite em diante
b=ler('sons/trilha-b-ambiente.wav')[:N]; b=np.r_[b,np.zeros(N-len(b))]; b*=.020/np.sqrt(np.mean(b**2)); q=np.arange(N)/SR; b*=np.clip(q/1.5,0,1)*np.clip((E['perto']+1.2-q)/1.5,0,1)
tb=np.zeros((N+SR,2)); d=dur-.55-E['perto']; y=toques.toca('cabula',d+.05,24,dict(caxixi=.12,agogo=.10,segundo=.35,palma=.18),True,pulso=.168)[:int(d*SR)]; y=y/np.sqrt(np.mean(y**2))*.058; f=int(.5*SR); y[:f]*=np.linspace(.2,1,f)[:,None]; y[-int(.02*SR):]*=np.linspace(1,0,int(.02*SR))[:,None]; i=int(E['perto']*SR); tb[i:i+len(y)]+=y
K=toques.kit(); h=K['TUM'][0]; h=h/abs(h).max(); i=int((dur-.55)*SR); tb[i:i+len(h)]+=np.outer(h,[1,1])[:N+SR-i]*.42; tb=tb[:N]; f=int(.35*SR); tb[-f:]*=np.cos(np.linspace(0,np.pi/2,f))[:,None]
# abre espaço para a voz
en=np.abs(voz); kk=48; al,rl=np.exp(-1/(SR*.012)),np.exp(-1/(SR*.13)); ed=en[:N//kk*kk].reshape(-1,kk).max(1); g=np.zeros(len(ed)); y=0
for i,z in enumerate(ed): y=z+(y-z)*((al if z>y else rl)**kk); g[i]=y
gi=np.clip(np.interp(np.arange(N),np.arange(len(g))*kk,g)/.13,0,1)[:,None]; cama=fx*(1-.36*gi)+(b[:,None]+tb)*(1-.5*gi); mix=cama+voz[:,None]; Z=1.; p=f'provas/{v}.wav'
for _ in range(6):
    y=limita(mix*Z,.72); wavfile.write(p,SR,(y*32767).astype(np.int16)); L,pk=mede(p)
    if abs(L+14)<.2: break
    Z*=10**((-14-L)/20)
db=lambda z:20*np.log10(np.sqrt(np.mean(z**2))+1e-9); rel=[]
for a,t0,t1 in trechos: s=slice(int(t0*SR),int(t1*SR)); w=en[s]>.03; rel.append(f'{t0:.0f}s:{db(voz[s][w])-db(cama[s].mean(1)[w]):.0f}')
print(v,dur,'s',L,'LUFS pico',pk,'| voz acima do resto, dB:',' '.join(rel))
D=json.load(open('audio/falas.json')); FR=D['falas']+[D[v]]; M=[]
for i,f in enumerate(FR):
    for j,s in enumerate(f): k=f'{i+1}{"abcd"[j]}'; M.append([A(k),B(k)+.25,s])
for i in range(len(M)-1): M[i][1]=min(M[i][1],M[i+1][0])
h=lambda t,s:f'{int(t//3600):02}:{int(t//60)%60:02}:{int(t)%60:02}{s}{int(round(t%1*1000))%1000:03}'; o=f"../entrega-v3/legendas/personalize-{'tiktok-shop' if v=='loja' else 'whatsapp'}"; os.makedirs('../entrega-v3/legendas',exist_ok=True)
open(o+'.srt','w').write('\n'.join(f'{i+1}\n{h(a,",")} --> {h(z,",")}\n{s}\n' for i,(a,z,s) in enumerate(M))); open(o+'.vtt','w').write('WEBVTT\n\n'+'\n'.join(f'{h(a,".")} --> {h(z,".")}\n{s}\n' for a,z,s in M))
