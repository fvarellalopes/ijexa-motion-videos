"""Gera a voz local, as legendas e a composição editável."""
import argparse
import html
import json
import math
from pathlib import Path
import subprocess
import wave

from piper import PiperVoice, SynthesisConfig

RATE = 22050
ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
GAP = round(RATE * .12)


def timecode(samples):
    milliseconds = round(samples * 1000 / RATE)
    seconds, fraction = divmod(milliseconds, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{fraction:03}"


def seconds(samples):
    return f"{samples / RATE:.6f}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model", type=Path)
    args = parser.parse_args()
    voice = PiperVoice.load(args.model)
    scenes = json.loads((ROOT / "roteiro.json").read_text())
    shots, captions, subtitles = [], [], []
    narration = bytearray()
    position = 0
    cue = 0
    for scene in scenes:
        scene_start = position
        narration.extend(bytes(GAP * 2))
        position += GAP
        for line in scene["falas"]:
            pcm = b"".join(chunk.audio_int16_bytes for chunk in voice.synthesize(line, SynthesisConfig(length_scale=1.04, noise_scale=.56, noise_w_scale=.65)))
            start = position
            narration.extend(pcm)
            position += len(pcm) // 2
            cue += 1
            duration = position - start
            captions.append(f'<p id="fala-{cue}" class="clip legenda {scene["tema"]}" data-start="{seconds(start)}" data-duration="{seconds(duration)}" data-track-index="1">{html.escape(line)}</p>')
            subtitles.append(f"{cue}\n{timecode(start)} --> {timecode(position)}\n{line}\n")
            narration.extend(bytes(GAP * 2))
            position += GAP
        if scene["id"] == "revelacao":
            hold = round(.75 * RATE)
            narration.extend(bytes(hold * 2))
            position += hold
        shots.append(section(scene, scene_start, position - scene_start))
    frames = math.ceil(position * 30 / RATE)
    length = frames / 30
    with wave.open(str(ASSETS / "locucao.wav"), "wb") as narration_file:
        narration_file.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        narration_file.writeframes(narration)
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", str(ASSETS / "locucao.wav"),
        "-stream_loop", "-1", "-i", str(ASSETS / "trilha.wav"),
        "-filter_complex",
        f"[0:a]aresample=48000,highpass=f=65,volume=1.08[voz];"
        f"[1:a]aresample=48000,volume=0.11,afade=t=out:st={length-1.4}:d=1.35[mus];"
        "[voz][mus]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.88:level=0:latency=1",
        "-t", f"{length:.6f}", str(ASSETS / "mix.wav"),
    ], check=True)
    template = (ROOT / "modelo.html.in").read_text()
    output = template.replace("@DURACAO@", f"{length:.6f}")
    output = output.replace("@CENAS@", "\n".join(shots)).replace("@LEGENDAS@", "\n".join(captions))
    (ROOT / "index.html").write_text(output)
    (ROOT / "maria-navalha.srt").write_text("\n".join(subtitles))
    print(f"{length:.2f} s, {frames} quadros, {cue} legendas")


def section(scene, start, duration):
    title = html.escape(scene["titulo"]).replace("\n", "<br>")
    x, y = scene["foco"]
    zoom = scene["zoom"]
    return f"""<section id="{scene['id']}" class="clip cena {scene['tema']}" data-start="{seconds(start)}"
      data-duration="{seconds(duration)}" data-track-index="0">
  <div class="fundo"></div><div class="orbita" aria-hidden="true"></div>
  <div class="janela" data-layout-allow-overflow><div class="movimento" data-layout-allow-overflow><img src="assets/{scene['foto']}" alt="{html.escape(scene['titulo'].replace(chr(10), ' '))} na guia"
    style="--zoom:{zoom};--x:{50-x*zoom/4.8}%;--y:{50-y*zoom/4.8}%"></div></div>
  <div class="titulo"><span>{title}</span></div>
  <div class="corte" aria-hidden="true"></div>
</section>"""


if __name__ == "__main__":
    main()
