"""Som de "A guia do João": voz no tempo de cada frase, samba de cabula leve nas cenas da história, pausa na pergunta,
sons de conta nas trocas e, no terreiro, as trilhas e o selo que o Site Ijexá indicou. python3 som-joao.py loja|whats -> provas/joao-<v>.wav e legendas"""
import sys,json,os,re,subprocess,numpy as np,scipy.signal as sig
from scipy.io import wavfile
sys.path.insert(0,'toques'); import toques
from voz import limita
SR=48000; v=sys.argv[1]; T=json.load(open('site/tempo-joao.json')); c=T['c']; dur=T['dur']; N=int(dur*SR); rnd=np.random.default_rng(11); q=np.arange(N)/SR
S=[None]+T['T']; A=lambda k:c[f'{k:02d}']['a']; B=lambda k:c[f'{k:02d}']['b']
def ler(a,vel=1.,ini=0.): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(ini),'-i',a,'-ac','1','-af',f'aresample={SR},asetrate={int(SR*vel)},aresample={SR}','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
def mede(p):
    e=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1])
# voz
x=ler(T['arq']); x=sig.sosfiltfilt(sig.butter(2,65/(SR/2),'high',output='sos'),x); e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same')); x*=.13/np.sqrt(np.mean(x[e>.12*e.max()]**2)); e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same'))
voz=np.zeros(N); trechos=[]
for iv,(a0,b0,t) in enumerate(T['voz']):
    pre=min(.10,a0-T['voz'][iv-1][1]-.05) if iv else min(.10,a0); pos=min(.32,T['voz'][iv+1][0]-b0-.05) if iv+1<len(T['voz']) else .32
    qq=x[int(a0*SR):int(b0*SR)]; w=e[int(a0*SR):int(b0*SR)]>.12*e.max(); g=float(np.clip((.13/np.sqrt(np.mean(qq[w]**2)))**.6,.85,1.4)) if w.any() else 1.
    y=g*x[int(max(0,a0-pre)*SR):int((b0+pos)*SR)].copy(); n=int(.025*SR); m=int(min(.16,pos)*SR); y[:n]*=np.linspace(0,1,n); y[-m:]*=np.cos(np.linspace(0,np.pi/2,m)); s=int(max(0,t-pre)*SR); voz[s:s+len(y)]+=y[:N-s]; trechos.append((t,t+b0-a0))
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
# cena 1: contas batendo de leve, nota grave; silêncio meio segundo antes de "E era"
nota(0,A(1)-.5,.9); grave(.05,.5)
for u in np.linspace(0,1,9): conta(.35+2.0*u,.20+.16*u,.5*np.sin(u*9))
poe('cristal-2',A(1)-.02,.55,.9); nota(A(1),S[2]+.2,.7)
# cena 2 em diante: cada marca da história
poe('cristal-1',S[2]+.02,.5); sino(S[4]+.15,1.)
for k,gg in ((8,.8),(9,.9),(10,1.)): toque_tela(A(k)+.25,gg); toque_tela(A(k)+.40,gg*.8)
toque_tela(A(8)+.9,.8); poe('cristal-3',A(13)-.05,.6,1.1)
for k in (15,16,17,18): conta(A(k)-.02,.6,.3*(k%2*2-1)); conta(A(k)+.10,.4,-.3*(k%2*2-1))
poe('pingente-1',A(17)+.05,.55,1.05)
for i,k in enumerate((20,21,22,23,24)): poe(f'cristal-{i%3+1}',A(k)-.04,.6,[1,1.06,.94,1.12,.9][i]); [conta(A(k)+.06+j*.07,.34,.4*(j%2*2-1)) for j in range(4)]
poe('pingente-1',A(22),.6,1.); poe('firma-1',A(23)+.5,.8,1.05); poe('guia-pronta',A(25)-.05,.5); grave(A(25)-.03,.3)
CAIXA=S[9]+3.5; poe('cristal-2',S[9]+.65,.4,1.1); sopro(CAIXA,.55,1.); sopro(CAIXA+.5,.4,.7); TAMPA=A(27)+1.2; sopro(TAMPA,1.6,.9,300,2200); grave(TAMPA+1.62,.45)
nota(S[10],S[11]-.5,1.,55.); nota(S[10]+1.0,S[11]-.5,.6,82.5); poe('cristal-1',S[10]+1.0,.5)
# cena 11: trilha calma baixa, aura, selo na união (o golpe cai 0,03 s depois do começo do arquivo), trilha forte depois
T11=S[11]; D11=S[12]-S[11]
faixa('sons/terreiro-calma.wav',T11,1.707,D11,[(0,0),(.6,.55),(3.8,.5),(4.6,.16),(6.6,.12),(8.0,0),(D11,0)])
faixa('sons/aura.wav',T11+2.0,0,6.0,[(0,0),(1.5,.9),(3.4,.9),(4.6,.45),(5.6,0)])
y=ler('sons/selo-1.wav'); y=y/abs(y).max()*.5; i=int((T11+4.97)*SR); fx[i:i+len(y)]+=np.outer(y,[.85,1.])
faixa('sons/terreiro-forte.wav',T11,1.707,D11+.6,[(0,0),(6.6,0),(8.1,.95),(8.4,.95),(8.9,.5),(D11-1.6,.5),(D11+.5,0)])
# cena 12 e 13: silêncio curto na troca para a foto, última batida
FOTO=A(33)-.2; grave(FOTO,.7); poe('cristal-2',FOTO+.02,.5); grave(S[13],.5)
fx=fx[:N]
# toque: samba de cabula leve; entra na cena 2, para na pergunta, volta mais cheio, termina antes do terreiro e volta baixo na foto
m=toques.toca('cabula',dur+.2,24,dict(frase=1.,segundo=.34,agogo=.15,caxixi=.10,palma=.16),True,entra=dict(segundo=S[4],agogo=S[7],palma=S[8]),pulso=.125)[:N]; m=m/np.sqrt(np.mean(m**2))*.070
P=[(0,0),(S[2]-.02,0),(S[2],.50),(S[4],.50),(S[4]+.01,.58),(A(13)-.25,.58),(A(13)-.15,0),(B(13)+.25,0),(B(13)+.3,.80),(S[8],.80),(S[8]+.01,.90),(A(25)+.9,.90),(A(25)+1.0,.55),(S[9],.55),(S[10]-.3,.5),(S[10],.42),(S[11]-1.4,.42),(S[11]-.5,0),(FOTO+.5,0),(FOTO+.6,.42),(dur-.62,.5),(dur-.6,0)]
m*=np.interp(q,[a for a,_ in P],[b for _,b in P])[:,None]
i=int((dur-.6)*SR); tb=np.zeros((N+SR,2)); tb[i:i+len(tum)]+=np.outer(tum,[1,1])[:N+SR-i]*.42; tb=tb[:N]; f=int(.35*SR); tb[-f:]*=np.cos(np.linspace(0,np.pi/2,f))[:,None]; m+=tb
# abre espaço para a voz
en=np.abs(voz); kk=48; al,rl=np.exp(-1/(SR*.012)),np.exp(-1/(SR*.13)); ed=en[:N//kk*kk].reshape(-1,kk).max(1); g=np.zeros(len(ed)); y=0
for i,z in enumerate(ed): y=z+(y-z)*((al if z>y else rl)**kk); g[i]=y
gi=np.clip(np.interp(np.arange(N),np.arange(len(g))*kk,g)/.13,0,1)[:,None]; cama=fx*(1-.40*gi)+m*(1-.62*gi); mix=cama+voz[:,None]; Z=1.; p=f'provas/joao-{v}.wav'
for _ in range(6):
    y=limita(mix*Z,.68); wavfile.write(p,SR,(y*32767).astype(np.int16)); L,pk=mede(p)
    if abs(L+14)<.2: break
    Z*=10**((-14-L)/20)
db=lambda z:20*np.log10(np.sqrt(np.mean(z**2))+1e-9); rel=[]
for t0,t1 in trechos: s=slice(int(t0*SR),int(t1*SR)); w=en[s]>.03; rel.append(f'{t0:.0f}s:{db(voz[s][w])-db(cama[s].mean(1)[w]):.0f}')
sec=' '.join(f'c{k}:{db(y[int(S[k]*SR):int(S[k+1]*SR)]):.0f}' for k in range(1,14))
print(v,dur,'s',L,'LUFS pico',pk,'| voz acima do resto, dB:',' '.join(rel),'| nível por cena, dB:',sec)
M=[[c[k]['a'],c[k]['b']+.25,tx] for k,tx in zip(sorted(c),T['txt'])]
for i in range(len(M)-1): M[i][1]=min(M[i][1],M[i+1][0])
h=lambda t,s:f'{int(t//3600):02}:{int(t//60)%60:02}:{int(t)%60:02}{s}{int(round(t%1*1000))%1000:03}'; o=f"../entrega-v8/legendas/a-guia-do-joao-{'tiktok-shop' if v=='loja' else 'whatsapp'}"; os.makedirs('../entrega-v8/legendas',exist_ok=True)
open(o+'.srt','w').write('\n'.join(f'{i+1}\n{h(a,",")} --> {h(z,",")}\n{s}\n' for i,(a,z,s) in enumerate(M))); open(o+'.vtt','w').write('WEBVTT\n\n'+'\n'.join(f'{h(a,".")} --> {h(z,".")}\n{s}\n' for a,z,s in M))
