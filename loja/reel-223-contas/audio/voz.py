"""Narração do reel das 223 contas (OpenRouter, modelo gratuito, voz do locutor). python3 voz.py a b c"""
import json,sys,time,wave,urllib.request,os
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
K='/caminho/da/chave/OPENROUTER_API_KEY'
T="""Duzentas e vinte e três contas de vidro.
Foi tudo o que a escavação encontrou de pessoal, junto aos restos mortais.

Rio de Janeiro. Cemitério dos Pretos Novos.
De mil setecentos e sessenta e nove a mil oitocentos e trinta, ali foram enterrados africanos que morriam depois da chegada, antes de serem vendidos.

O lugar reapareceu em mil novecentos e noventa e seis, na reforma de uma casa.

As contas eram pequenas, simples. Muitas, brancas.
Para os pesquisadores, o que valia mais teria sido tirado antes.

Não sabemos de quem eram.
Sabemos que alguém as guardou durante a travessia.

Você já conhecia essa história?"""
def pede(n):
    i=ord(n)-97;time.sleep(3.3*i)
    for k in range(3):
        try:
            r=urllib.request.Request('https://openrouter.ai/api/v1/audio/speech',json.dumps({'model':'fish-audio/s3-pro:free','input':T,'voice':'ID_DA_VOZ','response_format':'pcm'}).encode(),{'Authorization':'Bearer '+open(K).read().strip(),'Content-Type':'application/json'})
            d=urllib.request.urlopen(r,timeout=90).read();w=wave.open(n+'.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(44100);w.writeframes(d);w.close();return n,round(len(d)/88200,2)
        except urllib.error.HTTPError as e:x=(e.code,e.read()[:150])
        except Exception as e:x=repr(e)[:120]
        time.sleep(4)
    return n,x
with ThreadPoolExecutor(4) as e:
    for r in e.map(pede,sys.argv[1:]):print(*r)
