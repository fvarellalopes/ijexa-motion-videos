"""Som novo dos vídeos: toque de terreiro de cada entidade (toques/), efeitos da peça e a mesma narração.
python3 som_lote.py mul cig ... [--loja]   usa provas/<nome>-mudo.mp4 e grava em ../entrega"""
import sys,os,json,subprocess
ped=[a for a in sys.argv[1:] if a!='--loja']; loja='--loja' in sys.argv; sys.argv=['som.py']+(['--loja'] if loja else [])
import som,motor,videos,numpy as np
from som import *
sys.path.insert(0,'toques'); import toques
EF='toques/efeitos/'; b=motor.b; motor.LOJA=loja
videos.Foto=lambda *a,**k:None
# toque e jeito de cada guia (motivo e fontes em toques/GUIA-DE-TOQUES.md)
JEITO=dict(mul=dict(toque='cabula',seed=61,vol=dict(frase=.95,caxixi=.07,agogo=.10)),cig=dict(toque='cabula',seed=71,vol=dict(frase=.9,caxixi=.08,palma=.18),palmas=True),
 pom=dict(toque='cabula',seed=81,vol=dict(caxixi=.07,agogo=.12)),mar=dict(toque='congo',seed=91,vol=dict(agogo=.14)),pad=dict(toque='congo',seed=101,vol=dict(agogo=.10,segundo=.18)))
db=lambda z:20*np.log10(np.sqrt(np.mean(z**2))+1e-9)
for nome in ped:
    v,a=TODOS[nome](); T=a['T']
    N=int(v.dur*SR); voz=np.zeros(N); fx=np.zeros((N,2)); R=falas(nome); fim=0
    for f,t in a['voz']:
        x,pre,dl=R[f]; i=max(0,int((t+.03-pre)*SR)); n=min(len(x),N-i); assert t+.03>=fim and t+.03+dl<v.dur,(nome,f); voz[i:i+n]+=x[:n]; fim=t+.03+dl
    E=a['ef']
    for n_,t,pico in E:
        x=ler(EF+n_+'.wav',ch=2); e=abs(x).max(1); q=max(0,int(np.argmax(e>.25*e.max()))-240); x=x[q:]/e.max()*pico; i=int(t*SR); n=min(len(x),N-i); fx[i:i+n]+=x[:n]
    for t in a['grave']:
        if min(abs(t-u) for _,u,_ in E)<.2: continue
        x=grave(); i=int(t*SR); n=min(len(x),N-i); fx[i:i+n]+=x[:n,None]*.12
    J=JEITO[nome]; m=toques.toca(J['toque'],v.dur,J['seed'],J['vol'],J.get('palmas',False),entra=dict(segundo=T[1],agogo=T[1],palma=T[4])); m=m[:N]*(.080/np.sqrt(np.mean(m**2)))
    e=np.abs(voz); k=48; al,rl=np.exp(-1/(SR*.015)),np.exp(-1/(SR*.24)); ed=e[:N//k*k].reshape(-1,k).max(1); g=np.zeros(len(ed)); y=0
    for i,z in enumerate(ed): y=z+(y-z)*((al if z>y else rl)**k); g[i]=y
    d=1-.58*np.clip(np.interp(np.arange(N),np.arange(len(g))*k,g)/.15,0,1); f=np.ones(N); nf=int(.9*SR); f[-nf:]=np.cos(np.linspace(0,np.pi/2,nf))
    mix=(m*d[:,None]+fx)*f[:,None]+voz[:,None]; G=1.; p=f'provas/{nome}{som.SUF}-toque.wav'
    for _ in range(5):
        y=limita(mix*G); wavfile.write(p,SR,(y*32767).astype(np.int16)); L,P=mede(p)
        if abs(L+14)<.2: break
        G*=10**((-14-L)/20)
    q=e>.03; s=f'../entrega/{som.PASTA}/{v.nome}{som.FIM}.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'provas/{nome}{som.SUF}-mudo.mp4','-i',p,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',s],check=True); os.remove(p)
    print(nome+som.SUF,J['toque'],round(v.dur,2),'s',L,'LUFS',P,'dBTP | voz acima da trilha',round(db(voz[q])-db((m*d[:,None]).mean(1)[q]),1),'dB',flush=True)
