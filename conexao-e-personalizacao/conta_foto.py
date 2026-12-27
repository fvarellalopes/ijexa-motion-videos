import json,numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter1d
F=json.load(open('src/foto5.json')); p=np.array(F['p']); N=len(p); L=F['L']; K=5700
u=np.arange(K)/K*N; q=np.vstack([p,p[:1]]); c=np.c_[np.interp(u,np.arange(N+1),q[:,0]),np.interp(u,np.arange(N+1),q[:,1])]
g=np.roll(c,-9,0)-np.roll(c,9,0); g/=np.hypot(*g.T)[:,None]; n=np.c_[-g[:,1],g[:,0]]
im=np.asarray(Image.open('../fotos/guia-premium-exu-tranca-ruas__5.jpg').convert('RGB'),float); w=np.arange(-13,14)
S=np.stack([map_coordinates(im[...,k],[(c[:,None,1]+n[:,None,1]*w),(c[:,None,0]+n[:,None,0]*w)],order=1) for k in range(3)],-1)
r,gg,b=S[...,0],S[...,1],S[...,2]
ouro=((r>120)&(gg>80)&(r-b>60)&(gg/r>.55)).mean(1); verm=((r>90)&(gg/r<.42)).mean(1); 
ouro=gaussian_filter1d(ouro,5,mode='wrap'); verm=gaussian_filter1d(verm,5,mode='wrap')
def seg(x,l):
    o=x>l; i=np.flatnonzero(np.diff(np.r_[0,o.astype(int),0])); return [(a,z) for a,z in zip(i[::2],i[1::2]) if z-a>12]
E=[(a,z,'O') for a,z in seg(ouro,.33)]+[(a,z,'V') for a,z in seg(verm,.33)]; E.sort(); ult=None; out=[]
for a,z,k in E:
    if ult is not None: out.append(f'{(a-ult)/28.4:.1f}p')
    out.append(f'{k}{(z-a)/28.4:.1f}@{(a+z)//2}'); ult=z
json.dump({'O':[round((a+z)/2/K,5) for a,z,k in E if k=='O' and z-a<45],'V':[round((a+z)/2/K,5) for a,z,k in E if k=='V']},open('src/marcas5.json','w'))
