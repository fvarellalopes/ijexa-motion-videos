import importlib.util
import json
from pathlib import Path

from elevenlabs import ElevenLabs
from elevenlabs.core.api_error import ApiError

root = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "voz", root.parent / "ijexa-brajas-de-perto/voz-elevenlabs.py"
)
voz = importlib.util.module_from_spec(spec)
spec.loader.exec_module(voz)
phrases = json.loads((root / "roteiro.json").read_text())
vault = Path("/caminho/da/chave/ELEVENLABS_API_KEY")
client = ElevenLabs(api_key=vault.read_text().strip())
audio_path = root / "composicao/assets/narracao.wav"
timeline = {"scenes": [], "captions": []}
track = bytearray()
for i, lines in enumerate(phrases, 1):
    try:
        audio, cues = voz.synthesize(client, "rqSbAleRADB5TgTZRL5N", lines)
    except ApiError as error:
        raise SystemExit(f"ElevenLabs recusou o plano {i} (HTTP {error.status_code}).") from None
    start = len(track) // 2 / voz.SAMPLE_RATE
    hold = 1.4 if i == len(phrases) else 0.10
    samples = len(audio) // 2 + round(hold * voz.SAMPLE_RATE)
    samples += (-samples) % voz.FRAME_SAMPLES
    track.extend(audio.ljust(samples * 2, b"\0"))
    timeline["scenes"].append({"start": start, "duration": samples / voz.SAMPLE_RATE})
    for cue in cues:
        timeline["captions"].append({**cue, "start": start + cue["start"], "end": start + cue["end"]})
    print(f"Plano {i}: {samples / voz.SAMPLE_RATE:.2f}s", flush=True)

timeline["duration"] = len(track) // 2 / voz.SAMPLE_RATE
voz.write_wave(audio_path, track)
(root / "tempos.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2))
for suffix, separator in (("srt", ","), ("vtt", ".")):
    entries = ["WEBVTT"] if suffix == "vtt" else []
    for i, cue in enumerate(timeline["captions"], 1):
        start = voz.stamp(cue["start"], separator)
        end = voz.stamp(cue["end"], separator)
        entries.append(f'{i}\n{start} --> {end}\n{cue["text"]}')
    (root / f"exus-e-pombagiras.{suffix}").write_text("\n\n".join(entries) + "\n")
