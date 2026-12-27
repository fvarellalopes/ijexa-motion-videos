import sys;sys.path.insert(0,sys.path[0])
from base import *
from tempo import fluxo
from grade import fase,S16
W='/caminho/compartilhado/prototipo-ijexa/sons/';BAR=10/3;N=2560000
A=le(W+'web/trilha-a-atabaques.mp3',2);B=le(OUT+'web/trilha-a-forte.mp3',2);print('amostras dos MP3',len(A),len(B))
oa,ob=[fluxo(q[24000:24000+N].mean(1)) for q in(A,B)]
df=[]
for k in range(0,16,2):
    i=int(k*BAR*1000);j=min(i+6667,len(oa));df.append(round(float(fase(ob,i,j)[0]-fase(oa,i,j)[0]),1))
print('1) grade: forte menos calma, por 2 compassos (ms)',df)
n=1<<17;c=np.fft.irfft(np.fft.rfft(ob,n)*np.conj(np.fft.rfft(oa,n)),n);l=np.r_[c[-900:],c[:901]];o=l.argsort()[::-1];vis=[]
for i in o:
    if all(abs(i-q)>40 for q in vis):vis.append(i)
    if len(vis)>4:break
print('2) correlacao dos ataques: melhores atrasos (ms)',[(int(i-900),round(float(l[i]/l.max()),2)) for i in vis])
def atq(x,b,k):   # instante do ataque do 1o tempo de cada compasso
    y=filt(x[24000:].mean(1)[:,None],b,'bp')[:,0];i=int((k*BAR+.0403-.045)*SR);e=np.sqrt(uniform_filter1d(y[max(i,0):i+int(.1*SR)]**2,96));d=e[96:]-e[:-96];return (max(i,0)+d.argmax()+48)/SR-k*BAR
for nm,b in(('grave/medio 80-500',[80,500]),('medio 300-3000',[300,3000])):
    ta=[atq(A,b,k)*1000 for k in range(16)];tb=[atq(B,b,k)*1000 for k in range(16)];q=np.array(tb)-ta;print('3) ataque do 1o tempo',nm,'calma',np.round(ta).astype(int).tolist(),'forte',np.round(tb).astype(int).tolist(),'dif mediana %.1f'%np.median(q))
for nome,x,n_ in(('trilha-a-forte',le(OUT+'wav/trilha-a-forte.wav',2),N),('aura',le(OUT+'wav/aura.wav',2),8*SR)):
    d=np.r_[x,x].mean(1);j=abs(np.diff(d));m=le(OUT+'web/'+nome+'.mp3',2);w=2400;nv=[dB(d[c-w:c+w].std()) for c in range(SR,n_-SR,w)]
    print('volta',nome,len(x)/SR,'salto na emenda %.5f (p99,9 %.5f)'%(j[n_-3:n_+3].max(),np.percentile(j,99.9)),'nivel ±50 ms %.1f (faixa p5 %.1f a p95 %.1f)'%(dB(d[n_-w:n_+w].std()),*np.percentile(nv,[5,95])),'sobra repetida no mp3, erro %.0f dB'%dB((m[12000:36000]-m[12000+n_:36000+n_]).std()/m.std()))
    if n_==N:
        e=np.log(np.sqrt((d[:len(d)//48*48].reshape(-1,48)**2).mean(1))+3e-3);T=n_/48;b=3333;print('  semelhanca compasso x seguinte (3o e 4o cruzam a emenda)',[round(float(np.corrcoef(e[int(T+k*BAR*1000):][:b],e[int(T+(k+1)*BAR*1000):][:b])[0,1]),2) for k in range(-3,3)])
for s in('selo-1','selo-2'):
    x=le(OUT+'web/'+s+'.mp3',2);print(s,'atraso do ataque no MP3 %.1f ms'%(1e3*np.argmax(abs(x).max(1)>.12*abs(x).max())/SR))
    for nm,f,t in(('grave<180',180,'lp'),('brilho 200-1500',[200,1500],'bp'),('contas>3k',3000,'hp')):
        y=filt(x,f,t,3);print('  ',nm.ljust(16),[int(round(dB(y[int(i*.1*SR):int((i+1)*.1*SR)].std()))) for i in list(range(16))+[20,25,30]])
y=le(OUT+'web/trilha-a-forte.mp3',2);print('forte por faixa',[round(float(dB(filt(y,f,t,3).std())),1) for f,t in((180,'lp'),([200,1500],'bp'),(3000,'hp'))])
