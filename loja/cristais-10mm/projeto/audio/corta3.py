"""Acha onde cada fala começa e termina dentro da leitura inteira (palavras + silêncio). python3 corta3.py arquivos -> voz3/cortes.json"""
import sys,json,re,os,unicodedata,difflib
import numpy as np
from faster_whisper import WhisperModel
from scipy.io import wavfile
from scipy.signal import resample_poly
sys.path.insert(0,'audio'); from gera3 import G,T
m=WhisperModel('/caminho/compartilhado/ijexa-videos-nov18/producao-motion/qa/whisper-base',device='cpu',compute_type='int8',cpu_threads=3)
nz=lambda s:[w for w in re.sub(r'[^a-z0-9 ]',' ',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode()).split()]
P='audio/voz3/cortes.json'; C=json.load(open(P)) if os.path.exists(P) else {}
for a in sys.argv[1:]:
    if os.path.basename(a)[:-4] in C: continue
    k=os.path.basename(a)[:-4]; g=k.rsplit('-',1)[0]; ids=G.get(g,[g]); sr,x=wavfile.read(a); x=x/32768.
    s,_=m.transcribe(resample_poly(x,160,441).astype(np.float32),language='pt',beam_size=5,word_timestamps=True,condition_on_previous_text=False)
    W=[(q,w.start,w.end) for z in s for w in z.words for q in nz(w.word)]; E=[(q,i) for i,n in enumerate(ids) for q in nz(T[n])]
    mt=difflib.SequenceMatcher(None,[e[0] for e in E],[w[0] for w in W],autojunk=False); mp={}
    for tag,i1,i2,j1,j2 in mt.get_opcodes():
        for i in range(i1,i2):
            if j2>j1: mp[i]=j1+(i-i1)*(j2-j1)//(i2-i1)
    h=int(.01*sr); e=20*np.log10(np.sqrt(np.convolve(x**2,np.ones(2*h)/(2*h),'same')[::h])+1e-6); lim=e.max()-38
    ini=[min([W[mp[i]][1] for i in range(len(E)) if E[i][1]==n and i in mp],default=None) for n in range(len(ids))]; fim=[max([W[mp[i]][2] for i in range(len(E)) if E[i][1]==n and i in mp],default=None) for n in range(len(ids))]
    # corte = meio do maior silêncio perto da fronteira
    cor=[0.]
    for n in range(1,len(ids)):
        if fim[n-1] is None or ini[n] is None: cor.append(None); continue
        p=int((fim[n-1]-.35)*100); q=int((ini[n]+.35)*100); z=e[max(0,p):q]<lim; best=(0,0); r=0
        for i,b in enumerate(list(z)+[False]):
            if b: r+=1
            else: best=max(best,(r,i-r)); r=0
        cor.append((max(0,p)+best[1]+best[0]/2)/100 if best[0]>4 else None)
    cor.append(len(x)/sr); L={}
    for n,i in enumerate(ids):
        if cor[n] is None or cor[n+1] is None: L[i]=None; continue
        v=np.where(e[int(cor[n]*100):int(cor[n+1]*100)]>lim)[0]; L[i]=[round(cor[n]+v[0]/100,3),round(cor[n]+v[-1]/100,3)]
    C[k]=dict(falas=L,texto=' '.join(w[0] for w in W),igual=round(mt.ratio(),2),nota=round(float(np.median(e[e>lim])),1))
    print(k,C[k]['igual'],{i:(round(v[1]-v[0],2) if v else None) for i,v in L.items()},'|',C[k]['texto'],flush=True)
    json.dump(C,open(P,'w'),ensure_ascii=False,indent=0)
