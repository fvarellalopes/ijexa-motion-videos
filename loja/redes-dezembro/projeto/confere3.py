import sys; sys.path.insert(0,'.'); sys.argv=['x']
import som,voz as vz,numpy as np,scipy.signal as sig,subprocess,json,glob
from scipy.io import wavfile
som.trata=vz.trata
B=[(150,500),(500,2000),(2000,5000),(5000,8000),(8000,11000),(11000,15000)]
def esp(x):
    F,P=sig.welch(x,48000,nperseg=4096); r=P[F<2000].sum(); return np.array([10*np.log10(P[(F>=a)&(F<b)].sum()/r+1e-12) for a,b in B])
def din(x):
    e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same')[::480]); e=20*np.log10(e[e>.06*e.max()]); return np.percentile(e,95)-np.percentile(e,20)
print('bandas',B)
for n in('v1','v2','v3','v4','v5'):
    cru=som.ler(f'audio/voz3/{som.LEITURA[n]}.wav')[:,0]; nova=np.load(f'provas/voz-{n}.npy').astype(float)
    crua2=np.concatenate([som.ler(f'audio/voz2/{f}.wav')[:,0] for f in dict(som.TODOS[n]()[1]['voz'])]); ant=np.concatenate([som.trata(som.ler(f'audio/voz2/{f}.wav')[:,0]) for f in dict(som.TODOS[n]()[1]['voz'])]) if hasattr(som,'trata') else None
    print(n,'agora-cru',np.round(esp(nova)-esp(cru),1),'dinamica cru/agora %.1f/%.1f'%(din(cru),din(nova)), '' if ant is None else ('| antes-cru',np.round(esp(ant)-esp(crua2),1),'%.1f/%.1f'%(din(crua2),din(ant))))
    for s in('','-loja'):
        v=np.load(f'provas/voz-{n}{s}.npy').astype(float); y=wavfile.read(f'provas/{n}{s}.wav')[1]/32768.
        m=np.load(f'provas/fundo-{n}{s}.npy'); q=np.abs(v)>.05; print('   ',n+s,'pico voz',round(abs(v).max(),2),'voz/música na fala %.1f dB'%(10*np.log10(np.mean(v[q]**2)/np.mean((m[q]*.4)**2))))
