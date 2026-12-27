# uso: exu_final.py BASE(pasta) VIDEO SAIDA [amostra]
import sys, subprocess, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter
B,V,O=sys.argv[1:4]; W,H=1080,1920; k=H/1500; q=704/1080
s=Image.open(B+'/quadro-inicial.png').convert('RGB').resize((W,H),Image.LANCZOS)
mk=Image.new('L',(W,H),0); D=ImageDraw.Draw(mk)
def path(p,w):
    p=[(x*k,y*k) for x,y in p]; D.line(p,fill=255,width=int(2*w*k),joint='curve')
    for x,y in p: D.ellipse((x-w*k,y-w*k,x+w*k,y+w*k),fill=255)
path([(300,520),(297,535),(280,580),(268,630)],19)
path([(258,655),(254,680),(251,740),(253,800),(260,850),(270,905),(279,950),(284,975),(300,1040),(320,1100),(345,1160),(390,1208),(431,1212),(474,1195),(505,1165),(525,1120),(538,1085),(549,1035),(558,980)],21)
path([(577,915),(590,835),(600,758),(600,685),(580,615),(551,558),(523,512)],28)
for b in [(240,958,324,1088),(516,1100,574,1242),(388,1196,474,1366)]: D.rectangle([v*k for v in b],fill=255)
mk=mk.filter(ImageFilter.GaussianBlur(4)); ov=s.convert('RGBA'); ov.putalpha(mk)
raw=subprocess.run(['ffmpeg','-v','error','-i',V,'-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
F=np.frombuffer(raw,np.uint8).reshape(-1,1248,704).astype(np.float32)
S=np.asarray(s.convert('L').resize((704,1248),Image.LANCZOS)).astype(np.float32)
def shift(a,b):
    a=a-a.mean(); b=b-b.mean(); w=np.hanning(a.shape[0])[:,None]*np.hanning(a.shape[1])
    X=np.fft.fft2(a*w)*np.conj(np.fft.fft2(b*w)); r=np.fft.ifft2(X/(abs(X)**.7+1e-3)).real
    h,l=r.shape; y,x=np.unravel_index(r.argmax(),r.shape)
    def sub(m,c,p): d=m-2*c+p; return 0 if d==0 else .5*(m-p)/d
    dx=x+sub(r[y,x-1],r[y,x],r[y,(x+1)%l]); dy=y+sub(r[y-1,x],r[y,x],r[(y+1)%h,x])
    return dx-l*(x>l//2), dy-h*(y>h//2)
Wn=[(290,400,150,150),(370,470,130,130),(430,470,130,130),(240,520,110,160),(480,560,120,180),(500,700,110,180),(215,640,100,180),(235,800,110,180),(470,860,110,180),(360,700,140,200),(290,960,150,150),(430,960,150,150),(360,1050,130,170)]
def fit(A,R):   # A ~ R transformado: p' = z*p + t
    P=[];Q=[]
    for cx,cy,w,h in Wn:
        a,b,c,e=cy-h//2,cy+h//2,cx-w//2,cx+w//2; dx,dy=shift(A[a:b,c:e],R[a:b,c:e]); P.append((cx,cy)); Q.append((cx+dx,cy+dy))
    P=np.array(P,float);Q=np.array(Q,float);w=np.ones(len(P))
    for _ in range(12):
        pm=(w[:,None]*P).sum(0)/w.sum(); qm=(w[:,None]*Q).sum(0)/w.sum()
        z=(w[:,None]*(P-pm)*(Q-qm)).sum()/(w[:,None]*(P-pm)**2).sum(); t=qm-z*pm
        e=np.hypot(*(Q-z*P-t).T); w=1/(1+(e/1.5)**2)
    return z,t[0],t[1],np.median(e)
z0,x0,y0,e0=fit(F[0],S)
# refina com a foto ja transformada
for _ in range(3):
    im=Image.fromarray(S.astype('uint8')).transform((704,1248),Image.AFFINE,(1/z0,0,-x0/z0,0,1/z0,-y0/z0),Image.BICUBIC)
    z,x,y,e0=fit(F[0],np.asarray(im).astype(np.float32)); z0,x0,y0=z*z0,z*x0+x,z*y0+y
def track(i): return fit(F[i],F[0])
def frame(a):
    i,rgb,(z,x,y)=a; Z=z*z0; X=z*x0+x; Y=z*y0+y
    m=ov.transform((W,H),Image.AFFINE,(1/Z,0,-X/q/Z,0,1/Z,-Y/q/Z),Image.BICUBIC)
    im=Image.frombytes('RGB',(704,1248),rgb).resize((W,H),Image.LANCZOS); im.paste(m,(0,0),m); return im.tobytes()
if __name__=='__main__':
    print('foto->quadro0',z0,x0,y0,'erro',e0,flush=True)
    with Pool(8) as p:
        T=np.array(p.map(track,range(len(F))))
        g=np.exp(-.5*(np.arange(-6,7)/2.2)**2); g/=g.sum()
        C=np.stack([np.convolve(np.pad(T[:,j],6,mode='edge'),g,'valid') for j in range(3)],1)
        print('deriva z',C[:,0].min(),C[:,0].max(),'x',C[:,1].min(),C[:,1].max(),'y',C[:,2].min(),C[:,2].max(),'erro',np.percentile(T[:,3],[50,95]),'tremor',abs(T[:,1:3]-C[:,1:3]).max(0),flush=True)
        c=subprocess.run(['ffmpeg','-v','error','-i',V,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; n=704*1248*3
        e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-an','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',O],stdin=subprocess.PIPE)
        for r in p.imap(frame,((i,c[i*n:(i+1)*n],C[i]) for i in range(len(F))),chunksize=4): e.stdin.write(r)
        e.stdin.close(); print('ffmpeg',e.wait())
