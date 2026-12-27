"""Leitura inteira do roteiro, de uma vez (OpenRouter, modelo gratuito, voz do locutor). python3 audio/gera4.py loja:abcd whats:abcd"""
import json,sys,time,wave,urllib.request,urllib.error,threading
from concurrent.futures import ThreadPoolExecutor
K='/caminho/da/chave/OPENROUTER_API_KEY'
VOZ='ID_DA_VOZ'; SR=44100; D=json.load(open('audio/falas.json')); tr=threading.Lock(); ult=[0.]
def pede(nome,texto):
    b={'model':'fish-audio/s3-pro:free','input':texto,'voice':VOZ,'response_format':'pcm'}; err=''
    for k in range(4):
        with tr: d=max(0,ult[0]+3.2-time.time()); time.sleep(d); ult[0]=time.time()
        try:
            r=urllib.request.Request('https://openrouter.ai/api/v1/audio/speech',json.dumps(b).encode(),{'Authorization':'Bearer '+open(K).read().strip(),'Content-Type':'application/json'})
            with urllib.request.urlopen(r,timeout=100) as x: d=x.read()
            w=wave.open(f'audio/voz3/{nome}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d); w.close(); return nome,round(len(d)/2/SR,2)
        except urllib.error.HTTPError as e: err=(e.code,e.read()[:200])
        except Exception as e: err=repr(e)[:120]
    return nome,'ERRO',err
if __name__=='__main__':
    J=[]
    for n in sys.argv[1:]:
        v,_,t=n.partition(':'); J+=[(f'{v}-{r}','\n'.join(' '.join(f) for f in D['falas']+[D[v]])) for r in t]
    with ThreadPoolExecutor(6) as e:
        for r in e.map(lambda j:pede(*j),J): print(*r,flush=True)
