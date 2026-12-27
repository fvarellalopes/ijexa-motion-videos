"""Confere cada vídeo do TikTok Shop: OCR a cada 0,5 s à procura de contato + folha visual. python3 revisa.py arquivo folha.jpg"""
import sys,subprocess,re,tempfile,glob,os
from PIL import Image
f,folha=sys.argv[1:]; R=re.compile(r'whats|direct|direto|zap|92000|9200|contasdeijexa|\.com|www|@|\(?\b\d{2}\)?\s?9\d{3}|site|instagram',re.I)
with tempfile.TemporaryDirectory() as d:
    subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','fps=2,scale=810:-1',f'{d}/%03d.png'],check=True); q=sorted(glob.glob(d+'/*.png')); ach=[]; tx=[]
    from concurrent.futures import ThreadPoolExecutor
    le=lambda p:' '.join(subprocess.run(['tesseract',p,'-','-l','por','--psm','11'],capture_output=True,text=True,env={**os.environ,'OMP_THREAD_LIMIT':'1'}).stdout.split())
    for i,t in enumerate(ThreadPoolExecutor(3).map(le,q)):
        tx.append(t)
        if R.search(t): ach.append((i/2,t[:160]))
    s=q[::2]; c=8; S=Image.new('RGB',(c*250,-(-len(s)//c)*446))
    for i,p in enumerate(s): S.paste(Image.open(p).resize((248,441)),(i%c*250,i//c*446))
    S.save(folha,quality=90)
print(f.split('/')[-1],len(q),'quadros | contato achado:',ach or 'nenhum'); print('   fim:',tx[-2][:200])
