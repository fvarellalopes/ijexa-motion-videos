#!/usr/bin/env python3
"""Add a catalog-photo slideshow to product CTAs without re-encoding audio."""
import argparse
import concurrent.futures
import json
import math
import os
import pathlib
import re
import shutil
import subprocess
import tempfile
import time
import zipfile

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent
WORKSPACE = ROOT.parent
PRODUCTS = ROOT / "produtos"
DELIVERIES = ROOT / "entregas"
MASTER = ROOT / "cta-slideshow"
PRICE_MANIFEST = ROOT / "precos-publicos-2026-12-04.json"
PROGRESS = ROOT / "atualizacao-cta-progresso.json"
REPORT = ROOT / "atualizacao-cta-relatorio.json"

# Twelve distinct catalog pieces; each public product page was checked on 2026-12-04.
SLIDE_SLUGS = [
    "braja-premium-de-oxum-modelo-imperial",
    "braja-de-exu-7-fios-guardiao-dos-caminhos",
    "braja-de-xango-7-fios",
    "braja-premium-de-iansa",
    "braja-premium-oxumare",
    "braja-luxo-de-pombagira",
    "guia-luxo-iemanja-rosa-branca",
    "guia-luxo-oxum-dourada-e-rosa",
    "guia-luxo-boiadeiro",
    "guia-luxo-oxossi",
    "guia-luxo-maria-mulambo",
    "guia-premium-maria-padilha",
]

LEGACY = [
    {
        "key": "maria-navalha",
        "video": WORKSPACE / "maria-navalha-reel-rodape" / "maria-navalha-reel-rodape.mp4",
        "project": WORKSPACE / "maria-navalha-reel-rodape",
        "archive": WORKSPACE / "maria-navalha-reel-rodape" / "projeto-maria-navalha-rodape.zip",
    },
    {
        "key": "pombagira-sete-saias",
        "video": WORKSPACE / "sete-saias-reel-final" / "pombagira-sete-saias-final.mp4",
        "project": WORKSPACE / "sete-saias-reel-final",
        "archive": WORKSPACE / "sete-saias-reel-final" / "projeto-pombagira-sete-saias-final.zip",
    },
]


def run(cmd, *, capture=False):
    return subprocess.run(cmd, check=True, text=True, capture_output=capture)


def load_json(path, default):
    try:
        return json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return default


def write_json(path, value):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    os.replace(tmp, path)


def price_rows():
    rows = load_json(PRICE_MANIFEST, [])
    by_slug = {row["slug"]: row for row in rows}
    chosen = []
    for slug in SLIDE_SLUGS:
        row = by_slug.get(slug)
        if not row or float(row.get("price_brl", 0)) <= 149 or not row.get("images"):
            raise ValueError(f"Produto sem preço/foto confirmado acima de R$149: {slug}")
        chosen.append(row)
    return chosen


def source_for(slug):
    assets = PRODUCTS / slug / "assets"
    candidates = sorted(assets.glob("galeria-1.*"))
    if not candidates:
        raise FileNotFoundError(f"Foto principal não encontrada para {slug}")
    return candidates[0]


def four_values(values):
    if len(values) == 1:
        return values * 4
    if len(values) == 2:
        return [values[0], values[1], values[0], values[1]]
    if len(values) == 3:
        return [values[0], values[1], values[2], values[1]]
    return values[:4]


def parse_radius(value, width, height):
    if not value:
        return [(0, 0)] * 4
    halves = value.split("/", 1)
    horizontal = four_values(halves[0].split())
    vertical = four_values(halves[1].split()) if len(halves) > 1 else horizontal

    def dimension(token, size):
        token = token.strip()
        if token.endswith("%"):
            return float(token[:-1]) * size / 100
        if token.endswith("px"):
            return float(token[:-2])
        return float(token or 0)

    return [(dimension(horizontal[i], width), dimension(vertical[i], height)) for i in range(4)]


def rounded_mask(width, height, radii):
    scale = 3
    w, h = width * scale, height * scale
    corners = [(rx * scale, ry * scale) for rx, ry in radii]
    tl, tr, br, bl = corners

    def arc(cx, cy, rx, ry, begin, end):
        if rx <= 0 or ry <= 0:
            return [(cx, cy)]
        return [
            (round(cx + rx * math.cos(math.radians(a))), round(cy + ry * math.sin(math.radians(a))))
            for a in range(begin, end + 1, 5)
        ]

    points = [(round(tl[0]), 0), (round(w - tr[0]), 0)]
    points += arc(w - tr[0], tr[1], tr[0], tr[1], -90, 0)
    points += [(w, round(h - br[1]))]
    points += arc(w - br[0], h - br[1], br[0], br[1], 0, 90)
    points += [(round(bl[0]), h)]
    points += arc(bl[0], h - bl[1], bl[0], bl[1], 90, 180)
    points += [(0, round(tl[1]))]
    points += arc(tl[0], tl[1], tl[0], tl[1], 180, 270)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon(points, fill=255)
    return mask.resize((width, height), Image.Resampling.LANCZOS)


def make_panel(source, destination, width, height, radii):
    with Image.open(source) as original:
        photo = original.convert("RGB")
        fitted = ImageOps.contain(photo, (max(1, width - 36), max(1, height - 36)), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (width, height), (255, 253, 249, 255))
        canvas.paste(fitted, ((width - fitted.width) // 2, (height - fitted.height) // 2))
        canvas.putalpha(rounded_mask(width, height, radii))
        destination.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(destination, "WEBP", quality=89, method=6)


def make_preview(rows, sources):
    sheet = Image.new("RGB", (3 * 420, 4 * 310), "#f2e8dc")
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(str(WORKSPACE / "sete-saias-reel-final" / "assets" / "sans.otf"), 19)
    except OSError:
        font = ImageFont.load_default()
    for i, (row, source) in enumerate(zip(rows, sources)):
        x, y = (i % 3) * 420, (i // 3) * 310
        with Image.open(source) as original:
            photo = ImageOps.contain(original.convert("RGB"), (390, 260), Image.Resampling.LANCZOS)
        sheet.paste(photo, (x + (390 - photo.width) // 2 + 15, y + (260 - photo.height) // 2 + 4))
        draw.text((x + 14, y + 268), f"{row['title'][:36]} · R${row['price_brl']:.2f}", font=font, fill="#2b101f")
    MASTER.mkdir(parents=True, exist_ok=True)
    sheet.save(MASTER / "preview.jpg", quality=91)


def make_master_assets():
    rows = price_rows()
    sources = [source_for(row["slug"]) for row in rows]
    MASTER.mkdir(parents=True, exist_ok=True)
    radius = parse_radius("30% 30% 3% 3% / 20% 20% 3% 3%", 1008, 870)
    for i, source in enumerate(sources, 1):
        make_panel(source, MASTER / f"slide-{i:02}.webp", 1008, 870, radius)
    make_preview(rows, sources)
    manifest = [
        {"index": i, "slug": row["slug"], "title": row["title"], "price_brl": row["price_brl"],
         "product_url": row["url"], "asset": f"assets/cta-slideshow/slide-{i:02}.webp"}
        for i, row in enumerate(rows, 1)
    ]
    write_json(MASTER / "selecionadas.json", manifest)
    return rows, sources


def final_section(html_text):
    pattern = re.compile(r'<section id="([^"]+)" class="([^"]+)"([^>]*)>(.*?)</section>', re.S)
    for match in pattern.finditer(html_text):
        if "final" in match.group(2).split():
            attrs = match.group(3)
            start = re.search(r'data-start="([0-9.]+)"', attrs)
            duration = re.search(r'data-duration="([0-9.]+)"', attrs)
            if not start or not duration:
                raise ValueError("Cena final sem tempos de entrada/saída")
            return match, float(start.group(1)), float(duration.group(1))
    raise ValueError("Cena de CTA final não localizada no projeto")


def css_rules(css):
    return [(selector.strip(), body) for selector, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css)]


def css_properties(css, classes):
    props = {}
    classes = set(classes.split())
    for selector, body in css_rules(css):
        apply = selector == ".janela"
        if selector == ".final .janela" and "final" in classes:
            apply = True
        if selector == ".duas.final .janela" and {"duas", "final"}.issubset(classes):
            apply = True
        if apply:
            for name, value in re.findall(r"([\w-]+)\s*:\s*([^;]+)", body):
                props[name.strip()] = value.strip()
    return props


def px(value):
    match = re.match(r"([0-9.]+)px", value or "")
    if not match:
        raise ValueError(f"Medida CSS em px não reconhecida: {value}")
    return int(round(float(match.group(1))))


def project_layout(project_dir, final_classes):
    css = (project_dir / "visual.css").read_text()
    props = css_properties(css, final_classes)
    width, height = 1080, 1920
    left, top, panel_width = px(props["left"]), px(props["top"]), px(props["width"])
    bottom = px(props["bottom"])
    panel_height = height - top - bottom
    footer = re.search(r"\.rodape\s*\{([^}]*)\}", css, re.S)
    footer_top = px(re.search(r"top\s*:\s*([^;]+)", footer.group(1)).group(1)) if footer and re.search(r"top\s*:\s*([^;]+)", footer.group(1)) else 1640
    radii = parse_radius(props.get("border-radius"), panel_width, panel_height)
    return {"x": left, "y": top, "w": panel_width, "h": panel_height,
            "radii": radii, "label_y": footer_top - 120, "canvas_w": width, "canvas_h": height}


def make_label(destination, font_path, y):
    canvas = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    box = (290, y, 790, y + 48)
    draw.rounded_rectangle(box, radius=14, fill=(35, 13, 29, 230), outline=(200, 152, 101, 180), width=2)
    font = ImageFont.truetype(str(font_path), 24)
    draw.text((540, y + 24), "Outras peças do catálogo", font=font, fill=(230, 185, 134, 255), anchor="mm")
    canvas.save(destination, "PNG", optimize=True)


def update_motion(text):
    marker = '  const wide = shot.matches(".inteira, .final");'
    if "const slidePhotos" in text:
        return text
    block = '''
  const slidePhotos = [...shot.querySelectorAll(".slide-photo")];
  if (slidePhotos.length) {
    const slideStep = duration / slidePhotos.length;
    slidePhotos.forEach((photo, slideIndex) => {
      const slideStart = start + slideStep * slideIndex;
      timeline.set(photo, { opacity: 0 }, start);
      timeline.set(photo, { opacity: 1 }, slideStart);
      if (slideIndex < slidePhotos.length - 1) {
        timeline.set(photo, { opacity: 0 }, slideStart + slideStep);
      }
    });
  }
'''
    if marker not in text:
        raise ValueError("Não encontrei o ponto seguro para a animação do slideshow")
    return text.replace(marker, marker + block, 1)


def stage_project(project_dir, staging_dir, rows, sources):
    ignore = shutil.ignore_patterns(".hyperframes", "revisao", "*.mp4", "*.zip", "__pycache__")
    shutil.copytree(project_dir, staging_dir, ignore=ignore)
    html_path = staging_dir / "index.html"
    html_text = html_path.read_text()
    match, start, duration = final_section(html_text)
    geometry = project_layout(staging_dir, match.group(2))

    slide_dir = staging_dir / "assets" / "cta-slideshow"
    slide_dir.mkdir(parents=True, exist_ok=True)
    for i, source in enumerate(sources, 1):
        target = slide_dir / f"slide-{i:02}.webp"
        if geometry["w"] == 1008 and geometry["h"] == 870:
            shutil.copy2(MASTER / f"slide-{i:02}.webp", target)
        else:
            make_panel(source, target, geometry["w"], geometry["h"], geometry["radii"])
    label_path = slide_dir / "label.png"
    make_label(label_path, staging_dir / "assets" / "sans.otf", geometry["label_y"])

    section = match.group(0)
    img_block = re.search(r'<div class="image-motion"[^>]*>.*?</div>', section, re.S)
    if not img_block:
        raise ValueError("Não localizei a área de foto da cena final")
    images_markup = "\n".join(
        f'<img class="slide-photo" data-slide-index="{i-1}" src="assets/cta-slideshow/slide-{i:02}.webp" '
        'alt="Foto de outra peça do catálogo" aria-hidden="true">'
        for i in range(1, len(rows) + 1)
    )
    replacement = f'<div class="image-motion" data-layout-allow-overflow>{images_markup}</div>'
    section = section[:img_block.start()] + replacement + section[img_block.end():]
    if "catalogo-cta-label" not in section:
        label_markup = '<p class="catalogo-cta-label">Outras peças do catálogo</p>'
        inserted = re.sub(r'(</div>\s*</div>)(\s*<h2 class="titulo")', r'\1' + label_markup + r'\2', section, count=1)
        if inserted == section:
            section = section.replace("</section>", label_markup + "</section>")
        else:
            section = inserted
    html_text = html_text[:match.start()] + section + html_text[match.end():]
    html_path.write_text(html_text)

    css_path = staging_dir / "visual.css"
    css = css_path.read_text()
    if ".catalogo-cta-label" not in css:
        css += f'''\n
.slide-photo {{ opacity: 0; }}
.final .slide-photo {{ width: 100%; height: 100%; object-fit: contain; inset: 0; }}
.catalogo-cta-label {{
  position: absolute; z-index: 7; top: {geometry['label_y']}px; left: 290px; width: 500px; height: 48px;
  margin: 0; display: flex; align-items: center; justify-content: center;
  color: #e6b986; background: #230d1de8; border: 2px solid #c89865b3; border-radius: 14px;
  font: 24px/1 Sans, sans-serif; letter-spacing: .01em;
}}
'''
        css_path.write_text(css)

    motion_path = staging_dir / "motion.js"
    motion_path.write_text(update_motion(motion_path.read_text()))

    plans_path = staging_dir / "planos.json"
    plans = load_json(plans_path, [])
    if isinstance(plans, list):
        for shot in plans:
            if "final" in str(shot.get("modo", "")).split():
                shot["slideshow_catalogo"] = [
                    {"arquivo": f"assets/cta-slideshow/slide-{i:02}.webp", "produto": row["title"],
                     "preco_publicado_brl": row["price_brl"]}
                    for i, row in enumerate(rows, 1)
                ]
                break
        write_json(plans_path, plans)
    selection_path = staging_dir / "cta-slideshow-selecionadas.json"
    write_json(selection_path, [{"slug": row["slug"], "title": row["title"],
                                  "price_brl": row["price_brl"], "url": row["url"]} for row in rows])
    project_note = staging_dir / "PROJETO.md"
    note = project_note.read_text() if project_note.exists() else ""
    marker_note = "## Revisão visual do CTA"
    if marker_note not in note:
        note += ("\n\n## Revisão visual do CTA\n\n"
                 "O encerramento alterna 12 fotos reais de peças do catálogo com preço público acima de R$149. "
                 "A legenda ‘Outras peças do catálogo’ identifica a seleção. A faixa de áudio do MP4 original "
                 "foi copiada sem reprocessamento; a fala, a trilha e as legendas não foram editadas.\n")
        project_note.write_text(note)
    return staging_dir, geometry, start, duration


def audio_hash(path):
    result = run(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0", "-c:a", "copy",
                  "-f", "hash", "-hash", "sha256", "-"], capture=True)
    return result.stdout.strip().split("=", 1)[-1]


def probe(path):
    result = run(["ffprobe", "-v", "error", "-show_entries",
                  "format=duration:stream=codec_name,codec_type,width,height,sample_rate,channels,duration",
                  "-of", "json", str(path)], capture=True)
    return json.loads(result.stdout)


def render_video(source_video, target_video, staging_dir, geometry, start, duration):
    slides = [staging_dir / "assets" / "cta-slideshow" / f"slide-{i:02}.webp" for i in range(1, len(SLIDE_SLUGS) + 1)]
    label = staging_dir / "assets" / "cta-slideshow" / "label.png"
    with tempfile.TemporaryDirectory(prefix="cta-apng-", dir=ROOT) as temp:
        frames = [Image.open(image).convert("RGBA") for image in slides]
        centiseconds = max(len(frames), round(duration * 100))
        base, remainder = divmod(centiseconds, len(frames))
        delays = [(base + (i < remainder)) * 10 for i in range(len(frames))]
        apng = pathlib.Path(temp) / "slideshow.png"
        frames[0].save(apng, "PNG", save_all=True, append_images=frames[1:],
                       duration=delays, loop=0, disposal=2, blend=0, optimize=False, compress_level=1)
        for frame in frames:
            frame.close()

        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-filter_complex_threads", "1",
               "-filter_threads", "1", "-y", "-i", str(source_video),
               "-ignore_loop", "0", "-i", str(apng), "-loop", "1", "-framerate", "30", "-i", str(label)]
        end = start + duration
        graph = [
            "[0:v]setpts=PTS-STARTPTS[v0]",
            f"[1:v]setpts=PTS-STARTPTS+{start:.6f}/TB[slides]",
            f"[v0][slides]overlay=x={geometry['x']}:y={geometry['y']}:format=auto:eof_action=pass:shortest=0:"
            f"enable='between(t,{start:.6f},{end:.6f})'[v1]",
            f"[v1][2:v]overlay=x=0:y=0:format=auto:eof_action=pass:shortest=0:"
            f"enable='between(t,{start:.6f},{end:.6f})'[vout]",
        ]
        cmd += ["-filter_complex", ";".join(graph), "-map", "[vout]", "-map", "0:a:0",
                "-map_metadata", "0", "-c:v", "libx264", "-threads:v", "1", "-preset", "ultrafast", "-crf", "21",
                "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "copy", "-movflags", "+faststart",
                "-t", f"{probe(source_video)['format']['duration']}", str(target_video)]
        run(cmd)


def validate_video(old_video, new_video, before_audio_hash):
    metadata = probe(new_video)
    streams = metadata.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not video or (video.get("width"), video.get("height")) != (1080, 1920):
        raise ValueError("MP4 revisado não está em 1080x1920")
    if not audio:
        raise ValueError("MP4 revisado perdeu a faixa de áudio")
    if audio_hash(new_video) != before_audio_hash:
        raise ValueError("A faixa de áudio mudou durante a revisão visual")
    old_dur = float(probe(old_video)["format"]["duration"])
    new_dur = float(metadata["format"]["duration"])
    if abs(old_dur - new_dur) > 0.06:
        raise ValueError(f"Duração mudou: {old_dur:.3f}s -> {new_dur:.3f}s")
    run(["ffmpeg", "-v", "error", "-xerror", "-i", str(new_video), "-f", "null", "-"])
    return {"duration": new_dur, "video_codec": video.get("codec_name"),
            "audio_codec": audio.get("codec_name"), "audio_sha256_packets": before_audio_hash,
            "dimensions": [video["width"], video["height"]]}


def zip_project(staging_dir, target_zip):
    with zipfile.ZipFile(target_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(staging_dir.rglob("*")):
            if not path.is_file() or ".hyperframes" in path.parts or "revisao" in path.parts:
                continue
            archive.write(path, path.relative_to(staging_dir))
    with zipfile.ZipFile(target_zip) as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"ZIP inválido em {bad}")
    return target_zip.stat().st_size


def sync_project(stage, project):
    for rel in ["index.html", "motion.js", "visual.css", "planos.json", "PROJETO.md", "cta-slideshow-selecionadas.json"]:
        src = stage / rel
        if src.exists():
            target = project / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)
    src_assets = stage / "assets" / "cta-slideshow"
    target_assets = project / "assets" / "cta-slideshow"
    shutil.copytree(src_assets, target_assets, dirs_exist_ok=True)


def update_one(item, rows, sources):
    started = time.monotonic()
    video, project, archive = item["video"], item["project"], item["archive"]
    if not video.exists() or not project.exists() or not archive.exists():
        raise FileNotFoundError(f"Par local incompleto: {item['key']}")
    before_hash = audio_hash(video)
    with tempfile.TemporaryDirectory(prefix="cta-stage-", dir=ROOT) as temp:
        stage = pathlib.Path(temp) / "project"
        _, geometry, start, duration = stage_project(project, stage, rows, sources)
        fd, video_temp_name = tempfile.mkstemp(prefix=video.stem + ".cta-", suffix=".mp4", dir=video.parent)
        os.close(fd)
        video_temp = pathlib.Path(video_temp_name)
        fd, zip_temp_name = tempfile.mkstemp(prefix=archive.stem + ".cta-", suffix=".zip", dir=archive.parent)
        os.close(fd)
        zip_temp = pathlib.Path(zip_temp_name)
        try:
            render_video(video, video_temp, stage, geometry, start, duration)
            checked = validate_video(video, video_temp, before_hash)
            zip_size = zip_project(stage, zip_temp)
            sync_project(stage, project)
            os.replace(video_temp, video)
            os.replace(zip_temp, archive)
        finally:
            video_temp.unlink(missing_ok=True)
            zip_temp.unlink(missing_ok=True)
    return {"slug": item["key"], "status": "ok", "duration": checked["duration"],
            "cta_start": start, "cta_duration": duration, "slideshow_photos": len(rows),
            "audio_sha256_packets": checked["audio_sha256_packets"],
            "audio_unchanged": True, "dimensions": checked["dimensions"],
            "mp4_bytes": video.stat().st_size, "zip_bytes": archive.stat().st_size,
            "zip_members_valid": True, "seconds": round(time.monotonic() - started, 2),
            "updated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}


def targets():
    found = []
    for video in sorted(DELIVERIES.glob("*.mp4")):
        slug = video.stem
        project = PRODUCTS / slug
        archive = DELIVERIES / f"{slug}-projeto.zip"
        if project.exists() and archive.exists():
            found.append({"key": slug, "video": video, "project": project, "archive": archive})
    found.extend([item for item in LEGACY if item["video"].exists()])
    return found


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--slug", help="Atualiza apenas um produto (MP4 ou projeto antigo)")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    rows, sources = make_master_assets()
    todo = targets()
    if args.slug:
        todo = [item for item in todo if item["key"] == args.slug]
    if args.limit:
        todo = todo[:args.limit]
    results = load_json(PROGRESS, {})
    todo = [item for item in todo if args.force or results.get(item["key"], {}).get("status") != "ok"]

    def process(item):
        try:
            return update_one(item, rows, sources)
        except Exception as error:
            return {"slug": item["key"], "status": "error", "error": f"{type(error).__name__}: {error}",
                    "updated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}

    workers = max(1, min(args.workers, 4, len(todo) or 1))
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
        futures = {executor.submit(process, item): item for item in todo}
        for future in concurrent.futures.as_completed(futures):
            item = futures[future]
            result = future.result()
            results[item["key"]] = result
            write_json(PROGRESS, results)
            print(item["key"], result["status"], result.get("error", ""), flush=True)

    all_targets = targets()
    completed = sum(results.get(item["key"], {}).get("status") == "ok" for item in all_targets)
    summary = {"target_count": len(all_targets), "completed_count": completed,
               "slides": [{"slug": row["slug"], "price_brl": row["price_brl"]} for row in rows],
               "results": results, "updated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    write_json(REPORT, summary)
    print(f"completed {completed}/{len(all_targets)}", flush=True)


if __name__ == "__main__":
    main()
