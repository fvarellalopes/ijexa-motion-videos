"""Leitura inteira do roteiro, de uma vez, com cada frase na sua linha (pausa e ponto final de verdade) e um pouco mais devagar. python3 audio/gera2.py nome:velocidade ..."""
import json,sys,time,wave,urllib.request,urllib.error
K='/caminho/da/chave/OPENROUTER_API_KEY'
VOZ='ID_DA_VOZ'; SR=44100; D=json.load(open('audio/falas.json'))
texto='\n\n'.join(s for f in D['falas']+[D['loja']] for s in f)
for n in sys.argv[1:]:
    nome,_,vel=n.partition(':'); b={'model':'fish-audio/s3-pro:free','input':texto,'voice':VOZ,'response_format':'pcm'}
    if vel: b['speed']=float(vel)
    for k in range(4):
        try:
            r=urllib.request.Request('https://openrouter.ai/api/v1/audio/speech',json.dumps(b).encode(),{'Authorization':'Bearer '+open(K).read().strip(),'Content-Type':'application/json'})
            with urllib.request.urlopen(r,timeout=120) as x: d=x.read()
            w=wave.open(f'audio/voz2/{nome}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d); w.close(); print(nome,vel,round(len(d)/2/SR,2),flush=True); break
        except urllib.error.HTTPError as e: print(nome,'erro',e.code,e.read()[:200]); time.sleep(4)
        except Exception as e: print(nome,'erro',repr(e)[:120]); time.sleep(4)
    time.sleep(3.3)
