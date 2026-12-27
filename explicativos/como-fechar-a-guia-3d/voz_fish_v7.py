# -*- coding: utf-8 -*-
"""Regera APENAS Abertura e Passo 6 na voz do locutor (ID_DA_VOZ),
reaproveitando os WAVs prontos de step1..step5 e close em audio-locutor/,
e gera narracao_locutor_v7_norm.m4a + timeline_v7.json."""
import base64
import json
import os
import subprocess
import time
import urllib.request
import wave

VOZ_ID = "ID_DA_VOZ"
MODELO = "s3-pro-free"
SR = 44100
SPEED = 1.10
TAG = "[tom calmo, didático, respeitoso, conversa próxima, português brasileiro] "

BASE = "/caminho/do/projeto/blog-fechar-guia-3d"
AUDIO_DIR = os.path.join(BASE, "audio-locutor")
KEY_PATH = "/caminho/da/chave/FISH_AUDIO_API_KEY"
KEY = open(KEY_PATH, "r", encoding="utf-8").read().strip()

NEW_TEXTS = {
    "open": "Recebeu sua guia aberta? Veja como fechar o fio com segurança, seguindo sempre a orientação do seu terreiro, para que a guia tenha o seu axé e o axé da sua entidade.",
    "step6": "Passo seis: corte o excesso deixando cerca de cinco milímetros. Use a parte azul da chama do isqueiro, só com o calor, para queimar e derreter a pontinha do fio e evitar que ela desfie, sem encostar a chama amarela nem o fio principal.",
}

ORDER = [
    ("open",  0.30, 0.55, "01_open_v7.wav"),
    ("step1", 0.15, 0.55, "02_step1_raw.wav"),
    ("step2", 0.15, 0.55, "03_step2_raw.wav"),
    ("step3", 0.15, 0.55, "04_step3_raw.wav"),
    ("step4", 0.15, 0.55, "05_step4_raw.wav"),
    ("step5", 0.15, 0.55, "06_step5_raw.wav"),
    ("step6", 0.15, 0.55, "07_step6_v7.wav"),
    ("close", 0.20, 0.85, "08_close_raw.wav"),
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
    with urllib.request.build_opener(NoRedirect).open(req, timeout=180) as r:
        if r.headers.get_content_type() != "text/event-stream":
            raise SystemExit(f"Fish respondeu sem fluxo de áudio: {r.headers.get_content_type()}")
        for linha in r:
            if not linha.startswith(b"data: "):
                continue
            rec = json.loads(linha.removeprefix(b"data: "))
            if "audio_base64" in rec and rec["audio_base64"]:
                audio.extend(base64.b64decode(rec["audio_base64"]))
    if not audio:
        raise SystemExit("Fish devolveu áudio vazio.")
    return bytes(audio)


def salva_wav(caminho, pcm):
    with wave.open(caminho, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm)


def le_pcm_wav(caminho):
    with wave.open(caminho, "rb") as w:
        assert w.getnchannels() == 1 and w.getsampwidth() == 2 and w.getframerate() == SR
        return w.readframes(w.getnframes())


def main():
    # Regera apenas open e step6
    for seg_id, fname in [("open", "01_open_v7.wav"), ("step6", "07_step6_v7.wav")]:
        pcm = sintetiza(NEW_TEXTS[seg_id])
        outp = os.path.join(AUDIO_DIR, fname)
        salva_wav(outp, pcm)
        print(f"REGEN {seg_id}: {len(pcm)/2.0/SR:.3f}s -> {outp}", flush=True)
        time.sleep(0.35)

    # Monta faixa contínua v7 com os 2 novos + 6 reaproveitados
    full_pcm = bytearray()
    scenes = []
    cursor = 0.0
    for seg_id, pad_pre, pad_post, fname in ORDER:
        pcm = le_pcm_wav(os.path.join(AUDIO_DIR, fname))
        speech_dur = len(pcm) / 2.0 / SR
        pre_n = int(round(pad_pre * SR))
        post_n = int(round(pad_post * SR))
        full_pcm.extend(b"\x00\x00" * pre_n)
        full_pcm.extend(pcm)
        full_pcm.extend(b"\x00\x00" * post_n)
        seg_dur = (pre_n + len(pcm) // 2 + post_n) / float(SR)
        t0 = round(cursor, 3)
        t1 = round(cursor + seg_dur, 3)
        cursor += seg_dur
        scenes.append({
            "id": seg_id,
            "t0": t0,
            "t1": t1,
            "speech_dur": round(speech_dur, 3),
            "file": fname,
            "regenerated": seg_id in NEW_TEXTS,
        })
        print(f"SCENE {seg_id:6s} {t0:6.3f}..{t1:6.3f}s  speech={speech_dur:.3f}s  file={fname}", flush=True)

    raw_full = os.path.join(AUDIO_DIR, "narracao_locutor_v7_raw.wav")
    salva_wav(raw_full, bytes(full_pcm))

    norm_wav = os.path.join(AUDIO_DIR, "narracao_locutor_v7_norm.wav")
    norm_m4a = os.path.join(AUDIO_DIR, "narracao_locutor_v7_norm.m4a")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", raw_full,
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=9,aresample=44100",
        "-ac", "2", "-ar", "44100",
        norm_wav,
    ], check=True)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", norm_wav,
        "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "44100",
        norm_m4a,
    ], check=True)

    meta = {"voice_id": VOZ_ID, "total_duration": round(cursor, 3), "scenes": scenes}
    with open(os.path.join(AUDIO_DIR, "timeline_v7.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(f"DONE_V7_AUDIO total={cursor:.3f}s -> {norm_m4a}")


if __name__ == "__main__":
    main()
