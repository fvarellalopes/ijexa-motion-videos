"""Som do vídeo: atabaque forte (toques/), narração inteira e batida final. python3 som_forca.py loja|whats  -> provas/<k>.wav, legendas SRT/VTT"""
import sys,json,os,re,subprocess,numpy as np,scipy.signal as sig
from scipy.io import wavfile
sys.path.insert(0,'toques'); import toques,forca
from voz import limita
SR=48000; k=sys.argv[1];
c,T,V,fim=forca.linha(k); P,Q=forca.P,forca.Q; dur=T[10]; N=int(dur*SR)
def ler(a): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',a,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
def mede(p):
    e=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1])
# voz: uma leitura só; corte de ronco e volume, mais nada
x=ler(f'audio/voz3/{forca.LEITURA[k]}.wav'); x=sig.sosfiltfilt(sig.butter(2,65/(SR/2),'high',output='sos'),x); e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same')); x*=.13/np.sqrt(np.mean(x[e>.12*e.max()]**2))
voz=np.zeros(N); ids=list(c)
for a,z,t in V:
    A,B=c[a]['a'],c[z]['b']; i,j=ids.index(a),ids.index(z); pre=min(.06,(A-(c[ids[i-1]]['b'] if i else 0))/2); pos=min(.22,((c[ids[j+1]]['a'] if j+1<len(ids) else len(x)/SR)-B)/2)
    y=x[int(max(0,A-pre)*SR):int((B+pos)*SR)].copy(); n=max(1,int(pre*SR*.5)); m=max(1,int(pos*SR*.8)); y[:n]*=np.linspace(0,1,n); y[-m:]*=np.cos(np.linspace(0,np.pi/2,m)); s=int(max(0,t-pre)*SR); voz[s:s+len(y)]+=y[:N-s]
# tambor
K=toques.kit(); r=np.random.default_rng(5); tb=np.zeros((N+SR*2,2))
def rum(t,g,som='TUM',pan=0.,corpo=True):
    """batida grave e seca: a batida gravada com um corpo grave por baixo"""
    s=K[som][int(r.integers(len(K[som])))].copy(); n=len(s); q=np.arange(n)/SR
    if corpo and som=='TUM': s=s/abs(s).max()+.55*np.sin(2*np.pi*np.cumsum(62+48*np.exp(-q/.03))/SR)*np.exp(-q/.13)
    s=s/abs(s).max(); i=int(t*SR); th=(pan+1)*np.pi/4; tb[i:i+n]+=np.outer(s,[np.cos(th),np.sin(th)])*g*1.41
def toque(a,z,seed,vol,g,pulso=P,palmas=False):
    d=z-a; y=toques.toca('cabula',d+.05,seed,vol,palmas,pulso=pulso)[:int(d*SR)]; y=y/np.sqrt(np.mean(y**2))*g; n=int(.012*SR); y[-n:]*=np.linspace(1,0,n)[:,None]; i=int(a*SR); tb[i:i+len(y)]+=y
def rufo(z,passo,n,g0,g1):
    for j in range(n): rum(z-(n-j)*passo,g0+(g1-g0)*j/max(1,n-1),'TA' if j%2 else 'TUM',corpo=False)
F=.125
for t in(.03,.48,.93): rum(t,.62)                                     # cena 1: três batidas graves e secas
g1=min((q for q in [forca.quando(c,V,'1b')-.28]),default=3.4); rum(g1,.40); rum(g1+P,.30)
rufo(T[1],P/2,6,.10,.34)
toque(T[1],T[2],11,dict(caxixi=.07,agogo=.10,segundo=.4),F)           # 2
toque(T[2],T[3],12,dict(caxixi=.07,agogo=.10,segundo=.5),F*1.05)      # 3: um grave por búzio
for i in forca.TUNS: rum(T[2]+i*P,.34)
toque(T[3],T[4],13,dict(caxixi=.07,agogo=.11,segundo=.5),F*1.05); rum(T[3],.4)
m4=T[3]+round((forca.quando(c,V,'4b')-.06-T[3])/P)*P; rum(m4,.45)
toque(T[4],T[5],14,dict(caxixi=.07,agogo=.11,segundo=.55),F*1.1); rum(T[4],.62); rufo(T[5],P/2,4,.12,.3)
toque(T[5],T[6]-.24,15,dict(caxixi=.08,agogo=.13,segundo=.6),F*1.12,pulso=.12)   # 6: acelera
r6=lambda alvo:T[5]+round((forca.quando(c,V,'6a')+alvo-T[5])/.12)*.12
for alvo in(None,.95,1.72,2.8): rum(T[5] if alvo is None else r6(forca.depois(c,'6a',alvo)),.5)
rum(T[6]-.24,.62)                                                    # corta; T[6] em diante, silêncio
toque(T[8],fim,16,dict(caxixi=.09,agogo=.15,segundo=.65,palma=.2),F*1.3,palmas=True); rum(T[8],.7); rum(T[8]+2*Q,.6); rum(T[9],.5)
rufo(fim,P/2,4,.15,.4); rum(fim,.8)
def trovao(t,g,d=2.6):
    """estrondo grave junto do relâmpago, por baixo do tambor"""
    n=int(d*SR); q=np.arange(n)/SR; w=r.standard_normal(n); x=sig.lfilter(*sig.butter(2,150/(SR/2)),w)*np.exp(-q/.75)*(1+.6*np.sin(2*np.pi*2.7*q+1)*np.exp(-q/1.2)); est=sig.lfilter(*sig.butter(2,[300/(SR/2),2600/(SR/2)],'band'),w)*np.exp(-q/.07); x=x/abs(x).max()+.35*est/abs(est).max(); i=int(t*SR); m=min(n,len(tb)-i); tb[i:i+m]+=x[:m,None]*g
trovao(.02,.5); trovao(T[8],.55,2.2)
tb=tb[:N]; i6=int((T[6]-.24+.32)*SR); j6=int(T[8]*SR)-50; f=int(.12*SR); tb[i6-f:i6]*=np.linspace(1,0,f)[:,None]**1.5; tb[i6:j6]=0   # silêncio de verdade
nf=int(.45*SR); tb[-nf:]*=np.cos(np.linspace(0,np.pi/2,nf))[:,None]
tb=np.tanh(tb*1.15)/1.15                                              # segura os picos do couro
e=np.abs(voz); kk=48; al,rl=np.exp(-1/(SR*.012)),np.exp(-1/(SR*.13)); ed=e[:N//kk*kk].reshape(-1,kk).max(1); g=np.zeros(len(ed)); y=0
for i,z in enumerate(ed): y=z+(y-z)*((al if z>y else rl)**kk); g[i]=y
d=1-.60*np.clip(np.interp(np.arange(N),np.arange(len(g))*kk,g)/.13,0,1); cama=tb*d[:,None]; mix=cama+voz[:,None]; G=1.; p=f'provas/{k}.wav'
for _ in range(6):
    y=limita(mix*G,.72); wavfile.write(p,SR,(y*32767).astype(np.int16)); L,pk=mede(p)
    if abs(L+14)<.2: break
    G*=10**((-14-L)/20)
db=lambda z:20*np.log10(np.sqrt(np.mean(z**2))+1e-9); q=e>.03; fo=(np.interp(np.arange(N),np.arange(len(g))*kk,g)<.01)
sil=y[int((T[6]+.12)*SR):int((T[6]+.9)*SR)]
rel=[]
for a,z,t in V:
    s=slice(int(t*SR),int((t+c[z]['b']-c[a]['a'])*SR)); w=e[s]>.03; rel.append(f"{a}:{db(voz[s][w])-db(cama[s].mean(1)[w]):.0f}")
print(k,round(dur,2),'s',L,'LUFS pico',pk,'| voz acima do tambor, dB',round(db(voz[q])-db(cama.mean(1)[q]),1),' '.join(rel),'| tambor nas pausas x voz',round(db(tb[fo&(np.abs(tb).mean(1)>1e-4)].mean(1))-db(voz[q]),1),'| silêncio cena 7',round(db(sil),1),'dB | redução do limitador',round(20*np.log10(np.abs(mix*G).max()/np.abs(y).max()),1))
# legendas com o texto da fala
D=json.load(open('audio/falas.json')); FR=D['falas']+[D[k]]; tx={f'{i+1}{"abc"[j]}':s for i,f in enumerate(FR) for j,s in enumerate(f)}; L=[]
for a,z,t in V:
    for n in ids[ids.index(a):ids.index(z)+1]: L.append([t+c[n]['a']-c[a]['a'],t+c[n]['b']-c[a]['a']+.25,tx[n]])
M=[]
for a,z,s in L:
    if len(s)>42:
        h=min([q.start() for q in re.finditer(r'(?<=,) | (?=e |porque )',s)],key=lambda q:abs(q-len(s)/2)); p1,p2=s[:h],s[h+1:]; m=a+(z-a)*len(p1)/len(s); M+=[[a,m,p1],[m,z,p2]]
    else: M.append([a,z,s])
for i in range(len(M)-1): M[i][1]=min(M[i][1],M[i+1][0])
h=lambda t,s:f'{int(t//3600):02}:{int(t//60)%60:02}:{int(t)%60:02}{s}{int(round(t%1*1000))%1000:03}'
o=f"../entrega/legendas/guia-luxo-exu-forca-{'tiktok-shop' if k=='loja' else 'whatsapp'}"; os.makedirs('../entrega/legendas',exist_ok=True)
open(o+'.srt','w').write('\n'.join(f'{i+1}\n{h(a,",")} --> {h(z,",")}\n{s}\n' for i,(a,z,s) in enumerate(M))); open(o+'.vtt','w').write('WEBVTT\n\n'+'\n'.join(f'{h(a,".")} --> {h(z,".")}\n{s}\n' for a,z,s in M))
