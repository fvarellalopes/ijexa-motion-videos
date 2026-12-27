"""Som novo dos vídeos: toque de terreiro de cada entidade (../../toques), efeitos da peça e a mesma narração.
python3 som_toques.py capa tir ... [--loja]   usa provas/<nome>-mudo.mp4 e grava em ../entrega"""
import sys,os,json,subprocess
ped=[a for a in sys.argv[1:] if a!='--loja']; loja='--loja' in sys.argv; sys.argv=['som.py']+(['--loja'] if loja else [])
import som,motor,videos,numpy as np
from som import *
sys.path.insert(0,'../../toques'); import toques
EF='../../toques/efeitos/'; b=motor.b; motor.LOJA=loja
videos.Foto=videos.Percurso=videos.Brilho=lambda *a,**k:None
# toque e jeito de cada guia (motivo e fontes em toques/GUIA-DE-TOQUES.md)
JEITO=dict(capa=dict(toque='congo',seed=11,vol=dict(agogo=.14)),
 tir=dict(toque='cabula',seed=21,vol=dict(caxixi=.07)),
 cav=dict(toque='congo',seed=31,vol=dict(agogo=.08,segundo=.15)),
 tran=dict(toque='cabula',seed=41,vol=dict(segundo=.30,agogo=.14)),
 cig=dict(toque='cabula',seed=51,vol=dict(frase=.9,caxixi=.08,palma=.18),palmas=True))
def efeitos(k,T):
    if k=='capa': return [('pingente',T[1]+.5,.20),('murano',T[2]+.75,.24),('murano',T[2]+.75+b(1),.24),('mao-contas',T[3]+.1,.17),('contas-escorrendo',T[3]+b(4),.18),('pousa',T[4]+.4,.20)]
    if k=='tir': m=T[2]+b(6); return [('mao-contas',.08,.13),('contas-escorrendo',T[1]+b(4),.18),('murano',m+.35,.24),('murano',m+.35+b(1),.24),('tridente',T[3]+.3,.20),('pousa',T[4]+.4,.20)]
    if k=='cav': return [('pedra',T[1]+.42+b(.5)*i,.17) for i in range(6)]+[('pedra',T[2]+.4,.27),('pedra',T[2]+.4+b(1),.27),('mao-contas',T[3]+.1,.17),('contas-escorrendo',T[3]+b(5),.18),('pousa',T[4]+.4,.20)]
    if k=='tran': return [('pedra',T[1]+.45,.27),('pedra',T[1]+.45+b(1),.27),('mao-contas',T[2]+.05,.17),('contas-escorrendo',T[2]+b(4),.18),('tridente',T[3]+.4,.22),('pousa',T[4]+.4,.20)]
    p=[T[1]+.27,T[1]+1.33,T[1]+2.55]; return [('pingente',t,.20) for t in p]+[('contas-escorrendo',T[2]+.25,.20),('contas-toque',T[2]+2.45,.22),('contas-escorrendo',T[3]-.9,.15),('pousa',T[3]+.6,.24)]
MIN=dict(capa=[9,9,10,8,7,9],tir=[6,8,11,7,7,9],cav=[7,8,8,10,7,9],tran=[8,9,11,7,7,9],cig=[6,9,12,7,11,10])
db=lambda z:20*np.log10(np.sqrt(np.mean(z**2))+1e-9)
for nome in ped:
    v,a=TODOS[nome](); T=videos.tempos(nome,MIN[nome]); assert abs(T[6]-v.dur)<1e-6
    N=int(v.dur*SR); voz=np.zeros(N); fx=np.zeros((N,2)); R=falas(nome); fim=0
    for f,t in a['voz']:
        x,pre,dl=R[f]; i=max(0,int((t+.03-pre)*SR)); n=min(len(x),N-i); assert t+.03>=fim and t+.03+dl<v.dur,(nome,f); voz[i:i+n]+=x[:n]; fim=t+.03+dl
    E=efeitos(nome,T)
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
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'provas/{nome}{som.SUF}-mudo.mp4','-i',p,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',s],check=True); os.remove(p)
    print(nome+som.SUF,J['toque'],round(v.dur,2),'s',L,'LUFS',P,'dBTP | voz acima da trilha',round(db(voz[q])-db((m*d[:,None]).mean(1)[q]),1),'dB',flush=True)
