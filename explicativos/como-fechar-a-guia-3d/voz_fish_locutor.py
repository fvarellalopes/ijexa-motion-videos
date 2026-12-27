# -*- coding: utf-8 -*-
"""Gera a narração com a voz oficial do locutor (ID_DA_VOZ) no Fish Audio s3-pro-free
e encaixa exatamente nos 8 slots da timeline de 92.114s já renderizada."""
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
os.makedirs(AUDIO_DIR, exist_ok=True)

KEY_PATH = "/caminho/da/chave/FISH_AUDIO_API_KEY"
KEY = open(KEY_PATH, "r", encoding="utf-8").read().strip()

# Slots exatos da timeline já renderizada em scene.html (total = 92.114s)
SEGMENTS = [
    ("open",  0.000,  8.172, 0.30, "Recebeu sua guia aberta? Veja como fechar o fio com segurança, seguindo sempre a orientação do seu terreiro."),
    ("step1", 8.172, 20.457, 0.15, "Passo um: comece fazendo um nó corrediço. Forme uma pequena argola no fio, dobre a ponta formando uma alça e passe essa alça dobrada por dentro da argola."),
    ("step2", 20.457, 31.434, 0.15, "Passo dois: repita o nó corrediço nos dois lados e aperte bem encostado na última conta, mantendo a alça aberta e a ponta livre."),
    ("step3", 31.434, 41.313, 0.15, "Passo três: passe as duas pontas livres por dentro da firma em sentidos opostos, cruzando uma contra a outra."),
    ("step4", 41.313, 55.541, 0.15, "Passo quatro: passe cada ponta por dentro da alça do lado oposto e puxe com firmeza controlada. Os dois nós deslizam para dentro da firma e se encontram bem no meio dela."),
    ("step5", 55.541, 72.555, 0.15, "Passo cinco: no curto espaço entre a firma e a primeira conta, faça no mínimo três nós alternados de cada lado, um para a frente e outro para trás. Em algumas casas de axé, o usual são sete nós."),
    ("step6", 72.555, 84.165, 0.15, "Passo seis: corte o excesso deixando cerca de cinco milímetros e sele só a pontinha com cuidado, sem encostar no fio principal nem nas contas."),
    ("close", 84.165, 92.114, 0.20, "Pronto. Nó travado e escondido na firma. Siga sempre a orientação do seu terreiro."),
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
    report = []
    full_pcm = bytearray()
    total_target_samples = int(round(92.114 * SR))

    for idx, (seg_id, t0, t1, pad_pre, texto) in enumerate(SEGMENTS, 1):
        slot_dur = t1 - t0
        raw_path = os.path.join(AUDIO_DIR, f"{idx:02d}_{seg_id}_raw.wav")
        pcm = sintetiza(texto)
        salva_wav(raw_path, pcm)
        raw_dur = len(pcm) / 2.0 / SR

        max_speech = slot_dur - pad_pre - 0.25
        atempo = 1.0
        final_pcm = pcm
        final_dur = raw_dur

        if raw_dur > max_speech:
            atempo = min(1.18, raw_dur / max_speech)
            adj_path = os.path.join(AUDIO_DIR, f"{idx:02d}_{seg_id}_adj.wav")
            subprocess.run([
                "ffmpeg", "-y", "-v", "error",
                "-i", raw_path,
                "-af", f"atempo={atempo:.4f}",
                "-ac", "1", "-ar", str(SR),
                adj_path,
            ], check=True)
            final_pcm = le_pcm_wav(adj_path)
            final_dur = len(final_pcm) / 2.0 / SR

        # Coloca exatamente no timestamp t0 + pad_pre dentro da faixa contínua
        start_sample = int(round((t0 + pad_pre) * SR))
        cur_samples = len(full_pcm) // 2
        if start_sample > cur_samples:
            full_pcm.extend(b"\x00\x00" * (start_sample - cur_samples))
        full_pcm.extend(final_pcm)

        end_t = (len(full_pcm) // 2) / float(SR)
        overflow = max(0.0, end_t - t1)
        report.append({
            "id": seg_id,
            "slot": [t0, t1],
            "slot_dur": round(slot_dur, 3),
            "raw_dur": round(raw_dur, 3),
            "atempo": round(atempo, 4),
            "final_dur": round(final_dur, 3),
            "end_t": round(end_t, 3),
            "overflow_s": round(overflow, 3),
        })
        print(f"[{idx}/8] {seg_id:6s} slot={slot_dur:.3f}s  raw={raw_dur:.3f}s  atempo={atempo:.3f}  final={final_dur:.3f}s  end={end_t:.3f}s (t1={t1:.3f}s, ovf={overflow:.3f}s)", flush=True)
        time.sleep(0.35)

    # Ajusta exatamente para 92.114s no final
    cur_samples = len(full_pcm) // 2
    if cur_samples < total_target_samples:
        full_pcm.extend(b"\x00\x00" * (total_target_samples - cur_samples))

    raw_full = os.path.join(AUDIO_DIR, "narracao_locutor_raw.wav")
    salva_wav(raw_full, bytes(full_pcm))

    norm_wav = os.path.join(AUDIO_DIR, "narracao_locutor_norm.wav")
    norm_m4a = os.path.join(AUDIO_DIR, "narracao_locutor_norm.m4a")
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

    with open(os.path.join(AUDIO_DIR, "sync_report.json"), "w", encoding="utf-8") as f:
        json.dump({"voice_id": VOZ_ID, "total_duration": round(len(full_pcm) / 2.0 / SR, 3), "segments": report}, f, ensure_ascii=False, indent=2)
    print(f"DONE_LOCUTOR -> {norm_m4a} ({len(full_pcm)/2.0/SR:.3f}s)")


if __name__ == "__main__":
    main()
