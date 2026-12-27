# parciais mais fortes por trecho
import sys;sys.path.insert(0,sys.path[0])
from tempo import *
N='C C# D D# E F F# G G# A A# B'.split()
def nota(f):
    m=69+12*np.log2(f/440);r=round(m);return '%s%d%+d'%(N[r%12],r//12-1,round(100*(m-r)))
for p in sys.argv[1:]:
    x=le(p)[:,0];d=len(x)/SR;print(p,'%.1fs pico %.1f'%(d,20*np.log10(abs(x).max()+1e-9)))
    env=[int(round(20*np.log10(x[int(i*.25*SR):int((i+1)*.25*SR)].std()+1e-9))) for i in range(int(min(d,8)*4))];print('  nivel/0,25s',env)
    for a in ((0.1,1,2.5) if d<12 else (1,14,27)):
        y=x[int(a*SR):int((a+1.2)*SR)];P=abs(np.fft.rfft(y*np.hanning(len(y)),1<<18));f=np.fft.rfftfreq(1<<18,1/SR);L=[]
        Q=P.copy()
        for _ in range(8):
            Q[f<40]=0;i=Q[(f<9000)].argmax();L.append('%s(%d) %.0f'%(nota(f[i]),f[i],20*np.log10(P[i]/P.max())));Q[abs(f-f[i])<f[i]*.03+3]=0
        print('  t%.1f'%a,' | '.join(L))
