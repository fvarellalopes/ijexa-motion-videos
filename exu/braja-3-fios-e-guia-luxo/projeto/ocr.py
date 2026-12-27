"""lê o texto dos quadros finais, compara com o esperado e procura contato externo. python3 ocr.py nome [--loja]"""
import subprocess,sys,os,re,unicodedata
import numpy as np
from concurrent.futures import ThreadPoolExecutor as T
from PIL import Image
import motor,videos as V
loja='--loja' in sys.argv; k=sys.argv[1]; motor.LOJA=loja
V.Foto=V.Percurso=V.Brilho=lambda *a,**q: None
E=[]; X,Y=V.Texto,V.Fecho
def _t(a,z,l,*r,**q): E.append(((max(a,0)*.35+z*.65),l)); return X(a,z,l,*r,**q)
def _f(a,l,*r,**q): E.append((None,list(l)+list(('Toque no link abaixo','loja Contas de Ijexá no TikTok Shop') if loja else ('(46) 92000-2084','contasdeijexa.com.br')))); return Y(a,l,*r,**q)
V.Texto,V.Fecho=_t,_f
v,_=V.TODOS[k]()
f=f"../entrega/{'tiktok-shop' if loja else 'whatsapp'}/{v.nome}{'-tiktok-shop' if loja else '-whatsapp'}.mp4"
def le(im):
    p=f'/var/tmp/ocr-{os.getpid()}-{id(im)}.png'; Image.fromarray(im).save(p)
    s=subprocess.run(['tesseract',p,'-','-l','por','--psm','11'],capture_output=True,text=True,env=dict(os.environ,OMP_THREAD_LIMIT='1')).stdout; os.remove(p); return ' '.join(s.split())
def um(t):
    r=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',f'{t:.2f}','-i',f,'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
    a=np.frombuffer(r,np.uint8).reshape(1920,1080,3).astype(int); R,G,B=a[...,0],a[...,1],a[...,2]
    claro=((R>235)&(G>225)&(B>205))|((abs(R-250)<22)&(abs(G-205)<26)&(abs(B-95)<45)); esc=(R<90)&(G<60)&(B<65)|((R>150)&(G<50)&(B<70))
    ouro=(abs(R-255)<14)&(abs(G-205)<14)&(abs(B-96)<22); y=np.where(ouro.sum(1)>420)[0]; bot=[]
    if len(y)>60: q=a[y[0]:y[-1],240:840].astype(np.uint8); bot=[le(np.asarray(Image.fromarray(q).convert('L').point(lambda p:255 if p>120 else 0)))]
    return bot+[le(np.where(m,0,255).astype(np.uint8)) for m in(claro,esc)]+[le(a.astype(np.uint8)[::1,::1])]
ts=[v.dur-.35 if t is None else t for t,l in E]; esp=[' '.join(l).replace('*','') for t,l in E]
with T(2) as p: r=list(p.map(um,ts))
n=lambda s:unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode()
tot=n(' '.join(' '.join(x) for x in r))
print('==',os.path.basename(f))
for t,e,x in zip(ts,esp,r):
    q=n(' '.join(x)); falta=[w for w in re.findall(r'\w+',n(e)) if w not in q]; print(f'  {t:5.1f}s esperado "{e}" | faltou ler: {falta or "nada"}')
print('  fecho:',' / '.join(r[-1])[:260]); print('  contato externo:',sorted(set(re.findall(r'whats\w*|92000|\S*\.com\S*|@\w+|direct|instagram',tot))) or 'nenhum')
