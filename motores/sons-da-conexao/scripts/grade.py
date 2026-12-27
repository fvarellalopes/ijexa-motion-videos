# fase da semicolcheia (104,167 ms) ao longo do tempo e perfil do compasso
import sys;sys.path.insert(0,sys.path[0])
from tempo import *
S16=10/3/32*1000
def fase(o,a,b,P=S16):
    t=np.arange(a,b);z=(o[a:b]*np.exp(-2j*np.pi*t/P)).sum();return (-np.angle(z)/2/np.pi*P)%P, abs(z)/abs(o[a:b]).sum()
if __name__=='__main__':
  for p in sys.argv[1:]:
    x=le(p)[:,0];o=fluxo(x);T=len(o)
    f=[fase(o,a,min(a+5000,T)) for a in range(0,T-4000,5000)];print('\n',p,'\n fase ms por 5 s',[round(float(q[0]),1) for q in f],'clareza',round(float(np.mean([q[1] for q in f])),2))
    g=fase(o,0,T)[0];print(' fase media %.1f ms'%g)
    for nome,b in(('grave',((50,140),)),('medio',((200,900),)),('agudo',((1500,7000),))):
        y=sosfilt(butter(2,b[0],'bp',fs=SR,output='sos'),x);e=np.sqrt((y[:len(y)//48*48].reshape(-1,48)**2).mean(1));c=np.r_[0,e.cumsum()]
        fx=fluxo(x,bandas=b);fx-=fx.min();pr=np.zeros(32);n=0
        k=0
        while g+(k+1)*S16+30<T:
            i=int(g+k*S16);pr[k%32]+=fx[max(0,i-12):i+25].max()*e[i:i+60].mean();k+=1
        pr/=pr.max();print(' ',nome,' '.join('%3d'%(100*v) for v in pr))
