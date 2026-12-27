import html
import json
import re
from pathlib import Path

from PIL import Image

root = Path(__file__).resolve().parent
comp = root / "composicao"
time = json.loads((root / "tempos.json").read_text())
shots = [
    ("Contas de Ijexá", "Exus e Pombagiras", "Detalhe do Brajá Premium de Exu", "exu", None),
    ("Cristais em contagens de sete", "Exu", "Contagens de cristais no Brajá Premium de Exu", "exu", (115, 447, 425, 825)),
    ("Firmas de vidro", "Exu", "Firma preta com vermelho", "exu", (132, 778, 474, 1195)),
    ("Chicote de cristais", "Exu", "Chicote de cristais vermelhos e pretos", "exu", (207, 361, 723, 990)),
    ("Caveiras entre os cristais", "Exu", "Closes das duas caveiras vermelhas entre os cristais do brajá de Exu Caveira", "exu", (142, 645, 257, 785)),
    ("Pingente de Exu Caveira", "Exu", "Pingente prateado de Exu Caveira", "exu", (280, 1110, 663, 1577)),
    ("Rosas no brajá", "Pombagira", "Uma rosa vermelha e uma rosa preta", "pombagira", (169, 699, 795, 1463)),
    ("Contas crioulas e firmas", "Pombagira", "Contas crioulas douradas e firmas vermelhas", "pombagira", (125, 370, 474, 796)),
    ("Chicote de cristais", "Pombagira", "Chicote de cristais vermelhos e pretos", "pombagira", (230, 370, 758, 1014)),
    ("Caveiras entre os cristais", "Pombagira", "Close de uma caveira preta entre os cristais", "pombagira", (433, 1030, 769, 1440)),
    ("Caveiras no chicote", "Pombagira", "Close de caveiras vermelhas em uma seção do chicote", "pombagira", (149, 441, 460, 820)),
    ("Pingente de tridente", "Pombagira", "Tridente de Pombagira com strass", "pombagira", (300, 1170, 625, 1566)),
]
sprites = '<div class="sprites" aria-hidden="true">' + ''.join(
    f'<i class="sprite {"spark" if i in (1, 3, 5) else "bead"} s{i}"></i>'
    for i in range(1, 9)
) + '</div>'
document = [f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>Exus e Pombagiras · Contas de Ijexá</title>
<link rel="stylesheet" href="estilo.css"><script src="assets/gsap.min.js"></script></head><body>
<main id="ijexa" data-composition-id="ijexa" data-start="0" data-duration="{time['duration']:.9f}" data-width="1080" data-height="1920" data-fps="30">''']
animations = ['window.__timelines = window.__timelines || {}; const tl = gsap.timeline({paused:true});']
for i, scene in enumerate(time["scenes"], 1):
    start, length = scene["start"], scene["duration"]
    scene_id = f"plano-{i}"
    if i <= len(shots):
        label, title, alt, product, crop = shots[i - 1]
        framing = "cover"
        if crop is not None:
            with Image.open(root.parent / "qa" / f"{product}-original.png") as photo:
                photo.crop(crop).convert("RGB").save(comp / "assets" / f"foto-{i}.jpg", quality=95)
        image_tags = f'<img src="assets/foto-{i}.jpg" alt="{alt}">'
        if i == 5:
            with Image.open(root.parent / "qa" / "exu-original.png") as photo:
                photo.crop((680, 645, 795, 785)).convert("RGB").save(comp / "assets/foto-5-outro-lado.jpg", quality=95)
            image_tags += '<img class="outro-lado" src="assets/foto-5-outro-lado.jpg" alt="Caveira vermelha do outro lado do brajá">'
            cut = start + round(length * 15) / 30
            animations.append(f'tl.set("#{scene_id} .outro-lado", {{opacity:1}}, {cut});')
        document.append(f'''<section class="clip shot {product}" id="{scene_id}" data-start="{start:.9f}" data-duration="{length:.9f}" data-track-index="0">
{sprites}<header class="plaque"><p class="label">{label}</p><h1>{title}</h1></header><div class="line"></div>
<div class="panel {framing}">{image_tags}</div><div class="iris" aria-hidden="true"></div>
</section>''')
        animations.extend([
            f'tl.fromTo("#{scene_id} .panel img", {{scale:1}}, {{scale:{1.065 if i == 1 else 1.036}, x:{-7 if i % 2 else 7}, duration:{length}, ease:"sine.inOut"}}, {start});',
            f'tl.from("#{scene_id} .line", {{scaleX:.03, duration:.47, ease:"power3.out"}}, {start});',
            f'tl.fromTo("#{scene_id} .iris", {{opacity:.55}}, {{opacity:0, duration:.36, ease:"power2.out"}}, {start});',
        ])
    else:
        document.append(f'''<section class="clip shot end" id="{scene_id}" data-start="{start:.9f}" data-duration="{length:.9f}" data-track-index="0">
{sprites}<img class="seal" src="assets/logo-ijexa.png" alt="Contas de Ijexá">
<div class="end-copy"><h2>Personalize<br><span>seu brajá</span></h2><div class="canais"><div class="contact"><small>WhatsApp</small>(46) 92000-2084</div><div class="contact"><small>Instagram</small>@contasdeijexa</div></div></div>
</section>''')
        animations.append(f'tl.from("#{scene_id} .seal", {{scale:.87, opacity:.6, duration:.53, ease:"power2.out"}}, {start});')
        animations.append(f'tl.from("#{scene_id} .end-copy", {{y:37, opacity:.45, duration:.48, ease:"power2.out"}}, {start});')
    animations.extend([
        f'tl.fromTo("#{scene_id} .sprite", {{scale:.27, opacity:.16, y:23, rotate:-18}}, {{scale:1, opacity:1, y:2, rotate:5, stagger:.042, duration:.72, ease:"power3.out"}}, {start});',
        f'tl.to("#{scene_id} .sprite", {{y:-31, scale:.72, rotate:33, opacity:.44, duration:2.45, stagger:.03, ease:"sine.inOut"}}, {start + .9});',
    ])
emphasis = ("exus e pombagiras", "contagens de sete", "firmas de vidro", "chicote", "Exu Caveira", "caveiras", "rosas", "contas crioulas douradas", "firmas vermelhas", "tridente", "Pombagira com strass", "WhatsApp", "Instagram")
pattern = re.compile("|".join(map(re.escape, emphasis)))
for i, cue in enumerate(time["captions"], 1):
    start = cue["start"]
    length = cue["end"] - start
    caption = pattern.sub(lambda m: f"<strong>{m[0]}</strong>", html.escape(cue["text"]))
    caption_class = "caption-end" if start >= time["scenes"][-1]["start"] else ""
    document.append(f'<div id="legenda-{i}" class="caption clip {caption_class}" data-start="{start:.9f}" data-duration="{length:.9f}" data-track-index="2"><b>{caption}</b></div>')
    animations.append(f'tl.from("#legenda-{i} b", {{y:10, duration:.15, ease:"power2.out"}}, {start});')

document.append(f'<audio class="clip" id="locucao" data-start="0" data-duration="{time["duration"]:.9f}" data-track-index="1" src="assets/narracao.wav"></audio></main>')
document.append('<script>\n' + '\n'.join(animations) + '\nwindow.__timelines.ijexa = tl;\n</script></body></html>')
(comp / "index.html").write_text("\n".join(document))

script = ["# Exus e Pombagiras", "", "Narração em português brasileiro com Ivete, da ElevenLabs.", "",
          "| Início | Imagem | Narração |", "| --- | --- | --- |"]
phrases = json.loads((root / "roteiro.json").read_text())
for i, (scene, lines) in enumerate(zip(time["scenes"], phrases, strict=True)):
    image = shots[i][2] if i < len(shots) else "Marca e convite para personalizar pelo WhatsApp ou Instagram"
    start = f'{scene["start"]:.2f}'.replace(".", ",")
    script.append(f'| {start} s | {image} | {" ".join(lines)} |')
script.extend(["", "[Brajá Premium de Exu](https://contasdeijexa.com.br/product/braja-premium-de-exu/)",
               "[Brajá Premium de Pombagira](https://contasdeijexa.com.br/product/braja-premium-de-pombagira/)",
               "[WhatsApp da Contas de Ijexá](https://wa.me/5546920002084)",
               "[Instagram da Contas de Ijexá](https://www.instagram.com/contasdeijexa/)"])
(root / "Roteiro-Exus-e-Pombagiras.md").write_text("\n".join(script) + "\n")
