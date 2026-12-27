#!/usr/bin/env python3
"""Rebuild and render the open catalog projects without producing ZIP archives."""
from __future__ import annotations

import argparse
import html
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request

REPO = pathlib.Path(__file__).resolve().parents[1]
CATALOG = REPO / "projetos-editaveis" / "catalogo-videos"
PROJECTS = CATALOG / "produtos"
BASE = CATALOG / "roteiros-base.json"
REVIEW = CATALOG / "revisao-de-roteiros.csv"
OUTPUTS = pathlib.Path(os.environ.get("IJEXA_VIDEO_OUTPUTS", REPO / "renders")).resolve()
sys.path.insert(0, str(REPO / "tools"))
import montar_catalogo as legacy  # noqa: E402

COMPLETED = {
    "guia-luxo-3-fios-pombagira-cigana-sete-saias",
    "guia-premium-maria-navalha",
}
FPS = 30
LEAD = legacy.LEAD
THEMES = ["vinho", "papel", "noite"]


def image_files(project: pathlib.Path) -> list[pathlib.Path]:
    return sorted(
        [path for path in (project / "assets").glob("galeria-[0-9]*")
         if "-upright" not in path.stem],
        key=lambda path: int(re.search(r"galeria-(\d+)", path.stem).group(1)),
    )


def download_gallery(product: dict, project: pathlib.Path) -> list[pathlib.Path]:
    assets = project / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    for index, url in enumerate(product.get("images", []), 1):
        existing = list(assets.glob(f"galeria-{index}.*"))
        existing = [path for path in existing if "-upright" not in path.stem]
        if existing:
            continue
        suffix = pathlib.PurePosixPath(urllib.parse.urlparse(url).path).suffix.lower() or ".jpg"
        if suffix not in {".jpg", ".jpeg", ".png", ".webp", ".avif"}:
            suffix = ".jpg"
        path = assets / f"galeria-{index}{suffix}"
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=45) as response:
            content = response.read()
        if len(content) < 1000:
            raise RuntimeError(f"Empty product photo {index}: {product['slug']}")
        path.write_bytes(content)
    return image_files(project)


def read_slide_catalog(project: pathlib.Path, has_product_photo: bool) -> list[dict]:
    if not has_product_photo:
        # These 17 projects must remain text-only, including during the CTA.
        shutil.rmtree(project / "assets" / "cta-slideshow", ignore_errors=True)
        (project / "cta-slideshow-selecionadas.json").unlink(missing_ok=True)
        return []
    path = project / "cta-slideshow-selecionadas.json"
    if not path.exists():
        return []
    slides = json.loads(path.read_text(encoding="utf-8"))
    slides = [item for item in slides if float(item.get("price_brl", 0)) > 149]
    for index, slide in enumerate(slides, 1):
        image = project / "assets" / "cta-slideshow" / f"slide-{index:02}.webp"
        if not image.exists():
            raise RuntimeError(f"Missing CTA slide asset {index}: {project.name}")
    return slides


def scene_html(shot: dict, index: int, start: float, duration: float, slug: str) -> str:
    title = html.escape(shot["titulo"]).replace("\n", "<br>")
    mode = shot["modo"]
    theme = shot["tema"]
    classes = ["clip", "cena", *mode.split(), theme]
    if "\n" in shot["titulo"]:
        classes.append("duas")
    if shot["titulo"].count("\n") >= 2:
        classes.append("tres-linhas")
    if not shot["titulo"]:
        classes.append("sem-titulo")
    image = html.escape(shot["arquivo"])
    css_vars = ""
    if mode == "macro":
        x, y = shot.get("foco", [0.5, 0.5])
        css_vars = f' style="--img-pos:{x * 100:.0f}% {y * 100:.0f}%"'
    photo_class = " class=\"foto-produto\"" if shot.get("foto_real") else ""
    alt = (f"Fotografia real da peça {html.escape(slug.replace('-', ' '))}"
           if shot.get("foto_real") else
           f"Cartela tipográfica para {html.escape(slug.replace('-', ' '))}")
    slides = []
    if shot.get("slideshow_catalogo"):
        for slide_index, slide in enumerate(shot["slideshow_catalogo"], 1):
            slide_title = html.escape(slide.get("produto", "outra peça do catálogo"))
            slides.append(
                f'<img class="slide-photo" data-slide-index="{slide_index-1}" '
                f'src="assets/cta-slideshow/slide-{slide_index:02}.webp" '
                f'alt="Foto de {slide_title}" aria-hidden="true">'
            )
    slide_markup = "\n".join(slides)
    label = '<p class="catalogo-cta-label">Outras peças do catálogo</p>' if slides else ""
    return f'''<section id="plano-{index:02}" class="{' '.join(classes)}" data-start="{start:.6f}" data-duration="{duration:.6f}" data-track-index="0">
 <div class="moldura" aria-hidden="true"></div>
 <div class="janela" data-layout-allow-overflow><div class="image-motion" data-layout-allow-overflow>
  <img src="assets/{image}" alt="{alt}"{photo_class}{css_vars}>
  {slide_markup}
 </div></div>{label}<h2 class="titulo"><span>{title}</span></h2><div class="lamina" aria-hidden="true"></div>
</section>'''


def scene_plan(product: dict, project: pathlib.Path, images: list[pathlib.Path], slides: list[dict], length: float, aligned: list[dict]) -> list[dict]:
    aligned_tokens = [
        {"text": token, "start": word["start"], "end": word["end"]}
        for word in aligned for token in legacy.norm_tokens(word["text"])
    ]
    tokens = [token["text"] for token in aligned_tokens]
    block_1_2_count = len(legacy.norm_tokens(" ".join(legacy.plain(text) for text in product["audio_blocks"][:2])))
    if block_1_2_count >= len(tokens):
        raise RuntimeError(f"CTA block alignment missing for {product['slug']}")
    cta_start = max(0, aligned_tokens[block_1_2_count]["start"] + LEAD)
    title = legacy.display_title(product["title"])
    description = product.get("description_clean", "")
    if not images:
        card = project / "assets" / "catalogo-sem-foto.svg"
        card_name = card.name
        # Three typography-only cards: product, source-listed specifications, CTA.
        block_1_count = len(legacy.norm_tokens(legacy.plain(product["audio_blocks"][0])))
        block_2_start = aligned_tokens[block_1_count]["start"] + LEAD if block_1_count < len(aligned_tokens) else cta_start
        return [
            {"fala": legacy.plain(product["audio_blocks"][0]), "titulo": title, "arquivo": card_name, "foco": [0.5, 0.5], "zoom": 1.0, "tema": "vinho", "modo": "abertura inteira", "foto_real": False, "start": 0},
            {"fala": legacy.plain(product["audio_blocks"][1]), "titulo": "Detalhes da ficha", "arquivo": card_name, "foco": [0.5, 0.5], "zoom": 1.0, "tema": "papel", "modo": "inteira", "foto_real": False, "start": block_2_start},
            {"fala": legacy.plain(product["audio_blocks"][2]), "titulo": "Mande um direct\nou WhatsApp", "arquivo": card_name, "foco": [0.5, 0.5], "zoom": 1.0, "tema": "noite", "modo": "final", "foto_real": False, "start": cta_start},
        ]

    if not images:
        raise RuntimeError(f"Missing product photos for {product['slug']}")
    visual_shots = max(5, len(images) + 1, min(11, round(cta_start / 1.8)))
    detail_count = visual_shots - 1
    shots = []
    for index in range(detail_count):
        if len(images) == 1:
            photo_index = 0
            mode = "abertura inteira" if index == 0 else "macro"
            focal_positions = [(0.50, 0.36), (0.50, 0.50), (0.50, 0.64), (0.48, 0.45)]
            focus = focal_positions[(index - 1) % len(focal_positions)] if index else [0.5, 0.5]
        else:
            if len(images) <= detail_count:
                photo_index = index % len(images)
            else:
                photo_index = round(index * (len(images) - 1) / max(1, detail_count - 1))
                photo_index = min(photo_index, len(images) - 1)
            mode = "abertura inteira" if index == 0 else ("macro" if index % 2 else "inteira")
            focus = [0.5, (0.38, 0.52, 0.65)[index % 3]]
        shots.append({
            "fala": "", "titulo": title if index == 0 else "",
            "arquivo": images[photo_index].name, "foco": focus,
            "zoom": 1.0, "tema": THEMES[index % len(THEMES)],
            "modo": mode, "foto_real": True, "start": cta_start * index / visual_shots,
            "galeria_indice": photo_index + 1,
        })
    # Finish on the complete product, using the first public gallery image unchanged.
    shots.append({
        "fala": "", "titulo": "Vista completa", "arquivo": images[0].name,
        "foco": [0.5, 0.5], "zoom": 1.0, "tema": "vinho",
        "modo": "inteira", "foto_real": True,
        "start": cta_start * (visual_shots - 1) / visual_shots,
        "galeria_indice": 1,
    })
    # The CTA remains over a quick slideshow of real catalog photos priced above R$ 149.
    last = {
        "fala": legacy.plain(product["audio_blocks"][2]),
        "titulo": "Mande um direct\nou WhatsApp",
        "arquivo": images[0].name, "foco": [0.5, 0.5], "zoom": 1.0,
        "tema": "noite", "modo": "final", "foto_real": True,
        "start": cta_start, "slideshow_catalogo": [
            {"produto": item["title"], "preco_publicado_brl": item["price_brl"], "arquivo": f"assets/cta-slideshow/slide-{index:02}.webp"}
            for index, item in enumerate(slides, 1)
        ],
    }
    shots.append(last)
    return shots


def write_scene_css(project: pathlib.Path) -> None:
    css_path = project / "visual.css"
    css = css_path.read_text(encoding="utf-8")
    marker = "/* DETAIL-FRAME-REVISION */"
    if marker not in css:
        css += f"\n{marker}\n"
        css += ".macro img.foto-produto { width:100%; height:100%; inset:0; object-fit:cover; object-position:var(--img-pos,50% 50%); }\n"
        css += ".macro .janela { background:#21131a; }\n"
        css += ".macro .foto-produto { transform:scale(1.27); transform-origin:var(--img-pos,50% 50%); }\n"
        css += ".macro.sem-titulo .titulo { display:none; }\n"
        css += ".sem-titulo .titulo { display:none; }\n"
        css += ".cena:not(.final) .slide-photo { display:none; }\n"
        css += ".final .foto-produto { width:100%; height:100%; object-fit:contain; inset:0; }\n"
        css += ".final .janela { background:#21131a; }\n"
        css += ".abertura .titulo { top:64px; font-size:86px; line-height:.94; }\n"
        css += ".abertura.tres-linhas .titulo { top:60px; font-size:74px; line-height:.94; }\n"
        css += ".cena:has(img[src$='catalogo-sem-foto.svg']) .janela { background:#32101f; }\n"
        css_path.write_text(css, encoding="utf-8")


def build_project(product: dict) -> float:
    slug = product["slug"]
    project = PROJECTS / slug
    photo_expected = bool(product.get("images"))
    images = download_gallery(product, project) if photo_expected else []
    if photo_expected and not images:
        raise RuntimeError(f"Gallery is empty: {slug}")
    slides = read_slide_catalog(project, photo_expected)
    if not photo_expected and not (project / "assets/catalogo-sem-foto.svg").exists():
        raise RuntimeError(f"Text card missing: {slug}")

    length = legacy.build(project, product)
    aligned = json.loads((project / "tempos-fish.json").read_text(encoding="utf-8"))
    shots = scene_plan(product, project, images, slides, length, aligned)
    for index, shot in enumerate(shots):
        if "start" not in shot:
            shot["start"] = 0
    # Ensure starts are strictly increasing and keep the CTA on the existing voice.
    starts = [round(shot["start"] * FPS) / FPS for shot in shots]
    starts[0] = 0
    for index in range(1, len(starts)):
        starts[index] = max(starts[index], starts[index - 1] + 1 / FPS)
    starts = [min(start, length - 0.15) for start in starts]

    old_html = (project / "index.html").read_text(encoding="utf-8")
    caption_match = re.search(r'<div class="legendas"[^>]*>\s*(.*?)\s*</div>', old_html, flags=re.S)
    if not caption_match:
        raise RuntimeError(f"Caption layer missing after audio build: {slug}")
    caption_html = caption_match.group(1)
    template = (project / "modelo.html.in").read_text(encoding="utf-8")
    title_html = html.escape(product["title"])
    template = template.replace("Pombagira Sete Saias | Contas de Ijexá", title_html)
    template = template.replace("@DURACAO@", f"{length:.6f}")
    scene_markup = []
    for index, shot in enumerate(shots):
        end = starts[index + 1] if index + 1 < len(starts) else length
        if end <= starts[index]:
            end = starts[index] + 1 / FPS
        scene_markup.append(scene_html(shot, index + 1, starts[index], end - starts[index], slug))
    template = template.replace("@CENAS@", "\n".join(scene_markup))
    template = template.replace("@LEGENDAS@", caption_html)
    template = template.replace('data-composition-id="sete-saias"', f'data-composition-id="{slug}"')
    (project / "index.html").write_text(template, encoding="utf-8")
    write_scene_css(project)
    (project / "planos.json").write_text(json.dumps(shots, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (project / "PROJETO.md").write_text(
        f"# {product['title']}\n\n"
        f"Projeto vertical 9:16 com {len(images)} fotografia(s) real(is) da galeria pública. "
        "O percurso alterna enquadramentos abertos e closes feitos sobre essas mesmas fotos; "
        "a peça inteira volta ao quadro antes da chamada final. Os cortes não redistribuem nem alteram contas ou pingentes.\n\n"
        "A chamada final usa fotos reais de outras peças do catálogo acima de R$ 149. "
        "Quando não há foto na ficha, o vídeo usa somente cartela tipográfica.\n\n"
        f"Fonte do produto: {product.get('url', '')}\n\n"
        "Arquivos centrais: `index.html`, `visual.css`, `motion.js`, `planos.json`, `narracao.txt`, "
        "blocos de áudio em `audio/` e fotos em `assets/`. Render: `npx hyperframes render . --output video.mp4`.\n",
        encoding="utf-8",
    )
    return length


def check_project(project: pathlib.Path) -> str:
    check = subprocess.run(["npx", "hyperframes", "check", "--json", str(project)], capture_output=True, text=True)
    (project / "revisao-check.json").write_text(check.stdout or check.stderr, encoding="utf-8")
    try:
        report = json.loads(check.stdout)
        errors = sum(report.get(section, {}).get("errorCount", 0) for section in ["lint", "runtime", "layout", "motion", "contrast", "craft", "audio"])
    except (json.JSONDecodeError, TypeError):
        errors = 1
    if check.returncode and errors:
        return f"check_failed:{check.returncode}"
    return "check_ok"


def render_project(product: dict, quality: str = "standard", run_check: bool = True, already_built: bool = False) -> str:
    project = PROJECTS / product["slug"]
    output = OUTPUTS / f"{product['slug']}.mp4"
    temp_output = output.with_name(output.stem + ".revised.tmp.mp4")
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    if already_built:
        match = re.search(r'<main\b[^>]*data-duration="([\d.]+)"', (project / "index.html").read_text())
        if not match:
            raise ValueError("A composição não informa a duração")
        length = float(match[1])
    else:
        length = build_project(product)
    if run_check:
        status = check_project(project)
        if status != "check_ok":
            return status
    render = subprocess.run([
        "npx", "hyperframes", "render", str(project), "--output", str(temp_output),
        "--quality", quality, "--protocol-timeout=1200000", "--skill", "hyperframes",
        "--workers", "1", "--frames-cache-dir", "off",
    ], capture_output=True, text=True)
    (project / "revisao-render.log").write_text(render.stdout + render.stderr, encoding="utf-8")
    if render.returncode or not temp_output.exists():
        temp_output.unlink(missing_ok=True)
        return f"render_failed:{render.returncode}"
    probe = subprocess.run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height",
        "-of", "json", str(temp_output),
    ], capture_output=True, text=True)
    if probe.returncode:
        temp_output.unlink(missing_ok=True)
        return "ffprobe_failed"
    metadata = json.loads(probe.stdout)
    if not any(stream.get("codec_type") == "video" and stream.get("width") == 1080 and stream.get("height") == 1920 for stream in metadata.get("streams", [])):
        temp_output.unlink(missing_ok=True)
        return "invalid_video_dimensions"
    if not any(stream.get("codec_type") == "audio" for stream in metadata.get("streams", [])):
        temp_output.unlink(missing_ok=True)
        return "missing_audio"
    decode = subprocess.run(["ffmpeg", "-v", "error", "-i", str(temp_output), "-f", "null", "-"], capture_output=True, text=True)
    if decode.returncode:
        temp_output.unlink(missing_ok=True)
        return "decode_failed"
    temp_output.replace(output)
    (project / "revisao-ffprobe.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return f"ok:{length:.1f}s"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--slug")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--build-only", action="store_true")
    parser.add_argument("--render-built", action="store_true", help="Render the saved composition without rebuilding it")
    parser.add_argument("--skip-current", action="store_true", help="Reuse a validated video newer than its composition")
    parser.add_argument("--quality", default="standard")
    args = parser.parse_args()
    products = json.loads(BASE.read_text(encoding="utf-8"))
    targets = [item for item in products if item["slug"] not in COMPLETED]
    if args.slug:
        targets = [item for item in targets if item["slug"] == args.slug]
    if args.limit:
        targets = targets[:args.limit]
    failures = 0
    for index, product in enumerate(targets):
        try:
            project = PROJECTS / product["slug"]
            output = OUTPUTS / f"{product['slug']}.mp4"
            if args.build_only:
                length = build_project(product)
                result = f"built:{length:.1f}s"
            elif args.skip_current and output.is_file() and output.stat().st_mtime_ns >= (project / "index.html").stat().st_mtime_ns:
                result = "existing:validated"
            else:
                result = render_project(product, args.quality, run_check=index == 0, already_built=args.render_built)
        except Exception as error:
            result = f"error:{type(error).__name__}:{error}"
            failures += 1
        print(f"{product['slug']} {result}", flush=True)
        if result.startswith(("check_failed", "render_failed", "ffprobe_failed", "invalid_", "missing_", "decode_failed")):
            failures += 1
    print(f"finished={len(targets)} failures={failures}", flush=True)
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
