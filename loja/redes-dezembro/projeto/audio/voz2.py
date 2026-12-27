"""Narração em qualidade melhor. Mesma voz (locutor), ajustes próprios. python3 audio/voz2.py"""
import sys,json,time,wave,urllib.request
sys.path.insert(0,'/caminho/compartilhado/voz-fish-ijexa')
import voz_fish_ijexa as V
def gera(texto,saida,speed=1.0,tag=V.TAG,modelo=V.MODELO,norm=False,sr=44100):
    p={"text":tag+texto,"reference_id":V.VOZ_ID,"format":"pcm","sample_rate":sr,"language":"pt-BR","latency":"normal","prosody":{"speed":speed,"normalize_loudness":norm}}
    for k in range(4):
        try:
            r=urllib.request.Request("https://api.fish.audio/v1/tts",data=json.dumps(p,ensure_ascii=False).encode(),headers={"Authorization":"Bearer "+V.chave(),"Content-Type":"application/json","model":modelo})
            d=urllib.request.urlopen(r,timeout=120).read(); break
        except Exception as e: 
            err=str(e)[:120]; time.sleep(3+4*k)
    else: print('ERRO',saida,err); return False
    w=wave.open(saida,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(d); w.close(); return True
