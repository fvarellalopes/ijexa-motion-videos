#!/usr/bin/env python3
"""Locucao do funil com Fish Audio (modelo gratuito s3-pro-free).
Voz da biblioteca: Camila Fabri (advertisement, female, pt-BR) id ID_REMOVIDO
Chave lida de FISH_AUDIO_API_KEY (env) ou do vault do agente. Saidas: linha_<nome>.wav nesta pasta.
Velocidade por linha ajustada para caber no tempo de cada cena."""
import urllib.request, json, os, subprocess, sys
KEY=os.environ.get("FISH_AUDIO_API_KEY") or open("/caminho/da/chave/FISH_AUDIO_API_KEY").read().strip()
REF="ID_REMOVIDO"
LINES={
 "hook-a":("Sua guia é bonita. Mas ela foi feita para a sua entidade?",1.22),
 "hook-b":("Quando sua casa pede outra cor, a guia de prateleira não acompanha.",1.3),
 "hook-c":("O erro não é seu. É da peça feita para todo mundo.",1.2),
 "problema":("Cor, medida e pingente de prateleira não nascem da orientação da sua casa.",1.0),
 "conversa":("Aqui, a composição nasce de uma conversa: entidade, cores, medidas e orientações da sua casa.",1.0),
 "confirma":("Antes de montar, a gente confirma cada detalhe com você.",1.0),
 "cta":("Toque e monte a sua do seu jeito.",1.05),
}
OUT=os.path.dirname(os.path.abspath(__file__))
for name,(text,speed) in LINES.items():
    payload={"text":text,"format":"wav","reference_id":REF,"prosody":{"speed":speed}}
    req=urllib.request.Request("https://api.fish.audio/v1/tts",data=json.dumps(payload).encode(),headers={"Authorization":f"Bearer {KEY}","Content-Type":"application/json","model":"s3-pro-free"},method="POST")
    with urllib.request.urlopen(req,timeout=120) as r: raw=r.read()
    tmp=os.path.join(OUT,f"_raw_{name}.wav"); open(tmp,"wb").write(raw)
    dst=os.path.join(OUT,f"linha_{name}.wav")
    subprocess.run(["ffmpeg","-y","-v","error","-i",tmp,dst],check=True); os.remove(tmp)
    dur=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",dst],capture_output=True,text=True).stdout.strip()
    print(name,speed,dur)
