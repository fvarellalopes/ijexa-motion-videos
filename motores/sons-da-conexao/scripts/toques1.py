import sys;sys.path.insert(0,sys.path[0])
from base import *
BAR=10/3
for src,g in(('bruto/f1.wav',-.0312),('bruto/f2.wav',-.0211)):
    x=le(src).mean(1)[:,None]
    for b in([45,140],[200,900],[1000,6000]):
        y=filt(x,b,'bp')[:,0];r=[]
        for q in range(8,140):   # cada tempo (416,67 ms)
            c=g+q*BAR/8;i=int((c-.04)*SR);e=np.sqrt(uniform_filter1d(y[i:i+int(.09*SR)]**2,144));d=e[144:]-e[:-144];r.append(((d.argmax()+72)/SR-.04)*1000)
        r=np.array(r);print(src,b,'desvio mediano por posicao no compasso (8 tempos)',[round(float(np.median(r[(np.arange(8,140)%8)==k])),1) for k in range(8)])
