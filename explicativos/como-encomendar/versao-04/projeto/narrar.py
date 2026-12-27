"""Monta tomadas completas de Fish Audio, alinha as legendas e preserva as pausas."""
from difflib import SequenceMatcher
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
import unicodedata

import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

PROJETO = Path(__file__).resolve().parent
RATE = 48000
FPS = 30
QUADRO = RATE // FPS
DURACAO = 39

def termos(texto):
    folded = unicodedata.normalize("NFKD", texto.lower())
    plain = "".join(c for c in folded if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]+", plain)

def ffmpeg_audio(payload, filtro, taxa=RATE):
    return np.frombuffer(subprocess.check_output(
        ["ffmpeg","-v","error","-f","f32le","-ar",str(RATE),"-ac","1","-i","-",
         "-af",filtro,"-ar",str(taxa),"-f","f32le","-"], input=payload.astype("<f4").tobytes()
    ),dtype="<f4").copy()

def preparar(arquivo):
    audio, raw_rate = sf.read(arquivo,dtype="float32")
    assert audio.ndim == 1
    if raw_rate != RATE:
        audio = np.frombuffer(subprocess.check_output(
            ["ffmpeg","-v","error","-i",str(arquivo),"-ar",str(RATE),"-ac","1","-f","f32le","-"]
        ),dtype="<f4").copy()
    janela = RATE // 100
    n = len(audio)//janela * janela
    rms = np.sqrt(np.mean(audio[:n].reshape(-1,janela)**2,axis=1))
    atividade = np.flatnonzero(rms > .008)
    assert len(atividade)
    inicio = max(0, (atividade[0]-4)*janela)
    fim = min(len(audio), (atividade[-1]+8)*janela)
    audio = audio[inicio:fim].copy()
    rampa = np.linspace(0,1,240)
    audio[:240] *= rampa
    audio[-240:] *= rampa[::-1]
    return audio

def alinhar(modelo, audio, falas):
    pcm = ffmpeg_audio(audio,"anull",16000)
    segmentos,_ = modelo.transcribe(pcm,language="pt",word_timestamps=True,
        beam_size=5,condition_on_previous_text=False,
        initial_prompt="Guia, brajá, Contas de Ijexá, Francisco Beltrão, Pix, WhatsApp.")
    palavras = [(t,w.start) for s in segmentos for w in (s.words or []) for t in termos(w.word)]
    transcrito = [t for t,_ in palavras]
    esperado = [termos(" ".join(f)) for f in falas]
    ref = sum(esperado,[])
    match = SequenceMatcher(None,ref,transcrito,autojunk=False)
    print("Alinhamento:",round(match.ratio(),2)," ".join(transcrito),flush=True)
    pares = {a+i:b+i for a,b,n in match.get_matching_blocks() for i in range(n)}
    pos = 0
    marcas = [0.]
    for grupo in esperado[:-1]:
        pos += len(grupo)
        if pos not in pares:
            raise ValueError(f"Reveja a marca da legenda antes de {ref[pos]}.")
        marcas.append(palavras[pares[pos]][1])
    marcas.append(len(audio)/RATE)
    return marcas

def main():
    cenas = json.loads((PROJETO/"roteiro.json").read_text())
    falas = PROJETO/"tomadas"
    takes = [preparar(falas/f"{i:02}.wav") for i in range(1,len(cenas)+1)]
    entrada = [8,9,9,8,4,9,10]
    pausa = [4,4,4,3,4,5,36]
    margem = (sum(entrada)+sum(pausa))*QUADRO
    fator = max(1, sum(len(t) for t in takes)/(DURACAO*RATE-margem-7*QUADRO))
    print("Ajuste de ritmo:",round(fator,3),flush=True)
    assert fator <= 1.10
    if fator > 1:
        takes = [ffmpeg_audio(t,f"atempo={fator:.6f}") for t in takes]
    print("Tomadas:",[round(len(t)/RATE,3) for t in takes],flush=True)
    model_path = next((Path.home()/".cache/huggingface/hub/models--Systran--faster-whisper-base/snapshots").glob("*/model.bin")).parent
    modelo = WhisperModel(str(model_path),cpu_threads=2,compute_type="int8",local_files_only=True)
    track = np.zeros(DURACAO*RATE,dtype=np.float32)
    cursor = 0
    legendas = []
    for i,(cena,take) in enumerate(zip(cenas,takes,strict=True)):
        cena["inicio"] = round(cursor / RATE,3)
        inicio_voz = cursor + entrada[i]*QUADRO
        fim_voz = inicio_voz+len(take)
        cursor = ((fim_voz+QUADRO-1)//QUADRO+pausa[i])*QUADRO
        cena["fim"] = round(cursor/RATE,3)
        track[inicio_voz:fim_voz] = take
        marcas = alinhar(modelo,take,cena["falas"])
        for idx,(linhas,t1,t2) in enumerate(zip(cena["falas"],marcas,marcas[1:])):
            primeiro = inicio_voz/RATE + t1
            ultimo = inicio_voz/RATE + t2
            if idx == len(cena["falas"])-1:
                ultimo = min(cena["fim"]-.02,ultimo+.11)
            legendas.append({"inicio":round(primeiro,3),"fim":round(ultimo,3),"linhas":linhas})
    assert cursor <= DURACAO*RATE, (cursor/RATE,DURACAO)
    cenas[-1]["fim"] = DURACAO
    buffer = BytesIO()
    sf.write(buffer,track,RATE,format="WAV",subtype="PCM_16")
    subprocess.run(
        ["ffmpeg","-v","error","-y","-f","wav","-i","-","-af",
         "highpass=f=68,loudnorm=I=-17:TP=-2.2:LRA=8","-ar",str(RATE),str(PROJETO/"assets/narracao.wav")],
        input=buffer.getvalue(),check=True
    )
    for name,content in (("cenas-tempos.json",cenas),("legendas-tempos.json",legendas)):
        (PROJETO/name).write_text(json.dumps(content,ensure_ascii=False,indent=2)+"\n")

if __name__ == "__main__":
    main()
