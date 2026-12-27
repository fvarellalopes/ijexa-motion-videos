"""Som: atabaque com palmas, narração inteira e batida final. python3 som_maria.py loja|whats -> provas/<k>.wav, legendas"""
import sys,json,os,re,subprocess,numpy as np,scipy.signal as sig
from scipy.io import wavfile
sys.path.insert(0,'toques'); import toques,maria as ze
from voz import limita
SR=48000; k=sys.argv[1]; c,T,V=ze.linha(k); _,I=ze.video(k); P=ze.P; dur=T['dur']; N=int(dur*SR)
def ler(a): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',a,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
def mede(p):
    e=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1])
x=ler(f'audio/voz/{ze.LEITURA[k]}.wav'); x=sig.sosfiltfilt(sig.butter(2,65/(SR/2),'high',output='sos'),x); e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same')); x*=.13/np.sqrt(np.mean(x[e>.12*e.max()]**2))
voz=np.zeros(N); ids=list(c)
for a,z,t in V:
    A,B=c[a]['a'],c[z]['b']; i,j=ids.index(a),ids.index(z); pre=min(.06,(A-(c[ids[i-1]]['b'] if i else 0))/2); pos=min(.2,((c[ids[j+1]]['a'] if j+1<len(ids) else len(x)/SR)-B)/2)
    pre=max(pre,0); q_=x[int(A*SR):int(B*SR)]; q_=q_[np.abs(e[int(A*SR):int(B*SR)])>.12*e.max()]; ga=float(np.clip((.13/np.sqrt(np.mean(q_**2)))**.8,.85,1.6)); y=ga*x[int(max(0,A-pre)*SR):int((B+pos)*SR)].copy(); n=max(1,int(pre*SR*.5)); m=max(1,int(pos*SR*.8)); y[:n]*=np.linspace(0,1,n); y[-m:]*=np.cos(np.linspace(0,np.pi/2,m)); s=int(max(0,t-pre)*SR); voz[s:s+len(y)]+=y[:N-s]
K=toques.kit(); r=np.random.default_rng(7); tb=np.zeros((N+SR*2,2))
def rum(t,g,som='TUM',pan=0.):
    s=K[som][int(r.integers(len(K[som])))].copy(); n=len(s); q=np.arange(n)/SR
    if som=='TUM': s=s/abs(s).max()+.45*np.sin(2*np.pi*np.cumsum(64+44*np.exp(-q/.03))/SR)*np.exp(-q/.12)
    s=s/abs(s).max(); i=int(max(0,t)*SR); th=(pan+1)*np.pi/4; tb[i:i+n]+=np.outer(s,[np.cos(th),np.sin(th)])*g*1.41
def toque(a,z,seed,vol,g,palmas=True):
    d=z-a; y=toques.toca('cabula',d+.05,seed,vol,palmas,pulso=P)[:int(d*SR)]; y=y/np.sqrt(np.mean(y**2))*g; n=int(.012*SR); y[-n:]*=np.linspace(1,0,n)[:,None]; i=int(a*SR); tb[i:i+len(y)]+=y
def rufo(z,n,g0,g1):
    for j in range(n): rum(z-(n-j)*P/2,g0+(g1-g0)*j/max(1,n-1),'TA' if j%2 else 'TUM')
G=.088; n=T['n']
rum(.02,.55); rum(n[0]-.6,.3); rum(n[0]-.3,.34); rufo(n[0],4,.12,.28)
toque(n[0],T['cor'],21,dict(caxixi=.10,agogo=.12,segundo=.4,palma=.2),G)
for i,t in enumerate(n): rum(t,.25+.015*i)
toque(T['cor'],T['per'],22,dict(caxixi=.11,agogo=.15,segundo=.5,palma=.26),G*1.08)
for t in(T['cor'],I['c5'],I['c6'],T['casa']): rum(t,.4)
toque(T['per'],T['lista'],23,dict(caxixi=.11,agogo=.13,segundo=.5,palma=.24),G*1.05)
for t in [T['per']]+I['q']: rum(t,.38)
toque(T['lista'],T['salve']-.3,24,dict(caxixi=.12,agogo=.10,segundo=.3,palma=.3),G*.85); rum(T['lista'],.45); rum(T['falta'],.32); rum(T['salve']-.3,.35); rufo(T['salve'],4,.15,.34)
toque(T['salve'],T['bat'],25,dict(caxixi=.12,agogo=.18,segundo=.6,palma=.34),G*1.25); rum(T['salve'],.6); rum(T['fim'],.45); rufo(T['bat'],4,.15,.36); rum(T['bat'],.7)
tb=tb[:N]; nf=int(.4*SR); tb[-nf:]*=np.cos(np.linspace(0,np.pi/2,nf))[:,None]; tb=np.tanh(tb*1.15)/1.15
e=np.abs(voz); kk=48; al,rl=np.exp(-1/(SR*.012)),np.exp(-1/(SR*.13)); ed=e[:N//kk*kk].reshape(-1,kk).max(1); g=np.zeros(len(ed)); y=0
for i,z in enumerate(ed): y=z+(y-z)*((al if z>y else rl)**kk); g[i]=y
gi=np.interp(np.arange(N),np.arange(len(g))*kk,g); d=1-.62*np.clip(gi/.13,0,1); cama=tb*d[:,None]
_db=lambda z:20*np.log10(np.sqrt(np.mean(z**2))+1e-9)
for a,z_,t in V:   # onde a batida chega perto demais da voz, o tambor recua um pouco
    i0,i1=int(t*SR),int((t+c[z_]['b']-c[a]['a'])*SR); w=np.abs(voz[i0:i1])>.03; r_=_db(voz[i0:i1][w])-_db(cama[i0:i1].mean(1)[w])
    if r_<10.5:
        g_=np.zeros(N); g_[max(0,i0-2400):i1+2400]=1; from scipy.ndimage import uniform_filter1d as uf; g_=uf(g_,4800); cama*=(10**(g_*(r_-10.5)/20))[:,None]
mix=cama+voz[:,None]; Z=1.; p=f'provas/{k}.wav'
for _ in range(6):
    y=limita(mix*Z,.72); wavfile.write(p,SR,(y*32767).astype(np.int16)); L,pk=mede(p)
    if abs(L+14)<.2: break
    Z*=10**((-14-L)/20)
db=lambda z:20*np.log10(np.sqrt(np.mean(z**2))+1e-9); q=e>.03; rel=[]
for a,z,t in V:
    s=slice(int(t*SR),int((t+c[z]['b']-c[a]['a'])*SR)); w=e[s]>.03; rel.append(f"{a}:{db(voz[s][w])-db(cama[s].mean(1)[w]):.0f}")
print(k,round(dur,2),'s',L,'LUFS pico',pk,'| voz acima do tambor, dB',round(db(voz[q])-db(cama.mean(1)[q]),1),' '.join(rel),'| limitador',round(20*np.log10(np.abs(mix*Z).max()/np.abs(y).max()),1))
D=json.load(open('audio/falas.json')); FR=D['falas']+[D[k]]; tx={f'{i+1}{"abcd"[j]}':s for i,f in enumerate(FR) for j,s in enumerate(f)}; M=[]
for n_,s in tx.items():
    a=ze.quando(c,V,n_); z=a+c[n_]['b']-c[n_]['a']+.25
    if len(s)>42:
        h=min([q.start() for q in re.finditer(r'(?<=[,:?]) ',s)],key=lambda q:abs(q-len(s)/2)); m=a+(z-a)*h/len(s); M+=[[a,m,s[:h]],[m,z,s[h+1:]]]
    else: M.append([a,z,s])
for i in range(len(M)-1): M[i][1]=min(M[i][1],M[i+1][0])
h=lambda t,s:f'{int(t//3600):02}:{int(t//60)%60:02}:{int(t)%60:02}{s}{int(round(t%1*1000))%1000:03}'
o=f"../entrega/legendas/qual-maria-{'tiktok-shop' if k=='loja' else 'whatsapp'}"; os.makedirs('../entrega/legendas',exist_ok=True)
open(o+'.srt','w').write('\n'.join(f'{i+1}\n{h(a,",")} --> {h(z,",")}\n{s}\n' for i,(a,z,s) in enumerate(M))); open(o+'.vtt','w').write('WEBVTT\n\n'+'\n'.join(f'{h(a,".")} --> {h(z,".")}\n{s}\n' for a,z,s in M))
