import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter,sosfilt
R=48000; rng=np.random.default_rng(37); z=np.zeros((20*R,2));pi=np.pi
def add(at,s,p=0):
 j=int(at*R);n=min(len(s),len(z)-j)
 if n>0:z[j:j+n]+=s[:n,None]*np.sqrt([1-p,1+p])
def note(at,k,v,p=0,mode=0):
 t=np.arange(R*3)/R;f=440*2**((k-69)/12);x=2*pi*f*t
 if mode==0:s=(np.sin(x+.55*np.sin(2*x)*np.exp(-7*t))+.26*np.sin(2.005*x)+.1*np.sin(3*x)*np.exp(-4*t))*np.exp(-2*t)
 if mode==1:s=(np.sin(x)+.38*np.sin(2*x)+.2*np.sin(3*x))*np.exp(-4*t)
 if mode==2:s=(np.sin(x)+.34*np.sin(2.71*x)*np.exp(-5*t)+.16*np.sin(4.19*x)*np.exp(-4*t))*np.exp(-3*t)
 add(at,s*v*(1-np.exp(-t*230)),p)
 if mode==2:add(at+.46875,s*v*.2,-p)
for b,ch in enumerate([[38,53,57,60,64],[34,53,57,60,62],[36,55,59,62,64],[33,55,58,61,64],[38,53,57,60,64],[43,57,59,62,65],[36,55,59,62,64],[36,55,59,62,64]]):
 a=b*2.5
 for j in ([0,3,6] if b<7 else [0]):
  for m,k in enumerate(ch[1:]):note(a+j*.3125+m*.019,k,.065 if not j else .041,(m-1.5)*.41)
  note(a+j*.3125,ch[0]+(7 if j==3 else 0),.26,0,1)
 for j,k in enumerate([[81,76,77,72],[74,77,79,83],[84,79,76,74],[73,76,79,81],[77,81,84,88],[86,83,81,79],[76,79,83,86],[84,79,76,72]][b]):
  note(a+[0,.47,.94,1.88][j],k,.053 if j==0 else .038,(-1)**j*.27,2)
 if b==7:break
 for j in range(16):
  t=np.arange(6000)/R;a1=a+j*.15625+.012*(j%2)
  noise=sosfilt(butter(2,7200,'high',fs=R,output='sos'),rng.normal(size=len(t)))
  add(a1,noise*np.exp(-49*t)*[.018,.011,.034,.016][j%4],(-1)**j*.46)
  if j in (0,6,8,14):add(a1,np.sin(2*pi*(52*t-1.9*np.exp(-34*t)))*np.exp(-21*t)*.41)
  if j in (3,4,10,13):add(a1,(np.sin(2*pi*441*t)+.5*np.sin(2*pi*803*t)+noise*.58)*np.exp(-74*t)*(.085 if j!=3 else .04),.18)
for a in [2.5,5,7.5,10,12.5,15,17.5]:
 t=np.arange(24000)/R
 add(a-.37,sosfilt(butter(2,[700,4200],fs=R,btype='bandpass',output='sos'),rng.normal(size=len(t)))*np.sin(pi*t*2)**4*.08,-.35)
for d in [.041,.073,.107,.151,.213]:
 n=int(d*R);z[n:]+=z[:-n,::-1]*.084
z[-48000:]*=np.linspace(1,0,R)[:,None]
write('trilha.wav',R,(np.tanh(z*2.7)*28600).astype('int16'))
