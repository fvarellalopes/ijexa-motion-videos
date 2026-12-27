# mede o andamento: picos de BPM e repeticao
import sys;sys.path.insert(0,'/caminho/do/projeto/sons-site-2512/scripts')
from eventos import le,SR
import numpy as np
from scipy.signal import butter,sosfilt
def fluxo(x,h=48,bandas=((50,160),(160,500),(500,2000),(2000,8000))):
    o=0
    for a,b in bandas:
        y=sosfilt(butter(2,[a,b],'bp',fs=SR,output='sos'),x);e=np.sqrt((y[:len(y)//h*h].reshape(-1,h)**2).mean(1));e=np.convolve(e,np.ones(5)/5,'same');l=np.log(e/e.max()+.02);d=np.maximum(0,np.r_[np.zeros(8),l[8:]-l[:-8]]);o=o+d
    return o-o.mean()
if __name__=='__main__':
  for p in sys.argv[1:]:
    x=le(p)[:,0];o=fluxo(x);n=1<<18;F=abs(np.fft.rfft(o*np.hanning(len(o)),n));f=np.fft.rfftfreq(n,.001)*60
    k=[]
    for lo,hi in((66,78),(130,158),(265,310),(530,620)):
        m=(f>lo)&(f<hi);i=np.where(m)[0][F[m].argmax()];k.append((round(float(f[i]),2),round(float(F[i]/F[f>20].max()),2)))
    ac=np.fft.irfft(abs(np.fft.rfft(o,n))**2)[:8000];ac/=ac[0]
    c=[(round(l/1000,3),round(float(ac[l]),2)) for l in range(1200,7500) if ac[l]==ac[max(0,l-150):l+150].max() and ac[l]>.25]
    print(p,'BPM',k,'\n repeticao (s, forca)',sorted(c,key=lambda q:-q[1])[:8])
