# -*- coding: utf-8 -*-
"""Regrava só os blocos 1 e 3 com o texto corrigido pelo Hermes."""
import json, os, time, wave
import voz_fish as vf

alinh_path = os.path.join(vf.SAIDA, "alinhamento.json")
alin = json.load(open(alinh_path))
for idx in (0, 2):
    texto = vf.FALAS[idx]
    pcm, palavras = vf.sintetiza(texto)
    wav = os.path.join(vf.SAIDA, f"c{idx+1}.wav")
    vf.salva_wav(wav, pcm)
    dur = len(pcm) / 2 / vf.SR
    alin[idx] = {"i": idx + 1, "dur": round(dur, 3), "palavras": palavras}
    print(f"bloco {idx+1}: {dur:.3f}s  {len(palavras)} palavras", flush=True)
    time.sleep(0.5)
json.dump(alin, open(alinh_path, "w"), ensure_ascii=False, indent=1)
print("ok")
