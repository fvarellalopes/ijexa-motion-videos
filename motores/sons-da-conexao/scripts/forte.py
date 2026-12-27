# trilha-a-forte: volta de 53,3333 s no mesmo compasso da trilha A
import sys;sys.path.insert(0,sys.path[0])
from base import *
N=2560000;F=int(.012*SR);BAR=10/3
def volta(src,t0):
    x=le(src,2);a=round(t0*SR);y=x[a:a+N].copy();k=np.linspace(0,1,F)[:,None];y[:F]=x[a:a+F]*np.sin(k*pi/2)+x[a+N:a+N+F]*np.cos(k*pi/2);return y
A0=.0403                                  # ataque do 1o tempo no WAV da trilha A
f2=volta('bruto/f2.wav',2*BAR-.0201-A0)   # 1o tempo medido em cada tomada (grade.py + toques1.py)
f1=volta('bruto/f1.wav',2*BAR-.0242-A0)
c3=lambda y,fn:fn(np.tile(y,(3,1)))[N:2*N]
f1=c3(f1,lambda z:filt(z,190,'hp',4));f2=c3(f2,lambda z:filt(z,45,'hp'))
print('nivel f2 %.1f f1 %.1f'%(dB(f2.std()),dB(f1.std())))
y=f2+f1*10**(float(sys.argv[1] if len(sys.argv)>1 else 2)/20)
def eq(z):
    for q in[(95,-5,'ls'),(150,2,'pk',.9),(420,3,'pk',.6),(1800,3.5,'pk',.6)]:z=biq(z,*q)
    return z
y=c3(y,eq)
alvo=-20.8
for _ in range(3):
    y*=10**((alvo-lufs(np.tile(y,(2,1)),'/tmp/cx-l.wav'))/20);p=dB(abs(y).max());y=limita(y,-3.9,True);print('pico antes do limitador %.1f'%p)
print('LUFS %.1f'%lufs(np.tile(y,(2,1)),'/tmp/cx-l.wav'))
salva('trilha-a-forte',y,np.concatenate([y[-24000:],y,y[:24000]]),['-abr','1','-b:a','64k'])
