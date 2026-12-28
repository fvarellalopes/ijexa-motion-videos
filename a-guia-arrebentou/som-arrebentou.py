"""Som de "A guia arrebentou": voz no tempo de cada frase, o samba de cabula leve dos outros vídeos, contas no pano.
python3 som-arrebentou.py loja|whats -> provas/arr-<v>.wav"""
import sys,json,os,re,subprocess,numpy as np,scipy.signal as sig
from scipy.io import wavfile
sys.path.insert(0,'toques'); import toques
from voz import limita
SR=48000; v=sys.argv[1]; T=json.load(open('site/tempo-arrebentou.json')); c=T['c']; dur=T['dur']; N=int(dur*SR); rnd=np.random.default_rng(11); q=np.arange(N)/SR
S=[None]+T['T']+[T['dur']]; A=lambda k:c[f'{k:02d}']['a']; B=lambda k:c[f'{k:02d}']['b']   # frases contadas de 0
def ler(a,vel=1.,ini=0.): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(ini),'-i',a,'-ac','1','-af',f'aresample={SR},asetrate={int(SR*vel)},aresample={SR}','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
def mede(p):
    e=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1])
# voz
x=ler(T['arq']); x=sig.sosfiltfilt(sig.butter(2,65/(SR/2),'high',output='sos'),x); e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same')); x*=.13/np.sqrt(np.mean(x[e>.12*e.max()]**2)); e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same'))
FAT={int(a):float(b) for a,b in (x.split(':') for x in os.environ.get('FATORES','').split(',') if x)}   # acerto de volume por frase: FATORES=7:0.9,9:1.1
D0=2.6; T0=4.0; T0V=1.3   # cena nova no começo (T0 s): o resto do filme anda D0 s e a mesa entra no segundo 1,4 da linha antiga
voz=np.zeros(N); trechos=[]
for iv,(a0,b0,t) in enumerate(T['voz']):
    pre=min(.10,a0-T['voz'][iv-1][1]-.05) if iv else min(.10,a0); pos=min(.32,T['voz'][iv+1][0]-b0-.05) if iv+1<len(T['voz']) else .32
    qq=x[int(a0*SR):int(b0*SR)]; w=e[int(a0*SR):int(b0*SR)]>.12*e.max(); g=float(np.clip((.13/np.sqrt(np.mean(qq[w]**2)))**.6,.85,1.4)) if w.any() else 1.
    if iv==8: g*=float(os.environ.get('FATOR8','.5'))
    if iv in FAT: g*=FAT[iv]   # "Ela segurou no lugar dele": estava 4 dB acima das outras frases das casas. Com 0,65 ainda sobrava 1,9 dB (o limitador segura menos); com 0,5 as quatro ficam a menos de 0,5 dB
    if iv==0: t=T0V   # a primeira frase vai para a cena nova
    y=g*x[int(max(0,a0-pre)*SR):int((b0+pos)*SR)].copy(); n=int(.025*SR); m=int(min(.16,pos)*SR); y[:n]*=np.linspace(0,1,n); y[-m:]*=np.cos(np.linspace(0,np.pi/2,m)); s=int(max(0,t-pre)*SR)
    if iv==0: VOZ0=(s,y)
    else: voz[s:s+len(y)]+=y[:N-s]
    trechos.append((t,t+b0-a0) if iv==0 else (t+D0,t+D0+b0-a0))
# efeitos
fx=np.zeros((N+SR*6,2)); G={}
def som(n,vel=1.):
    k=(n,round(vel,3))
    if k not in G: y=ler(f'sons/{n}.wav',vel); r=np.sqrt(np.convolve(y**2,np.ones(2400)/2400,'same')).max(); G[k]=y/r*.115
    return G[k]
def poe(n,t,g=1.,vel=1.,pan=0.):
    y=som(n,vel); i=int(max(0,t)*SR); th=(pan+1)*np.pi/4; fx[i:i+len(y)]+=np.outer(y,[np.cos(th),np.sin(th)])*g*1.41
conta=lambda t,g,pan=0.: poe(f'conta-{rnd.integers(1,5)}',t,g,float(rnd.choice([.95,1.,1.05])),pan)
def grave(t,g=1.):
    n=int(1.3*SR); tt=np.arange(n)/SR; f=38+52*np.exp(-tt*9); y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*3.4); k=int(.03*SR); y[:k]+=rnd.standard_normal(k)*np.exp(-np.arange(k)/(.006*SR))*.5; i=int(t*SR); fx[i:i+n]+=np.outer(y,[1,1])*.34*g
def nota(t0,t1,g=1.,f0=55.):
    n=int((t1-t0)*SR); tt=np.arange(n)/SR; y=(np.sin(2*np.pi*f0*tt)+.5*np.sin(2*np.pi*f0*1.5*tt+.3)+.22*np.sin(2*np.pi*f0*2*tt)*(1+.3*np.sin(2*np.pi*.35*tt)))*.5; e_=np.clip(tt/1.0,0,1)*np.clip((t1-t0-tt)/.45,0,1); i=int(t0*SR); fx[i:i+n]+=np.outer(y*e_,[1,1])*.045*g
def sino(t,g=1.):   # sininho de porta: dois toques agudos
    for k,(dt,f) in enumerate([(0,2093.),(.16,2637.)]):
        n=int(1.1*SR); tt=np.arange(n)/SR; y=(np.sin(2*np.pi*f*tt)+.45*np.sin(2*np.pi*f*2.76*tt)+.2*np.sin(2*np.pi*f*5.4*tt))*np.exp(-tt*5.5); i=int((t+dt)*SR); fx[i:i+n]+=np.outer(y,[.8,1.])*.028*g
def toque_tela(t,g=1.):   # toque na tela: estalo curto e seco
    n=int(.06*SR); tt=np.arange(n)/SR; y=np.sin(2*np.pi*1250*tt)*np.exp(-tt*90)+.4*rnd.standard_normal(n)*np.exp(-tt*220); i=int(t*SR); fx[i:i+n]+=np.outer(y,[1,1])*.07*g
def sopro(t,d=.6,g=1.,lo=500,hi=4000):   # papel, tampa: ruído filtrado que sobe e desce
    n=int(d*SR); y=rnd.standard_normal(n); y=sig.sosfilt(sig.butter(2,[lo/(SR/2),hi/(SR/2)],'band',output='sos'),y); tt=np.arange(n)/n; y*=np.sin(np.pi*tt)**1.5; y/=abs(y).max(); i=int(t*SR); fx[i:i+n]+=np.outer(y,[1,1])*.05*g
def faixa(arq,t0,ini,d,env,g=1.):   # trecho de uma trilha pronta, com envelope (lista de (tempo da cena, ganho))
    y=ler(arq,1.,ini)[:int(d*SR)]; r=np.sqrt(np.mean(y**2))+1e-9; y=y/r*.07; tt=np.arange(len(y))/SR; y*=np.interp(tt,[a for a,_ in env],[b for _,b in env]); i=int(t0*SR); fx[i:i+len(y)]+=np.outer(y,[1,1])*g
K=toques.kit(); tum=K['TUM'][0]/abs(K['TUM'][0]).max()
# (a cena da mesa agora começa depois da conta rolar: sem som de contas nela)
# cena 4: as mãos juntam as contas; pano fechado na trouxinha
J0,J1=22.3,24.0; sopro(J0,J1-J0,.8,300,2200)
for u in np.linspace(0,1,10): conta(J0+.15+(J1-J0-.3)*u,.16+.14*u,.5*np.sin(u*7))
poe('punhado',J1-.45,.35); sopro(24.2,.5,.7,300,2000)
# cena 6: duas contas entram no fio novo
for t in (44.78,45.86): conta(t,.5,.2); conta(t+.09,.28,-.2)
# "Os dois.": um brilho leve junto com os dois certos
poe('cristal-1',A(12)+.02,.45,1.06)
# foto: um brilho leve na entrada
poe('cristal-2',S[8]+.02,.4)
fx=fx[:N]
# toque: o mesmo samba de cabula leve dos outros vídeos. Entra na cena 2, abaixa e volta na cena 3 (sem som grave), fica igual nas casas do João e da Ana, para na pergunta
m=toques.toca('cabula',dur+.2,24,dict(frase=1.,segundo=.34,agogo=.15,caxixi=.10,palma=.16),True,entra=dict(segundo=S[4],agogo=S[5],palma=S[8]),pulso=.125)[:N]; m=m/np.sqrt(np.mean(m**2))*.070
P=[(0,0),(S[2]-.02,0),(S[2]+.3,.50),(S[3]+.5,.50),(S[3]+1.5,.20),(S[4]-1.6,.20),(S[4]-.3,.50),(S[5],.50),(S[5]+.3,.55),(A(11)-.3,.55),(B(11)+.02,.55),(B(11)+.12,0),(A(12)-.12,0),(A(12)-.05,.55),(S[8],.55),(S[8]+.3,.60),(dur-.62,.60),(dur-.6,0)]
m*=np.interp(q,[a for a,_ in P],[b for _,b in P])[:,None]
i=int((dur-.6)*SR); tb=np.zeros((N+SR,2)); tb[i:i+len(tum)]+=np.outer(tum,[1,1])[:N+SR-i]*.42; tb=tb[:N]; f=int(.35*SR); tb[-f:]*=np.cos(np.linspace(0,np.pi/2,f))[:,None]; m+=tb
# cena nova: anda tudo D0 s e entram a primeira frase e as contas batendo no chão (sem estalo de fio)
c0=int((T0-D0)*SR); desl=lambda z: np.concatenate([np.zeros((int(T0*SR),)+z.shape[1:]),z[c0:]]); voz=desl(voz); m=desl(m); fxv=desl(fx); N=len(voz); dur=N/SR; voz[VOZ0[0]:VOZ0[0]+len(VOZ0[1])]+=VOZ0[1]
fx=np.zeros((N+SR*6,2)); sopro(.45,.5,.5,300,1800); sopro(1.15,.5,.5,300,1800)
for t0,pan in ((.5,-.5),(1.2,.5)):
    for u in np.sort(rnd.random(16)): conta(t0+.42+1.5*u**1.6,.34*(1-.75*u)+.05,pan+.4*np.sin(u*9))
fx=fx[:N]+fxv
# abre espaço para a voz
en=np.abs(voz); kk=48; al,rl=np.exp(-1/(SR*.012)),np.exp(-1/(SR*.13)); ed=en[:N//kk*kk].reshape(-1,kk).max(1); g=np.zeros(len(ed)); y=0
for i,z in enumerate(ed): y=z+(y-z)*((al if z>y else rl)**kk); g[i]=y
gi=np.clip(np.interp(np.arange(N),np.arange(len(g))*kk,g)/.13,0,1)[:,None]; cama=fx*(1-.40*gi)+m*(1-.62*gi); mix=cama+voz[:,None]; Z=1.; p=f'provas/arr-{v}.wav'
for _ in range(6):
    y=limita(mix*Z,.68); wavfile.write(p,SR,(y*32767).astype(np.int16)); L,pk=mede(p)
    if abs(L+14)<.2: break
    Z*=10**((-14-L)/20)
db=lambda z:20*np.log10(np.sqrt(np.mean(z**2))+1e-9); rel=[]
for t0,t1 in trechos: s=slice(int(t0*SR),int(t1*SR)); w=en[s]>.03; rel.append(f'{t0:.0f}s:{db(voz[s][w])-db(cama[s].mean(1)[w]):.0f}')
sec=' '.join(f'c{k}:{db(y[int((S[k]+D0)*SR):int((S[k+1]+D0)*SR)]):.0f}' for k in range(2,10))
def frase(i):
    a,b=trechos[i]; e_=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-ss',f'{a:.3f}','-t',f'{b-a:.3f}','-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; z=y.mean(1)[int(a*SR):int(b*SR)]; r=np.sqrt(np.convolve(z**2,np.ones(2400)/2400,'same')); return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e_)[-1]),db(z[r>.1*r.max()])
F4=[frase(i) for i in (7,8,9,10)]; print('FATOR8',os.environ.get('FATOR8','.5'),'| frases das casas no som pronto, LUFS:',' '.join(f'{a:.1f}' for a,_ in F4),'| dB da parte falada:',' '.join(f'{b:.1f}' for _,b in F4))
print(v,dur,'s',L,'LUFS pico',pk,'| voz acima do resto, dB:',' '.join(rel),'| nível por cena, dB:',sec)
