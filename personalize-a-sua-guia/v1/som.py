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
A=lambda k:c[k]['a']; B=lambda k:c[k]['b']
# os mesmos tempos de src/filme.js
E=dict(heroSai=A('1a')+.5,hero=B('1a')-.28,cor=B('2a')-.25,corD=1.55,seq=A('3b')+.02,seqD=2.0,med=A('4b')+.15,firSai=A('5b')-.05,fir=A('5b')+.72,mo=B('6a')-.62,pc=A('6b')+.55,pe=A('6b')+1.2,pd=A('6b')+1.72,fios=A('7b')+.56,bra=A('7b')+1.08,volta=A('8a')-.22,ff=A('8a')+(B('8a')-A('8a'))*.52,ffD=1.15,foto=A('8b')+.12,perto=A('9a')-.28,fim=A('10a')-.30); E['medCai']=E['med']+1.2
# voz
x=ler(f"audio/voz/{T['leitura']}.wav"); x=sig.sosfiltfilt(sig.butter(2,65/(SR/2),'high',output='sos'),x); e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same')); x*=.13/np.sqrt(np.mean(x[e>.12*e.max()]**2)); e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same'))
voz=np.zeros(N); ks=list(C); trechos=[]
for a,z,t in T['voz']:
    a0,b0=C[a]['a'],C[z]['b']; i,j=ks.index(a),ks.index(z); pre=max(0,min(.07,(a0-(C[ks[i-1]]['b'] if i else 0))/2)); pos=min(.22,((C[ks[j+1]]['a'] if j+1<len(ks) else len(x)/SR)-b0)/2)
    q=x[int(a0*SR):int(b0*SR)]; w=e[int(a0*SR):int(b0*SR)]>.12*e.max(); g=float(np.clip((.13/np.sqrt(np.mean(q[w]**2)))**.8,.85,1.5)); y=g*x[int(max(0,a0-pre)*SR):int((b0+pos)*SR)].copy(); n=max(1,int(pre*SR*.5)); m=max(1,int(pos*SR*.8)); y[:n]*=np.linspace(0,1,n); y[-m:]*=np.cos(np.linspace(0,np.pi/2,m)); s=int(max(0,t-pre)*SR); voz[s:s+len(y)]+=y[:N-s]; trechos.append((a,t,t+b0-a0))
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
corre(E['cor']+.05,E['corD']-.05,34,.38,.62); poe('cristal-1',E['cor']+E['corD']+.05,.8)
corre(E['seq']+.15,E['seqD']-.25,46,.34,.62,.012); poe('cristal-3',E['seq']+E['seqD']+.04,.8)
for k in range(3): conta(E['med']+.02+k*.06,.6,.3*(k-1))
poe('firma-2',E['medCai']-.02,1.05); poe('cristal-1',E['medCai']+.03,.35)
conta(E['firSai']+.03,.8); poe('firma-1',E['fir']-.02,1.2)
poe('pingente-2',E['mo'],.6); poe('pingente-1',E['pc']-.03,1.05); poe('pingente-1',E['pe']-.03,.85,1.12,-.4); poe('pingente-1',E['pd']-.03,.85,.94,.4)
corre(E['fios']-.08,.36,12,.45,.7); corre(E['bra']-.04,.75,30,.4,.7,.01); poe('firma-2',E['bra']+.03,.7)
poe('punhado',E['volta']+.05,.55,1.,0,True)
corre(E['ff']+.02,E['ffD']*.72,34,.35,.7,.008); poe('firma-1',E['ff']+E['ffD']*.84,.9); poe('pingente-1',E['ff']+E['ffD']*.93,.9); poe('guia-pronta',E['ff']+E['ffD']-.55,.9)
poe('cristal-2',E['foto']+.5,.5)
if v: [conta(E['fim']+.5+i*.13,.55,.4*(i%2*2-1)) for i in range(6)]; poe('cristal-1',A('10b')-.02,.55)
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
for a,t0,t1 in trechos: s=slice(int(t0*SR),int(t1*SR)); w=en[s]>.03; rel.append(f'{a}:{db(voz[s][w])-db(cama[s].mean(1)[w]):.0f}')
print(v,dur,'s',L,'LUFS pico',pk,'| voz acima do resto, dB:',' '.join(rel))
D=json.load(open('audio/falas.json')); FR=D['falas']+[D[v]]; M=[]
for i,f in enumerate(FR):
    for j,s in enumerate(f): k=f'{i+1}{"abcd"[j]}'; M.append([A(k),B(k)+.25,s])
for i in range(len(M)-1): M[i][1]=min(M[i][1],M[i+1][0])
h=lambda t,s:f'{int(t//3600):02}:{int(t//60)%60:02}:{int(t)%60:02}{s}{int(round(t%1*1000))%1000:03}'; o=f"../entrega/legendas/personalize-{'tiktok-shop' if v=='loja' else 'whatsapp'}"; os.makedirs('../entrega/legendas',exist_ok=True)
open(o+'.srt','w').write('\n'.join(f'{i+1}\n{h(a,",")} --> {h(z,",")}\n{s}\n' for i,(a,z,s) in enumerate(M))); open(o+'.vtt','w').write('WEBVTT\n\n'+'\n'.join(f'{h(a,".")} --> {h(z,".")}\n{s}\n' for a,z,s in M))
