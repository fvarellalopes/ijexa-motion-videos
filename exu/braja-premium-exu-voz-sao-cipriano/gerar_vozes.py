"""Gera narrações dos dois roteiros (v3 e OpenMotion) com a voz São Cipriano (Fish Audio)."""
import base64
import json
import subprocess
import urllib.error
import urllib.request
import wave
from pathlib import Path

VOICE_ID = "ID_REMOVIDO"
KEY_FILE = Path("/caminho/da/chave/FISH_AUDIO_API_KEY")
BASE = Path("/caminho/do/projeto")
OUT = BASE / "braja-premium-exu-voz-sao-cipriano"

JOBS = [
    {
        "slug": "v3",
        "script_path": BASE / "braja-premium-exu-v3/narracao.txt",
        "direction": "[voz masculina grave, firme, imponente e clara em português brasileiro, ritmo envolvente de apresentação comercial cinematográfica]",
        "speed": 1.05,
    },
    {
        "slug": "openmotion",
        "script_path": BASE / "braja-premium-exu-openmotion/narracao.txt",
        "direction": "[voz masculina grave, firme, persuasiva e magnética em português brasileiro, ritmo dinâmico de anúncio cinematográfico com convicção na chamada final]",
        "speed": 1.06,
    },
]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def gerar(job: dict, secret: str):
    slug = job["slug"]
    script = job["script_path"].read_text(encoding="utf-8").strip()
    payload = {
        "text": f"{job['direction']} {script}",
        "reference_id": VOICE_ID,
        "format": "pcm",
        "sample_rate": 44100,
        "language": "pt-BR",
        "latency": "normal",
        "prosody": {"speed": job["speed"]},
    }
    req = urllib.request.Request(
        "https://api.fish.audio/v1/tts/stream/with-timestamp",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {secret}",
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
            "model": "s3-pro-free",
        },
    )
    audio = bytearray()
    chunks = {}
    try:
        with urllib.request.build_opener(NoRedirect).open(req, timeout=120) as resp:
            if resp.headers.get_content_type() != "text/event-stream":
                raise SystemExit(f"[{slug}] Resposta sem eventos de áudio.")
            for line in resp:
                if not line.startswith(b"data: "):
                    continue
                rec = json.loads(line.removeprefix(b"data: "))
                if rec.get("audio_base64"):
                    audio.extend(base64.b64decode(rec["audio_base64"]))
                if rec.get("alignment") is not None:
                    chunks[rec["chunk_seq"]] = rec
    except urllib.error.HTTPError as err:
        detail = err.read(1400).decode(errors="replace")
        raise SystemExit(f"[{slug}] HTTP {err.code}: {detail.replace(secret, '[redigido]')}") from None

    if not audio or not chunks:
        raise SystemExit(f"[{slug}] Resposta incompleta do Fish Audio.")

    OUT.mkdir(parents=True, exist_ok=True)
    wav_path = OUT / f"Braja-Premium-Exu-{slug}-voz-Sao-Cipriano.wav"
    mp3_path = OUT / f"Braja-Premium-Exu-{slug}-voz-Sao-Cipriano.mp3"
    json_path = OUT / f"tempos-{slug}.json"
    txt_path = OUT / f"narracao-{slug}.txt"

    with wave.open(str(wav_path), "wb") as wf:
        wf.setparams((1, 2, 44100, 0, "NONE", "not compressed"))
        wf.writeframes(audio)

    # Normaliza a versão pura para escuta agradável (-16 LUFS mono)
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(wav_path),
            "-af", "highpass=f=60,loudnorm=I=-16:TP=-1.5:LRA=9",
            "-ar", "44100", "-ac", "1", "-b:a", "192k", str(mp3_path),
        ],
        check=True,
    )

    times = []
    for _, ev in sorted(chunks.items()):
        offset = ev["chunk_audio_offset_sec"]
        for seg in ev["alignment"]["segments"]:
            times.append({
                "text": seg["text"],
                "start": round(offset + seg["start"], 3),
                "end": round(offset + seg["end"], 3),
            })

    json_path.write_text(json.dumps(times, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    txt_path.write_text(script + "\n", encoding="utf-8")
    dur = len(audio) / 88200.0
    print(f"[{slug}] OK: {dur:.2f}s | {len(times)} palavras | {mp3_path.name}")


def main():
    secret = KEY_FILE.read_text(encoding="utf-8").strip()
    for job in JOBS:
        gerar(job, secret)


if __name__ == "__main__":
    main()
