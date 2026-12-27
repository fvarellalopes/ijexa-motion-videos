# -*- coding: utf-8 -*-
"""Gera a narração oficial (Fish Audio s3-pro-free) para o vídeo 3D 'Como amarrar e fechar sua guia'."""
import base64
import json
import os
import subprocess
import time
import urllib.request
import wave

VOZ_ID = "ID_REMOVIDO"
MODELO = "s3-pro-free"
SR = 44100
SPEED = 1.10
TAG = "[tom calmo, didático, respeitoso, conversa próxima, português brasileiro] "

BASE = "/caminho/do/projeto/blog-fechar-guia-3d"
AUDIO_DIR = os.path.join(BASE, "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)

KEY_PATH = "/caminho/da/chave/FISH_AUDIO_API_KEY"
KEY = open(KEY_PATH, "r", encoding="utf-8").read().strip()

SEGMENTS = [
    ("open",  0.35, 0.50, "Recebeu sua guia aberta? Veja como fechar o fio com segurança, seguindo sempre a orientação do seu terreiro."),
    ("step1", 0.15, 0.55, "Passo um: comece fazendo um nó corrediço. Forme uma pequena argola no fio, dobre a ponta formando uma alça e passe essa alça dobrada por dentro da argola."),
    ("step2", 0.15, 0.55, "Passo dois: repita o nó corrediço nos dois lados e aperte bem encostado na última conta, mantendo a alça aberta e a ponta livre."),
    ("step3", 0.15, 0.55, "Passo três: passe as duas pontas livres por dentro da firma em sentidos opostos, cruzando uma contra a outra."),
    ("step4", 0.15, 0.55, "Passo quatro: passe cada ponta por dentro da alça do lado oposto e puxe com firmeza controlada. Os dois nós deslizam para dentro da firma e se encontram bem no meio dela."),
    ("step5", 0.15, 0.55, "Passo cinco: no curto espaço entre a firma e a primeira conta, faça no mínimo três nós alternados de cada lado, um para a frente e outro para trás. Em algumas casas de axé, o usual são sete nós."),
    ("step6", 0.15, 0.55, "Passo seis: corte o excesso deixando cerca de cinco milímetros e sele só a pontinha com cuidado, sem encostar no fio principal nem nas contas."),
    ("close", 0.20, 0.85, "Pronto. Nó travado e escondido na firma. Siga sempre a orientação do seu terreiro."),
]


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
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {KEY}",
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
            "model": MODELO,
        },
    )
    audio = bytearray()
    palavras = []
    with urllib.request.build_opener(NoRedirect).open(req, timeout=180) as r:
        if r.headers.get_content_type() != "text/event-stream":
            raise SystemExit(f"Fish respondeu sem fluxo de áudio: {r.headers.get_content_type()}")
        for linha in r:
            if not linha.startswith(b"data: "):
                continue
            rec = json.loads(linha.removeprefix(b"data: "))
            if "audio_base64" in rec and rec["audio_base64"]:
                audio.extend(base64.b64decode(rec["audio_base64"]))
            al = rec.get("alignment")
            if al:
                for seg in (al.get("segments") or []):
                    palavras.append({"t": seg.get("text"), "s": seg.get("start"), "e": seg.get("end")})
    if not audio:
        raise SystemExit("Fish devolveu áudio vazio.")
    return bytes(audio), palavras


def salva_wav(caminho, pcm):
    with wave.open(caminho, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm)


def main():
    timeline = []
    full_pcm = bytearray()
    cursor = 0.0

    for idx, (seg_id, pad_pre, pad_post, texto) in enumerate(SEGMENTS, 1):
        wav_path = os.path.join(AUDIO_DIR, f"{idx:02d}_{seg_id}.wav")
        pcm, palavras = sintetiza(texto)
        salva_wav(wav_path, pcm)
        speech_dur = len(pcm) / 2.0 / SR

        pre_samples = int(round(pad_pre * SR))
        post_samples = int(round(pad_post * SR))
        full_pcm.extend(b"\x00\x00" * pre_samples)
        full_pcm.extend(pcm)
        full_pcm.extend(b"\x00\x00" * post_samples)

        seg_dur = (pre_samples + len(pcm) // 2 + post_samples) / float(SR)
        t0 = round(cursor, 3)
        t1 = round(cursor + seg_dur, 3)
        cursor += seg_dur

        timeline.append({
            "id": seg_id,
            "t0": t0,
            "t1": t1,
            "speech_dur": round(speech_dur, 3),
            "pad_pre": pad_pre,
            "pad_post": pad_post,
            "words_count": len(palavras),
            "text": texto,
            "words": palavras,
        })
        print(f"[{idx}/8] {seg_id:6s} speech={speech_dur:.3f}s  seg={t0:.3f}..{t1:.3f}s  words={len(palavras)}", flush=True)
        time.sleep(0.35)

    raw_wav = os.path.join(AUDIO_DIR, "narracao_raw.wav")
    salva_wav(raw_wav, bytes(full_pcm))

    # Normalizar para ~-16 LUFS, estéreo 44.1 kHz, AAC 192k
    norm_m4a = os.path.join(AUDIO_DIR, "narracao_norm.m4a")
    norm_wav = os.path.join(AUDIO_DIR, "narracao_norm.wav")
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", raw_wav,
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=9,aresample=44100",
        "-ac", "2", "-ar", "44100",
        norm_wav,
    ]
    subprocess.run(cmd, check=True)
    cmd_aac = [
        "ffmpeg", "-y", "-v", "error",
        "-i", norm_wav,
        "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "44100",
        norm_m4a,
    ]
    subprocess.run(cmd_aac, check=True)

    total_dur = round(cursor, 3)
    meta = {"total_duration": total_dur, "scenes": timeline}
    with open(os.path.join(AUDIO_DIR, "timeline.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(f"TOTAL_DURATION={total_dur:.3f}s -> {norm_m4a}")


if __name__ == "__main__":
    main()
