"""Narração natural (OpenRouter, fish-audio/s3-pro:free, voz do locutor): texto corrido, sem direção de voz e sem acelerar.
python3 audio/gera3.py [grupo|fala ...]  -> audio/voz3/<nome>-<tomada>.wav"""
import json,sys,time,wave,urllib.request,urllib.error,threading
from concurrent.futures import ThreadPoolExecutor
K='/caminho/da/chave/OPENROUTER_API_KEY'
VOZ='ID_DA_VOZ'; SR=44100
F=json.load(open('audio/falas.json')); T={f'{k}{i+1}':t for k,v in F.items() for i,t in enumerate(v)}; T.update(json.load(open('audio/falas-tiktok.json')))
# cada roteiro é lido inteiro, de uma vez, para a entonação ligar uma frase na outra
G={'v1':'cor1 cor2 cor3 cor4 cor5 cor6 cor9 cor7 cor8','v1-loja':'cor1 cor2 cor3 cor4 cor5 cor6 cor9 cor7 tk1',
'v2':'pistas1 oxo1 oxo2 oxo3 oxo4 pistas6','v2-loja':'pistas1 oxo1 oxo2 oxo3 oxo4 tk2',
'v3':'rosas1 rosas2 rosas3 rosas4 rosas5','v3-loja':'rosas1 rosas2 rosas3 rosas4 tk3',
'v4':'caixa1 caixa2 caixa3 caixa4 caixa5 caixa6','v4-loja':'caixa1 caixa2 caixa3 tk6 caixa5 tk4',
'v5':'cab1 cab2 cab3 cab4 cab5 cab6 ouro7','v5-loja':'cab1 cab2 cab3 cab4 cab5 cab6 tk5'}
G={k:v.split() for k,v in G.items()}
tr=threading.Lock(); ult=[0.]
def pede(nome,texto):
    b={'model':'fish-audio/s3-pro:free','input':texto,'voice':VOZ,'response_format':'pcm'}
    for k in range(4):
        with tr: d=max(0,ult[0]+3.2-time.time()); time.sleep(d); ult[0]=time.time()   # limite: 20 pedidos por minuto
        try:
            r=urllib.request.Request('https://openrouter.ai/api/v1/audio/speech',json.dumps(b).encode(),{'Authorization':'Bearer '+open(K).read().strip(),'Content-Type':'application/json'})
            with urllib.request.urlopen(r,timeout=90) as x: tipo=x.headers.get('Content-Type'); d=x.read()
            w=wave.open(f'audio/voz3/{nome}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d); w.close(); return nome,tipo,round(len(d)/2/SR,2)
        except urllib.error.HTTPError as e: err=(e.code,e.read()[:200])
        except Exception as e: err=repr(e)[:120]
    return nome,'ERRO',err
if __name__=='__main__':
    J=[]
    for n in sys.argv[1:] or G:
        n,_,tom=n.partition(':'); tom=tom or 'abc'
        J+=[(f'{n}-{r}','\n'.join(T[i] for i in G[n]) if n in G else T[n]) for r in tom]
    with ThreadPoolExecutor(6) as e:
        for r in e.map(lambda j:pede(*j),J): print(*r,flush=True)
