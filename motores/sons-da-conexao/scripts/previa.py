import sys;sys.path.insert(0,sys.path[0])
from base import *
W='/caminho/compartilhado/prototipo-ijexa/sons/';sel=sys.argv[1]
a=le(W+'web/trilha-a-atabaques.mp3',2)[24000:];f=le(OUT+'web/trilha-a-forte.mp3',2)[24000:];s=le(OUT+'web/'+sel+'.mp3',2)
T=26;n=T*SR;t=np.arange(n)/SR;S=.0403+3*10/3   # 1o tempo do 4o compasso
v=np.interp(t,[8,9.5,S+10,S+11.5],[0,1,1,0]);y=a[:n]*np.cos(v*pi/2)[:,None]+f[:n]*np.sin(v*pi/2)[:,None];i=round(S*SR);y[i:i+len(s)]+=s
y*=np.interp(t,[0,.05,T-1.5,T],[0,1,1,0])[:,None];p=dB(abs(y).max());y*=10**((min(-3.6-p,0))/20);print('pico da soma %.1f, ganho comum %.1f dB; selo em %.3f s'%(p,min(-3.6-p,0),S))
wavfile.write('/tmp/cx-p.wav',SR,y.astype(np.float32));subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/cx-p.wav','-c:a','libmp3lame','-b:a','160k','-map_metadata','-1',OUT+'previa-conexao.mp3'],check=True)
m=le(OUT+'previa-conexao.mp3',2);print('previa %.2f s %.0f KB pico %.1f'%(len(m)/SR,os.path.getsize(OUT+'previa-conexao.mp3')/1e3,dB(abs(m).max())),'nivel/s',[int(round(dB(m[j*SR:(j+1)*SR].std()))) for j in range(T)])
