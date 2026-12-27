"""Escolhe a melhor tomada: cabe no tempo, sem corte nas pontas, mais presença. Corta silêncio das pontas. rosas2 vira num1..7."""
import re,glob,json
import numpy as np, scipy.signal as sig
from scipy.io import wavfile
import sys; sys.path.insert(0,'.')
import motor; from videos import TODOS
slot={}
for loja in(False,True):
    motor.LOJA=loja
    for f in TODOS.values():
        v,a=f(); L=a['voz']
        for i,(n,t) in enumerate(L): slot[n]=round((L[i+1][1] if i+1<len(L) else v.dur-.25)-t,2)
def env(x,sr): k=int(.01*sr); return np.sqrt(np.convolve(x**2,np.ones(k)/k,'same'))
def apara(x,sr):
    e=env(x,sr); q=np.where(e>10**(-42/20))[0]; a=max(0,q[0]-int(.03*sr)); z=min(len(x),q[-1]+int(.09*sr)); y=x[a:z].copy(); n=int(.01*sr); y[:n]*=np.linspace(0,1,n); m=int(.05*sr); y[-m:]*=np.linspace(1,0,m); return y
# tomadas reprovadas pela transcrição
RUIM={'cab3a','caixa1a','caixa4a','caixa4b','caixa5b','caixa6a','caixa2c','cor1b','cor8b','ouro7a','oxo3a','oxo3c','pistas6c','tk6a','cor5a','rosas5c','rosas5a','rosas4c'}
for n in sorted(slot):
    if n.startswith('num'): continue
    c=[]
    for r in 'abc':
        sr,x=wavfile.read(f'audio/voz2/{n}{r}.wav'); y=apara(x/32768.,sr); F,P=sig.welch(y,sr,nperseg=2048); br=10*np.log10(P[(F>2000)&(F<8000)].sum()/P.sum()); d=len(y)/sr
        c.append((n+r in RUIM, max(0,d-slot[n]+.04), -br, r, y, d))
    c.sort(key=lambda q:(q[0],q[1]>0,q[1],q[2])); b=c[0]
    wavfile.write(f'audio/voz2/{n}.wav',sr,(b[4]*32767).astype(np.int16)); print(n,b[3],'dur',round(b[5],2),'slot',slot[n],'NAO CABE' if b[1]>0 else '')
sr,x=wavfile.read('audio/voz2/rosas2a.wav'); x=x/32768.; on=[.12,.94,1.79,2.62,3.31,4.04,4.84]
for i,o in enumerate(on):
    y=x[int((o-.05)*sr):int(((on[i+1]-.09) if i<6 else len(x)/sr)*sr)]; y=y[:int(.79*sr)].copy(); y=apara(y,sr) if i<6 else y; n=int(.012*sr); y[:n]*=np.linspace(0,1,n); m=int(.06*sr); y[-m:]*=np.linspace(1,0,m); wavfile.write(f'audio/voz2/num{i+1}.wav',sr,(y*32767).astype(np.int16)); print('num',i+1,round(len(y)/sr,2))
