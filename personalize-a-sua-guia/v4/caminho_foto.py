"""Centro do fio na foto da loja (quadro 5): parte de pontos marcados à mão e ajusta pelo meio das contas."""
import json,numpy as np
from PIL import Image,ImageDraw
from scipy.interpolate import splprep,splev
from scipy.ndimage import map_coordinates,gaussian_filter1d
im=Image.open('../fotos/guia-premium-exu-tranca-ruas__5.jpg').convert('RGB'); a=np.asarray(im,float); esc=1-np.clip((a.min(2)-90)/110,0,1)
P=[(411,47),(445,53),(470,80),(478,130),(483,190),(486,250),(488,310),(489,370),(481,428),(455,470),(420,494),(386,500),(345,490),(308,465),(283,425),(274,385),(273,340),(268,290),(268,230),(262,192),(236,165),(205,149),(178,148),(152,165),(146,195),(155,225),(172,265),(186,305),(196,345),(206,390),(208,435),(195,470),(170,490),(145,500),(119,503),(90,499),(60,487),(40,463),(32,425),(32,380),(38,330),(50,280),(59,225),(70,170),(92,120),(125,90),(160,77),(195,73),(225,76),(255,90),(280,112),(294,143),(300,170),(310,215),(318,270),(321,330),(330,385),(355,410),(390,405),(416,375),(419,345),(409,295),(396,240),(375,190),(358,145),(353,95),(362,65),(377,48)]
p=np.array(P,float)*1030/520
def curva(p,n):
    q=np.r_[p,p[:1]]; t,_=splprep(q.T,s=0,per=1); u=np.linspace(0,1,6001); c=np.array(splev(u,t)).T; d=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; s=np.linspace(0,d[-1],n+1)[:-1]; return np.c_[np.interp(s,d,c[:,0]),np.interp(s,d,c[:,1])],d[-1]
N=900
for r in range(6):
    c,L=curva(p if r==0 else c[::6],N); g=np.roll(c,-3,0)-np.roll(c,3,0); g/=np.hypot(*g.T)[:,None]; n=np.c_[-g[:,1],g[:,0]]; w=np.arange(-16,17); X=c[:,None]+n[:,None]*w[None,:,None]
    m=map_coordinates(esc,[X[...,1],X[...,0]],order=1,mode='nearest'); d=(m*w).sum(1)/(m.sum(1)+1e-6); d=np.where(m.sum(1)>5,d,0); d=gaussian_filter1d(d,7,mode='wrap'); c=c+n*d[:,None]*.8
c,L=curva(c[::3],N)
i0=int(np.argmin(np.hypot(*(c-np.array([411,47])*1030/520).T))); im_=int(np.argmin(np.hypot(*(c-np.array([119,503])*1030/520).T)))
print('comprimento px',L,'metade',(im_-i0)%N,'desvio final',np.abs(d).max().round(2))
json.dump({'p':np.roll(c,-i0,0).round(2).tolist(),'meio':(im_-i0)%N,'L':L},open('src/foto5.json','w'))
v=im.copy(); D=ImageDraw.Draw(v); D.line([tuple(x) for x in c]+[tuple(c[0])],fill=(0,170,255),width=3); v.save('/tmp/mj/ov2.jpg')
