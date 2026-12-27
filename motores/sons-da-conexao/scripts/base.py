import sys,os,subprocess
from math import pi
sys.path.insert(0,'/caminho/do/projeto/sons-site-2512/scripts')
from eventos import le,SR
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,sosfiltfilt,lfilter,resample_poly
from scipy.ndimage import minimum_filter1d,uniform_filter1d
OUT='/caminho/compartilhado/prototipo-ijexa/sons/conexao/'
for d in('web','wav'):os.makedirs(OUT+d,exist_ok=True)
dB=lambda v:20*np.log10(v+1e-12)
def biq(x,f,db,tipo,Q=.7):
    A=10**(db/40);w=2*pi*f/SR;c=np.cos(w);al=np.sin(w)/2/Q;q=2*A**.5*al
    if tipo=='pk':b,a=[1+al*A,-2*c,1-al*A],[1+al/A,-2*c,1-al/A]
    else:b,a=[A*((A+1)-(A-1)*c+q),2*A*((A-1)-(A+1)*c),A*((A+1)-(A-1)*c-q)],[(A+1)+(A-1)*c+q,-2*((A-1)+(A+1)*c),(A+1)+(A-1)*c-q]
    return lfilter(np.array(b)/a[0],np.array(a)/a[0],x,axis=0)
def filt(x,f,t,o=2):return sosfilt(butter(o,f,t,fs=SR,output='sos'),x,axis=0)
def lufs(y,tmp):
    wavfile.write(tmp,SR,y.astype(np.float32));r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',tmp,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float(r.split('Summary')[1].split('I:')[1].split()[0])
def limita(y,teto,circ=False):
    T=10**(teto/20);z=np.tile(y,(3,1)) if circ else y;m=abs(z).max(1);g=np.minimum(1,T/np.maximum(m,1e-9));g=uniform_filter1d(minimum_filter1d(g,481),241)
    print("  limitador: >1 dB em %.1f%% do tempo, >3 dB em %.1f%%, maximo %.1f dB"%(100*(g<.891).mean(),100*(g<.708).mean(),-dB(g.min())))
    z=z*g[:,None];return z[len(y):2*len(y)] if circ else z
def salva(nome,wav,web,enc):
    t='/tmp/cx-%s.wav'%nome
    wavfile.write(t,SR,wav.astype(np.float32));subprocess.run(['ffmpeg','-y','-v','error','-i',t,'-c:a','pcm_s24le',OUT+'wav/'+nome+'.wav'],check=True)
    wavfile.write(t,SR,web.astype(np.float32));subprocess.run(['ffmpeg','-y','-v','error','-i',t,'-c:a','libmp3lame',*enc,'-map_metadata','-1',OUT+'web/'+nome+'.mp3'],check=True);os.remove(t)
    m=le(OUT+'web/'+nome+'.mp3',2);print(nome,'%.3f s wav, mp3 %.3f s %.1f KB, pico wav %.1f mp3 %.1f'%(len(wav)/SR,len(m)/SR,os.path.getsize(OUT+'web/'+nome+'.mp3')/1000,dB(abs(wav).max()),dB(abs(m).max())))
