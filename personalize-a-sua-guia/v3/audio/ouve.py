"""Confere cada leitura em pedaços (frases 1-4, 5-7, 8-9) com um modelo gratuito que ouve. Não substitui o ouvido."""
import sys,json,base64,subprocess,urllib.request,re,unicodedata
from concurrent.futures import ThreadPoolExecutor as TP
K='/caminho/da/chave/OPENROUTER_API_KEY'
C=json.load(open('audio/voz/cortes.json'))
def um(j):
    n,a,z=j; d=subprocess.run(['ffmpeg','-v','error','-ss',str(max(0,a-.15)),'-to',str(z+.2),'-i',f'audio/voz/{n}.wav','-ac','1','-ar','16000','-f','wav','-'],capture_output=True).stdout
    b={'model':'nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free','temperature':0,'max_tokens':1500,'reasoning':{'enabled':False},'messages':[{'role':'user','content':[{'type':'text','text':'Transcreva exatamente o que é dito neste áudio, em português do Brasil. Responda só com a transcrição.'},{'type':'input_audio','input_audio':{'data':base64.b64encode(d).decode(),'format':'wav'}}]}]}
    x=''
    for _ in range(3):
        try:
            r=urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',json.dumps(b).encode(),{'Authorization':'Bearer '+open(K).read().strip(),'Content-Type':'application/json'}); x=(json.load(urllib.request.urlopen(r,timeout=30))['choices'][0]['message'].get('content') or '').strip()
            if x: return n,x
        except Exception as e: x='ERRO '+repr(e)[:100]
    return n,x
J=[]
for n in sys.argv[1:]:
    c=C[n]; J+=[(n,c[a]['a'],c[z]['b']) for a,z in(('1a','1c'),('2a','2c'),('3a','4b'),('5a','5c'),('6a','6c'),('7a','7d'),('8a','8c'),('9a','10a'),('11a','11b'))]
with TP(8) as p:
    for r in p.map(um,J): print(*r,sep=' | ',flush=True)
