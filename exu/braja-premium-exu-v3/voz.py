"""Gera locução de revisão no Fish Audio e salva alinhamento palavra a palavra."""
import argparse
import base64
import json
from pathlib import Path
import urllib.request
import urllib.error
import wave

VOICE = "ID_REMOVIDO"
ROOT = Path(__file__).resolve().parent


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("key_file", type=Path)
    args = parser.parse_args()
    secret = args.key_file.read_text().strip()
    script = (ROOT / "narracao.txt").read_text().strip()
    payload = {
        "text": "[locução comercial de vendas vibrante, firme, confiante e persuasiva, ritmo ágil de anúncio para TikTok Shop, português brasileiro natural] " + script,
        "reference_id": VOICE,
        "format": "pcm",
        "sample_rate": 44100,
        "language": "pt-BR",
        "latency": "normal",
        "prosody": {"speed": 1.10},
    }
    request = urllib.request.Request(
        "https://api.fish.audio/v1/tts/stream/with-timestamp",
        data=json.dumps(payload, ensure_ascii=False).encode(),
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
        with urllib.request.build_opener(NoRedirect).open(request, timeout=90) as response:
            if response.headers.get_content_type() != "text/event-stream":
                raise SystemExit("Resposta sem eventos de áudio.")
            for line in response:
                if not line.startswith(b"data: "):
                    continue
                record = json.loads(line.removeprefix(b"data: "))
                audio.extend(base64.b64decode(record["audio_base64"]))
                if record.get("alignment") is not None:
                    chunks[record["chunk_seq"]] = record
    except urllib.error.HTTPError as error:
        detail = error.read(1400).decode(errors="replace")
        raise SystemExit(f"Fish Audio respondeu HTTP {error.code}. {detail.replace(secret, '[redigido]')}") from None
    if not audio or not chunks:
        raise SystemExit("Resposta incompleta do Fish Audio.")
    out_wav = ROOT / "assets/audio/voz.wav"
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as stream:
        stream.setparams((1, 2, 44100, 0, "NONE", "not compressed"))
        stream.writeframes(audio)
    times = []
    for _, event in sorted(chunks.items()):
        offset = event["chunk_audio_offset_sec"]
        times.extend(
            {"text": segment["text"], "start": round(offset + segment["start"], 3), "end": round(offset + segment["end"], 3)}
            for segment in event["alignment"]["segments"]
        )
    (ROOT / "assets/audio/tempos.json").write_text(json.dumps(times, indent=2, ensure_ascii=False) + "\n")
    print(f"{len(audio) / 88200:.2f} s, {len(times)} palavras alinhadas.")
    for idx, t in enumerate(times):
        print(f"{idx:02d} {t['start']:6.2f}-{t['end']:6.2f} {t['text']}")


if __name__ == "__main__":
    main()
