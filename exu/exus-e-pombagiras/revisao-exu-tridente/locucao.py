import importlib.util
import json
import wave
from pathlib import Path

from elevenlabs import ElevenLabs
from elevenlabs.core.api_error import ApiError

root = Path(__file__).resolve().parent
previous = root.parent / "revisao-caveiras"
voice_script = root.parents[1] / "ijexa-brajas-de-perto/voz-elevenlabs.py"
spec = importlib.util.spec_from_file_location("voz", voice_script)
voz = importlib.util.module_from_spec(spec)
spec.loader.exec_module(voz)

lines = json.loads((root / "roteiro.json").read_text())
old = json.loads((previous / "tempos.json").read_text())
vault = Path("/caminho/da/chave/ELEVENLABS_API_KEY")
client = ElevenLabs(api_key=vault.read_text().strip())
with wave.open(str(previous / "composicao/assets/narracao.wav"), "rb") as source:
    assert (source.getnchannels(), source.getsampwidth(), source.getframerate()) == (1, 2, voz.SAMPLE_RATE)
    original = source.readframes(source.getnframes())

timeline = {"scenes": [], "captions": []}
track = bytearray()


def add_block(audio, cues, bounds):
    offset = len(track) // 2 / voz.SAMPLE_RATE
    samples = len(audio) // 2
    assert samples % voz.FRAME_SAMPLES == 0
    track.extend(audio)
    for start, end in zip(bounds, bounds[1:]):
        assert start < end
        timeline["scenes"].append({"start": offset + start, "duration": end - start})
    for cue in cues:
        timeline["captions"].append({**cue, "start": offset + cue["start"], "end": offset + cue["end"]})


def reuse(index, expected):
    scene = old["scenes"][index]
    offset, duration = scene["start"], scene["duration"]
    cues = [
        {**cue, "start": cue["start"] - offset, "end": cue["end"] - offset}
        for cue in old["captions"] if offset <= cue["start"] < offset + duration - 1e-6
    ]
    assert [cue["text"] for cue in cues] == expected
    first = round(offset * voz.SAMPLE_RATE)
    samples = round(duration * voz.SAMPLE_RATE)
    add_block(original[first * 2:(first + samples) * 2], cues, [0, duration])


def narrate(block_name, group):
    phrases = [phrase for scene in group for phrase in scene]
    try:
        audio, cues = voz.synthesize(client, "rqSbAleRADB5TgTZRL5N", phrases)
    except ApiError as error:
        raise SystemExit(f"ElevenLabs recusou {block_name} (HTTP {error.status_code}).") from None
    samples = len(audio) // 2 + round(.12 * voz.SAMPLE_RATE)
    samples += (-samples) % voz.FRAME_SAMPLES
    block_length = samples / voz.SAMPLE_RATE
    bounds = [0]
    cursor = 0
    for scene in group[:-1]:
        cursor += len(scene)
        cut = (cues[cursor - 1]["end"] + cues[cursor]["start"]) / 2
        bounds.append(round(cut * 30) / 30)
    add_block(audio.ljust(samples * 2, b"\0"), cues, [*bounds, block_length])
    print(f"{block_name}: {block_length:.2f} s", flush=True)
for index in range(4):
    reuse(index, lines[index])
narrate("caveiras do Exu", [lines[4]])
for index in range(4, len(old["scenes"]) - 2):
    reuse(index, lines[index + 1])
narrate("tridente da Pombagira", [lines[-2]])
reuse(-1, lines[-1])

timeline["duration"] = len(track) // 2 / voz.SAMPLE_RATE
assert len(timeline["scenes"]) == len(lines)
assert [cue["text"] for cue in timeline["captions"]] == [line for scene in lines for line in scene]
voz.write_wave(root / "composicao/assets/narracao.wav", track)
(root / "tempos.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2) + "\n")
for extension, separator in (("srt", ","), ("vtt", ".")):
    entries = ["WEBVTT"] if extension == "vtt" else []
    for index, cue in enumerate(timeline["captions"], 1):
        start, end = (voz.stamp(cue[key], separator) for key in ("start", "end"))
        entries.append(f'{index}\n{start} --> {end}\n{cue["text"]}')
    (root / f"exus-e-pombagiras-exu-tridente.{extension}").write_text("\n\n".join(entries) + "\n")
