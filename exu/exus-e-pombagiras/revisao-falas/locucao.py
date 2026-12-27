import importlib.util
import json
import wave
from pathlib import Path

from elevenlabs import ElevenLabs
from elevenlabs.core.api_error import ApiError

root = Path(__file__).resolve().parent
original = root.parent
spec = importlib.util.spec_from_file_location(
    "voz", original.parent / "ijexa-brajas-de-perto/voz-elevenlabs.py"
)
voz = importlib.util.module_from_spec(spec)
spec.loader.exec_module(voz)
phrases = json.loads((root / "roteiro.json").read_text())
previous = json.loads((original / "tempos.json").read_text())
vault = Path("/caminho/da/chave/ELEVENLABS_API_KEY")
client = ElevenLabs(api_key=vault.read_text().strip())
with wave.open(str(original / "composicao/assets/narracao.wav"), "rb") as source:
    assert (source.getnchannels(), source.getsampwidth(), source.getframerate()) == (1, 2, voz.SAMPLE_RATE)
    old_track = source.readframes(source.getnframes())

timeline = {"scenes": [], "captions": []}
track = bytearray()
for index, (lines, scene) in enumerate(zip(phrases, previous["scenes"], strict=True)):
    start = len(track) // 2 / voz.SAMPLE_RATE
    if index in (0, len(phrases) - 1):
        try:
            audio, cues = voz.synthesize(client, "rqSbAleRADB5TgTZRL5N", lines)
        except ApiError as error:
            raise SystemExit(f"ElevenLabs recusou o plano {index + 1} (HTTP {error.status_code}).") from None
        hold = 0.10 if index == 0 else 1.4
        samples = len(audio) // 2 + round(hold * voz.SAMPLE_RATE)
        samples += (-samples) % voz.FRAME_SAMPLES
        track.extend(audio.ljust(samples * 2, b"\0"))
        offset = start
    else:
        first = round(scene["start"] * voz.SAMPLE_RATE)
        samples = round(scene["duration"] * voz.SAMPLE_RATE)
        track.extend(old_track[first*2:(first+samples)*2])
        cues = [cue for cue in previous["captions"] if scene["start"] <= cue["start"] < scene["start"] + scene["duration"] - 1e-6]
        assert [cue["text"] for cue in cues] == lines
        offset = start - scene["start"]
    timeline["scenes"].append({"start": start, "duration": samples / voz.SAMPLE_RATE})
    for cue in cues:
        timeline["captions"].append({**cue, "start": cue["start"] + offset, "end": cue["end"] + offset})
    print(f"Plano {index + 1}: {samples / voz.SAMPLE_RATE:.2f}s", flush=True)

timeline["duration"] = len(track) // 2 / voz.SAMPLE_RATE
voz.write_wave(root / "composicao/assets/narracao.wav", track)
(root / "tempos.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2) + "\n")
for suffix, separator in (("srt", ","), ("vtt", ".")):
    entries = ["WEBVTT"] if suffix == "vtt" else []
    for index, cue in enumerate(timeline["captions"], 1):
        begin = voz.stamp(cue["start"], separator)
        end = voz.stamp(cue["end"], separator)
        entries.append(f'{index}\n{begin} --> {end}\n{cue["text"]}')
    (root / f"exus-e-pombagiras-revisado.{suffix}").write_text("\n\n".join(entries) + "\n")
