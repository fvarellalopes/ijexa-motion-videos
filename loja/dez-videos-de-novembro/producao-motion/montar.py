"""Compõe um projeto HyperFrames editável por roteiro e exporta as legendas."""
from html import escape
from pathlib import Path
import json
import shutil
import sys
import wave

from PIL import Image, ImageFont, ImageOps

BASE = Path(__file__).resolve().parent
JOB = BASE.parent
HF_INSTALL = Path.home() / ".npm/_npx/b47a5b0a36a4b486/node_modules/hyperframes"
GSAP = HF_INSTALL / "dist/vendor/npm/gsap@3.15.0/dist/gsap.min.js"
LOGO = Path.home() / "OpenBot/Agents/AGENTE/reel-guias-v2/assets/logo-ijexa.png"
SERIF = Path("/usr/share/fonts/truetype/freefont/FreeSerif.ttf")
SANS = Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")

STAGE_WIDTH, STAGE_HEIGHT = 1080, 850

# Inteira: caixa proporcional (esquerda, topo, direita, fundo).
# Detalhe: centro (x, y) e largura como fração da foto original.
IMPERIAL = "braja-premium-de-oxum-modelo-imperial"
PILOT = [
    (0.0, 4.0, 5, "detail", (0.63, 0.40, 0.83)),
    (4.0, 8.6, 8, "detail", (0.50, 0.23, 0.72)),
    (8.6, 12.4, 3, "detail", (0.50, 0.54, 1.0)),
    (12.4, 16.8, 6, "whole", (0.015, 0.015, 0.985, 0.94)),
]


def get_source(slug, number):
    folder = JOB / "assets" / slug
    paths = sorted(folder.glob(f"{number:02d}.*"))
    if len(paths) != 1:
        raise ValueError(f"Identificador de foto ambíguo ou ausente: {slug} {number}")
    return paths[0]


def get_photo(slug, number, kind, framing, output):
    source = get_source(slug, number)
    with Image.open(source) as image:
        image = ImageOps.exif_transpose(image).convert("RGB")
        width, height = image.size
        if kind == "detail":
            cx, cy, span = framing
            crop_width = min(width, round(width * span), int(height * STAGE_WIDTH / STAGE_HEIGHT))
            crop_height = round(crop_width * STAGE_HEIGHT / STAGE_WIDTH)
            left = min(max(round(width * cx - crop_width / 2), 0), width - crop_width)
            top = min(max(round(height * cy - crop_height / 2), 0), height - crop_height)
            crop = (left, top, left + crop_width, top + crop_height)
        else:
            crop = tuple(round(v * dim) for v, dim in zip(framing, (width, height, width, height)))
        assert 0 <= crop[0] < crop[2] <= width and 0 <= crop[1] < crop[3] <= height
        cropped = image.crop(crop)
        edge = cropped.getpixel((max(0, cropped.width//22), max(0, cropped.height//20)))
        background = "#fdfdfc" if min(edge)>220 else "#211a16"
        cropped.save(output, quality=96, subsampling=0)
    return {"fonte": str(source.relative_to(JOB)), "original": [width, height],
            "recorte_px": crop, "fundo": background, "proporcao_tela": [STAGE_WIDTH, STAGE_HEIGHT]}


def title_parts(approved):
    for family in ("Brajá Premium de ", "Brajá Luxo de ", "Brajá 7 Fios de ",
                   "Guia Premium ", "Guia Luxo "):
        if approved.startswith(family):
            return family.rstrip().removesuffix(" de"), approved[len(family):]
    raise ValueError(f"Linha de produto desconhecida: {approved}")


def split_title(title):
    regular = ImageFont.truetype(str(SERIF), 78)
    compact = ImageFont.truetype(str(SERIF), 72)
    if regular.getlength(title) < 864:
        return title, ""
    if compact.getlength(title) < 864:
        return title, " long"
    raise ValueError(f"Nome excede largura: {title}")


def product_title(approved):
    label, name = title_parts(approved)
    if name == "Exu (Em Porcelana)":
        name = "Exu em porcelana"
    return label, *split_title(name)


def make_shots(script, voices):
    if script["id"] == "01":
        product = script["sequencia"][0]
        shots = [(product, *item) for item in PILOT]
        return shots, [0.30, 4.24, 8.84], 16.8, 21.0
    from planos import PLANOS
    group_count = len(script["sequencia"])
    content_end = 20.7 if group_count == 3 else 16.8
    end = content_end + 4.2
    slots = [round(content_end * i / group_count, 2) for i in range(group_count+1)]
    shots = []
    starts = []
    voice_index = 0
    for index, product in enumerate(script["sequencia"]):
        start, stop = slots[index:index+2]
        cues = PLANOS[product["slug"]]
        cut_times = [round(start + (stop-start)*fraction, 2) for fraction, *_ in cues]
        for cue_index, (_, number, kind, framing) in enumerate(cues):
            next_cut = cut_times[cue_index+1] if cue_index+1 < len(cues) else stop
            shots.append((product, cut_times[cue_index], next_cut, number, kind, framing))
        at = start + 0.28
        for _ in product["locucao"]:
            starts.append(at)
            at += voices[voice_index]["duration"] + 0.22
            voice_index += 1
        assert at < stop + 0.05, (script["id"], product["slug"], at, stop)
    return shots, starts, content_end, end


def mix_voice(folder, lines, times, seconds, target):
    rate = 24000
    silence = bytearray(round(rate * seconds) * 2)
    cues = []
    previous_end = 0
    for line, at in zip(lines, times, strict=True):
        with wave.open(str(folder / line["file"])) as stream:
            assert stream.getframerate() == rate and stream.getsampwidth() == 2 and stream.getnchannels() == 1
            audio = stream.readframes(stream.getnframes())
        first_sample = round(at * rate)
        last_sample = first_sample + len(audio)//2
        assert first_sample >= previous_end and last_sample <= len(silence)//2, (line["text"], at, seconds)
        silence[first_sample*2:last_sample*2] = audio
        previous_end = last_sample
        for count, cue in enumerate(line["cues"]):
            tail = 0.17 if count == len(line["cues"])-1 else 0
            cues.append((round(at + cue["at"], 3), min(seconds, round(at + cue["end"] + tail, 3)), cue["lines"]))
    with wave.open(str(target), "wb") as stream:
        stream.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        stream.writeframes(silence)
    assert all(a[1] <= b[0] for a, b in zip(cues, cues[1:]))
    return cues


def timestamp(seconds, separator):
    ms = round(seconds * 1000)
    return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d}{separator}{ms%1000:03d}"


def timed(name, start, end, track):
    return f'id="{name}" data-start="{start:.3f}" data-duration="{end-start:.3f}" data-track-index="{track}"'


def make_html(length, shots, captions, ending, script):
    clips, motion = [], []
    for index, shot in enumerate(shots):
        start, stop, approved, kind, image, back = shot
        ident = f"foto-{index+1:02d}"
        line, title, long = product_title(approved)
        clips.append(f"""<section class="clip shot" {timed(ident, start, stop, 0)}>
  <header class="title"><p class="line">{escape(line)}</p><h1 class="name{long}">{escape(title)}</h1></header>
  <div class="picture {kind}" style="--backdrop:{back}">
    <img src="assets/{image}" alt="{escape(approved)}">
  </div>
  <div class="lower"></div>
</section>""")
        # Move the photo only. Its name remains still during the cut and hold.
        seconds = round(stop-start, 3)
        if kind == "detail":
            motion.append(f'tl.fromTo("#{ident} img", {{scale:1.018}}, {{scale:1.064, duration:{seconds}, ease:"sine.out"}}, {start});')
        else:
            motion.append(f'tl.fromTo("#{ident} img", {{scale:0.997}}, {{scale:1.012, duration:{seconds}, ease:"sine.out"}}, {start});')
    cta = script["cta"]
    clips.append(f"""<section class="clip end" {timed("encerramento", ending, length, 0)}>
  <img class="seal" src="assets/logo.png" alt="Contas de Ijexá">
  <div class="end-copy">
    <h2 class="action">{escape(cta["tela"])}</h2>
    <p class="destination">{escape(cta["rodape"])}</p>
  </div>
  <div class="lower"></div>
</section>""")
    for index, (start, stop, lines) in enumerate(captions, 1):
        cue_html = "<br>".join(map(escape, lines))
        clips.append(f'<p class="clip caption" {timed(f"legenda-{index:02d}", start, stop, 2)}>{cue_html}</p>')
    clips.append(f'<audio class="clip" {timed("locucao", 0, length, 1)} src="assets/locucao.wav" data-volume="1"></audio>')
    joined_clips = "\n".join(clips)
    joined_motion = "\n".join(motion)
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>{escape(script["titulo"])}</title>
<link rel="stylesheet" href="estilo.css">
<script src="assets/gsap.min.js"></script>
</head>
<body>
<main id="ijexa" data-composition-id="ijexa" data-start="0" data-duration="{length}" data-width="1080" data-height="1920" data-fps="30">
{joined_clips}
</main>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{paused:true}});
{joined_motion}
tl.to({{}}, {{duration:{round(length-ending,3)}}}, {ending});
window.__timelines.ijexa = tl;
</script>
</body>
</html>
"""


def render_project(script, catalog):
    ident = script["id"]
    folder = BASE / "projetos" / ident
    assets = folder / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    for source, dest in [(GSAP, "gsap.min.js"), (LOGO, "logo.png"), (SERIF, SERIF.name), (SANS, SANS.name)]:
        shutil.copyfile(source, assets / dest)
    shutil.copyfile(BASE / "estilo.css", folder / "estilo.css")
    audio_folder = BASE / "audio" / ident
    lines = json.loads((audio_folder / "falas.json").read_text())
    shots, audio_times, ending, duration = make_shots(script, lines)
    end_voice_start = round(ending + 0.34, 3)
    captions = mix_voice(audio_folder, lines, [*audio_times, end_voice_start], duration, assets / "locucao.wav")
    outputs = []
    ledger = []
    for index, (product, start, stop, number, kind, framing) in enumerate(shots, 1):
        slug = product["slug"]
        approved = catalog[slug]
        assert approved["name"] == product["produto"] and approved["url"] == product["pagina"], slug
        assert number <= len(approved["image"]), (slug, number)
        filename = f"foto-{index:02d}.jpg"
        photo = get_photo(slug, number, kind, framing, assets / filename)
        outputs.append((start, stop, product["produto"], kind, filename, photo["fundo"]))
        ledger.append(dict(photo, inicio=start, fim=stop, produto=product["produto"], slug=slug,
                           url=product["pagina"], origem_imagem=approved["image"][number-1],
                           tipo=kind, arquivo=filename))
    (folder / "index.html").write_text(make_html(duration, outputs, captions, ending, script), encoding="utf-8")
    for ext, separator in (("srt", ","), ("vtt", ".")):
        chunks = ["WEBVTT\n\n"] if ext == "vtt" else []
        for index, (start, stop, text) in enumerate(captions, 1):
            chunks.extend([f"{index}\n", f"{timestamp(start,separator)} --> {timestamp(stop,separator)}\n",
                           "\n".join(text), "\n\n"])
        (folder / f"legenda.{ext}").write_text("".join(chunks), encoding="utf-8")
    (folder / "montagem.json").write_text(json.dumps(dict(
        id=ident, titulo=script["titulo"], duracao=duration, fim_inicio=ending, cta=script["cta"],
        planos=ledger, legendas=captions), ensure_ascii=False, indent=2))
    print(f"{ident} {duration}s | {len(ledger)} fotos | {len(captions)} legendas", flush=True)


def main():
    scripts = json.loads((JOB / "roteiros.json").read_text())
    catalog = {item["slug"]:item for item in json.loads((JOB / "catalogo.json").read_text())}
    picks = set(sys.argv[1:]) or {s["id"] for s in scripts}
    for script in scripts:
        if script["id"] in picks:
            render_project(script, catalog)


if __name__ == "__main__":
    main()
