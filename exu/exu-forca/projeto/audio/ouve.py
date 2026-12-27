"""Confere a narração com um modelo gratuito que ouve áudio (OpenRouter). Não substitui o ouvido. python3 audio/ouve.py mul-a ..."""
import sys,json,base64,subprocess,urllib.request
from concurrent.futures import ThreadPoolExecutor as TP
K='/caminho/da/chave/OPENROUTER_API_KEY'
def um(n):
    p=n if n.endswith('.wav') else f'audio/voz3/{n}.wav'; d=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','wav','-'],capture_output=True).stdout
    b={'model':'nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free','temperature':0,'max_tokens':3000,'messages':[{'role':'user','content':[{'type':'text','text':'Transcreva exatamente o que é dito neste áudio, em português do Brasil. Responda só com a transcrição.'},{'type':'input_audio','input_audio':{'data':base64.b64encode(d).decode(),'format':'wav'}}]}]}
    for _ in range(3):
        try:
            r=urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',json.dumps(b).encode(),{'Authorization':'Bearer '+open(K).read().strip(),'Content-Type':'application/json'}); j=json.load(urllib.request.urlopen(r,timeout=45)); return n,(j['choices'][0]['message'].get('content') or '').strip()
        except Exception as e: x=repr(e)[:150]
    return n,'ERRO '+x
with TP(8) as p:
    for r in p.map(um,sys.argv[1:]): print(*r,sep=' | ',flush=True)
