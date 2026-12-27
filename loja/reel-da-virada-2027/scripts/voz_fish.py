# -*- coding: utf-8 -*-
"""Narração do Reel 1 (Virada 2027) no Fish Audio, voz da marca.

Usa o mesmo método do Motion Ijexá: modelo s3-pro-free (sem consumir crédito),
voz ca7cd20b…, endpoint de streaming com alinhamento palavra a palavra.
Saída: assets/audio/voz/c1..c5.wav (44.1 kHz mono) e voz/alinhamento.json
tempos das palavras, em segundos, relativos a cada bloco.
"""
import base64, json, os, sys, time, wave
import urllib.request, urllib.error

VOZ_ID = "ID_REMOVIDO"
MODELO = "s3-pro-free"
SR = 44100
SPEED = 1.10
TAG = "[tom calmo, respeitoso, conversa próxima, português brasileiro] "

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUD = os.path.join(BASE, "assets", "audio")
SAIDA = os.path.join(AUD, "voz")
os.makedirs(SAIDA, exist_ok=True)

KEY_PATH = "/caminho/da/chave/FISH_AUDIO_API_KEY"
KEY = open(KEY_PATH).read().strip()
FALAS = json.load(open(os.path.join(SAIDA, "falas.json")))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def sintetiza(texto):
    payload = {
        "text": TAG + texto,
        "reference_id": VOZ_ID,
        "format": "pcm",
        "sample_rate": SR,
        "language": "pt-BR",
        "latency": "normal",
        "prosody": {"speed": SPEED},
    }
    req = urllib.request.Request(
        "https://api.fish.audio/v1/tts/stream/with-timestamp",
        data=json.dumps(payload, ensure_ascii=False).encode(),
        headers={"Authorization": f"Bearer {KEY}",
                 "Content-Type": "application/json",
                 "Accept": "text/event-stream",
                 "model": MODELO})
    audio = bytearray()
    palavras = []
    with urllib.request.build_opener(NoRedirect).open(req, timeout=180) as r:
        if r.headers.get_content_type() != "text/event-stream":
            raise SystemExit("Fish respondeu sem fluxo de áudio.")
        for linha in r:
            if not linha.startswith(b"data: "):
                continue
            rec = json.loads(linha.removeprefix(b"data: "))
            audio.extend(base64.b64decode(rec["audio_base64"]))
            al = rec.get("alignment")
            if al:
                for seg in (al.get("segments") or []):
                    palavras.append({"t": seg.get("text"), "s": seg.get("start"),
                                     "e": seg.get("end")})
    if not audio:
        raise SystemExit("Fish devolveu áudio vazio.")
    return bytes(audio), palavras


def salva_wav(caminho, pcm):
    with wave.open(caminho, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm)


if __name__ == "__main__":
    alin = []
    for i, fala in enumerate(FALAS, 1):
        pcm, palavras = sintetiza(fala)
        wav = os.path.join(SAIDA, f"c{i}.wav")
        salva_wav(wav, pcm)
        dur = len(pcm) / 2 / SR
        alin.append({"i": i, "dur": round(dur, 3), "palavras": palavras})
        print(f"bloco {i}: {dur:.3f}s  {len(palavras)} palavras", flush=True)
        time.sleep(0.4)
    json.dump(alin, open(os.path.join(SAIDA, "alinhamento.json"), "w"),
              ensure_ascii=False, indent=1)
    print("ok")
