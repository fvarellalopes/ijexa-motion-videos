"""Monta a composição com as palavras alinhadas pelo Fish Audio."""
import html
import json
import math
from pathlib import Path
import subprocess
import tempfile
import unicodedata
import wave

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
FPS = 30
LEAD = .10


def normalize(word):
    decomposed = unicodedata.normalize("NFKD", word.casefold())
    return "".join(char for char in decomposed if char.isalnum())


def timecode(time):
    total = round(time * 1000)
    seconds, milliseconds = divmod(total, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{milliseconds:03}"


def index_for_phrase(words, phrase):
    phrase_words = [normalize(word) for word in phrase.split()]
    for start in range(len(words) - len(phrase_words) + 1):
        if words[start:start + len(phrase_words)] == phrase_words:
            return start
    raise ValueError(f"Trecho ausente no texto aprovado: {phrase}")


def captions(words, timings, length):
    lines = (ROOT / "legendas.txt").read_text().splitlines()
    if words != " ".join(lines).split():
        raise ValueError("As legendas precisam preservar o roteiro aprovado.")
    first = 0
    for cue, text in enumerate(lines, 1):
        stop = first + len(text.split())
        start = timings[first]["start"] + LEAD
        next_start = timings[stop]["start"] + LEAD if stop < len(words) else length
        end = min(next_start, max(start + .88, timings[stop - 1]["end"] + LEAD + .09))
        yield cue, start, end, text
        first = stop


def section(shot, index, start, duration):
    title = html.escape(shot["titulo"]).replace("\n", "<br>")
    image = f"galeria-{shot['imagem']}.jpg"
    zoom = shot["zoom"]
    x, y = shot["foco"]
    viewport_width = 1008
    viewport_top = (
        400 if shot["modo"] == "final" else
        356 if shot["modo"] == "abertura" else
        369 if "\n" in shot["titulo"] else 293
    )
    viewport_height = 1465 - viewport_top
    width = viewport_width * zoom * 1.06
    height = width * 4 / 3
    left = max(viewport_width - width, min(0, viewport_width / 2 - x * width))
    top = max(viewport_height - height, min(0, viewport_height / 2 - y * height))
    sign = '<p class="assinatura">@contasdeijexa</p>' if shot["modo"] == "final" else ""
    double = "duas" if "\n" in shot["titulo"] else ""
    return f"""<section id="plano-{index:02}" class="clip cena {shot['tema']} {shot['modo']} {double}"
    data-start="{start:.6f}" data-duration="{duration:.6f}" data-track-index="0">
  <div class="moldura" aria-hidden="true"></div>
  <div class="janela" data-layout-allow-overflow><div class="image-motion" data-layout-allow-overflow>
    <img src="assets/{image}" alt="Fotografia real da Guia Luxo 3 Fios da Pombagira Cigana Sete Saias"
        style="--img-w:{width:.2f}px;--img-x:{left:.2f}px;--img-y:{top:.2f}px">
  </div></div>
  <h2 class="titulo"><span>{title}</span></h2>
  {sign}
  <div class="lamina" aria-hidden="true"></div>
</section>"""


def main():
    words = (ROOT / "narracao.txt").read_text().split()
    aligned = json.loads((ROOT / "tempos-fish.json").read_text())
    normalized = [normalize(word) for word in words]
    if normalized != [normalize(word["text"]) for word in aligned]:
        raise SystemExit("O alinhamento não corresponde ao roteiro aprovado.")
    with wave.open(str(ASSETS / "voz.wav")) as voice:
        voice_duration = voice.getnframes() / voice.getframerate()
    length = math.ceil((voice_duration + LEAD + 1.18) * FPS) / FPS
    plan = json.loads((ROOT / "planos.json").read_text())
    indices = [index_for_phrase(normalized, shot["fala"]) for shot in plan]
    times = [0] + [round((aligned[i]["start"] + LEAD) * FPS) / FPS for i in indices[1:]]
    sections = [section(shot, i, start, end - start)
                for i, (shot, start, end) in enumerate(zip(plan, times, times[1:] + [length]), 1)]
    cues = list(captions(words, aligned, length))
    subtitle_tags = [
        f'<p id="legenda-{cue}" class="clip legenda" data-start="{start:.6f}" '
        f'data-duration="{end-start:.6f}" data-track-index="1">{html.escape(text)}</p>'
        for cue, start, end, text in cues
    ]
    srt = [f"{cue}\n{timecode(start)} --> {timecode(end)}\n{text}\n" for cue, start, end, text in cues]
    output = (ROOT / "modelo.html.in").read_text().replace("@DURACAO@", f"{length:.6f}")
    output = output.replace("@CENAS@", "\n".join(sections)).replace("@LEGENDAS@", "\n".join(subtitle_tags))
    (ROOT / "index.html").write_text(output)
    (ROOT / "sete-saias.srt").write_text("\n".join(srt))
    (ROOT / "cortes.json").write_text(json.dumps(times, indent=2) + "\n")
    with tempfile.TemporaryDirectory() as temporary:
        premaster = Path(temporary) / "premaster.wav"
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-i", str(ASSETS / "voz.wav"),
            "-stream_loop", "-1", "-i", str(ASSETS / "trilha.wav"),
            "-filter_complex",
            "[0:a]aresample=48000,highpass=f=70,acompressor=threshold=0.16:ratio=2.2:attack=10:release=130,"
            "volume=1.40,adelay=100:all=1[voz];"
            f"[1:a]aresample=48000,volume=0.09,afade=t=in:d=0.35,afade=t=out:st={length-1.3}:d=1.28[mus];"
            "[voz][mus]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.88:level=0:latency=1",
            "-t", f"{length:.6f}", str(premaster),
        ], check=True)
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-i", str(premaster),
            "-af", "loudnorm=I=-16:TP=-1.5:LRA=9", "-ar", "48000",
            str(ASSETS / "mix.wav"),
        ], check=True)
    print(f"{length:.2f} s, {len(sections)} planos, {len(cues)} legendas e {len(aligned)} palavras conferidas.")


if __name__ == "__main__":
    main()
