#!/usr/bin/env python3
"""Build an editable HyperFrames project and MP4 for each prepared product."""
import argparse
import html
import json
import math
import pathlib
import re
import shutil
import subprocess
import tempfile
import unicodedata
import wave
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent
BASE = ROOT.parent / "sete-saias-reel-final"
PRODUCTS = json.loads((ROOT / "roteiros-base.json").read_text())
COMPLETED = {"guia-luxo-3-fios-pombagira-cigana-sete-saias", "guia-premium-maria-navalha"}
FPS = 30
LEAD = .1
PAUSE = .28


def norm(word):
    decomposed = unicodedata.normalize("NFKD", word.casefold())
    return "".join(c for c in decomposed if c.isalnum())


def norm_tokens(text):
    # Split punctuation, slash-separated names and decimal dimensions the same way
    # Fish Audio may expose them as separate alignment segments.
    return [norm(part) for part in re.findall(r"[^\W\d_]+|\d+", text, flags=re.UNICODE) if norm(part)]


def plain(text):
    return re.sub(r"^\[[^]]+\]\s*", "", text).strip().replace("—", " ")


def timecode(t):
    total = round(t * 1000)
    seconds, millis = divmod(total, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{millis:03}"


def split_cues(text, max_chars=58):
    words = text.split()
    lines, current = [], []
    for word in words:
        candidate = " ".join(current + [word])
        if current and len(candidate) > max_chars:
            lines.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(" ".join(current))
    if len(lines) > 1 and len(lines[-1].split()) <= 2 and len(lines[-2] + " " + lines[-1]) <= 62:
        last=lines.pop()
        lines[-1]=lines[-1]+" "+last
    return lines


def upright_detail_image(path, product):
    family=product["title"].casefold()
    if not any(name in family for name in ["guia", "brajá", "braja", "terço", "terco", "patuá", "patua"]):
        return path.name
    result=subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","json",str(path)],capture_output=True,text=True)
    try:
        stream=json.loads(result.stdout)["streams"][0]
        if stream["width"] <= stream["height"] * 1.12:
            return path.name
    except Exception:
        return path.name
    output=path.with_name(path.stem+"-upright.jpg")
    if not output.exists():
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(path),"-vf","transpose=1","-q:v","2",str(output)],check=True)
    return output.name


def split_title(text, limit=22):
    words = text.split()
    lines, current = [], []
    for word in words:
        if current and len(" ".join(current + [word])) > limit:
            lines.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(" ".join(current))
    return "\n".join(lines[:3])


def display_title(text):
    title=text.split(" — ")[0].strip()
    m=re.match(r"^(Guia de Proteção(?: de)?|Guia de Cristais|Guia Luxo|Guia Premium|Guia|Brajá Premium|Brajá Luxo|Brajá|Patuá de Retrovisor|Jóia de quartinha|Joia de quartinha|Terço)\s*(.*)$",title,re.I)
    if not m:
        return split_title(title,20)
    kind,rest=m.group(1),m.group(2).strip()
    if kind.casefold() == "brajá" and re.match(r"^(?:de|do|da|dos|das)\s+",rest,re.I):
        tokens=rest.split()
        first="Brajá de " + (tokens[1] if len(tokens)>1 else "")
        second=" ".join(tokens[2:])
        return "\n".join([line for line in [first.strip(),split_title(second,20).replace("\n"," ")] if line])
    rest=re.sub(r"^(?:de|do|da|dos|das)\s+", "",rest,flags=re.I)
    if "Patuá" in kind: kind="Patuá de Retrovisor"
    if "quartinha" in kind.casefold(): kind="Joia de Quartinha"
    first=split_title(kind,20).replace("\n"," ")
    second="\n".join(split_title(rest,20).splitlines()[:2])
    return "\n".join([line for line in [first,second] if line])


def detail_title(description):
    parts=[part.strip(" ,.;·–-") for part in re.split(r"[,.;·]",description) if part.strip(" ,.;·–-")]
    candidate=parts[1] if len(parts)>1 else ""
    candidate=re.sub(r"^(?:com|em|e|na|no|de)\s+", "", candidate, flags=re.I)
    if not candidate or candidate.casefold().startswith(("feito", "personaliza", "produção", "producao")):
        return "Detalhes da\npeça"
    words=candidate.split()[:4]
    if not words:return "Detalhes da\npeça"
    return "\n".join(split_title(" ".join(words),18).splitlines()[:2])


def copy_common(project):
    assets = project / "assets"
    source = BASE / "assets"
    for name in ["logo.png", "italico.otf", "estreita.otf", "sans.otf", "gsap.min.js", "trilha.wav"]:
        if not (assets / name).exists():
            shutil.copy2(source / name, assets / name)
    for name in ["visual.css", "motion.js", "modelo.html.in", "LICENCA-FONTES.txt"]:
        shutil.copy2(BASE / name, project / name)
    css = (project / "visual.css").read_text()
    css = css.replace("top: 1480px; left: 104px", "top: 1290px; left: 104px")
    css = css.replace("bottom: 455px;", "bottom: 650px;")
    css = css.replace("font: 108px/.89 Narrow", "font: 88px/.90 Narrow")
    css = css.replace("font-size: 126px;", "font-size: 106px;")
    css = css.replace("font-size: 87px;", "font-size: 78px;")
    (project / "visual.css").write_text(css)
    template = (project / "modelo.html.in").read_text()
    template = template.replace('<footer class="rodape" data-layout-allow-overlap>',
                                '<footer class="rodape" data-layout-allow-overlap data-layout-allow-safe-zone>')
    (project / "modelo.html.in").write_text(template)


def read_audio(project, product):
    audio_dir = project / "audio"
    transcripts, words, wavs = [], [], []
    for i, raw in enumerate(product["audio_blocks"], 1):
        text = plain(raw)
        transcripts.append(text)
        with wave.open(str(audio_dir / f"bloco-{i:02}.wav"), "rb") as f:
            wavs.append((f.getparams(), f.readframes(f.getnframes())))
        events = json.loads((audio_dir / f"bloco-{i:02}-tempos.json").read_text())
        offset = sum(len(frames) / (rate * channels * width) for params, frames in wavs[:-1]
                     for channels, width, rate in [(params.nchannels, params.sampwidth, params.framerate)]) + PAUSE * (i - 1)
        for event in events:
            local_offset = event.get("chunk_audio_offset_sec", 0)
            for segment in event["alignment"]["segments"]:
                words.append({"text": segment["text"], "start": offset + local_offset + segment["start"],
                              "end": offset + local_offset + segment["end"]})
    expected = norm_tokens(" ".join(transcripts))
    actual = [token for w in words for token in norm_tokens(w["text"])]
    if expected != actual:
        raise ValueError(f"Audio alignment differs from script for {product['slug']}")
    fmt = wavs[0][0]
    if any(w[0].nchannels != fmt.nchannels or w[0].sampwidth != fmt.sampwidth or w[0].framerate != fmt.framerate for w in wavs):
        raise ValueError("Audio blocks have incompatible PCM parameters")
    silence = b"\0" * round(fmt.framerate * fmt.nchannels * fmt.sampwidth * PAUSE)
    audio_path = project / "assets" / "voz.wav"
    with wave.open(str(audio_path), "wb") as out:
        out.setparams(fmt)
        for i, (_, frames) in enumerate(wavs):
            if i:
                out.writeframes(silence)
            out.writeframes(frames)
    return transcripts, words, audio_path


def scene_html(shot, index, start, duration, slug):
    title = html.escape(shot["titulo"]).replace("\n", "<br>")
    x, y = shot["foco"]
    full = shot["modo"].endswith("inteira") or shot["modo"] == "final"
    classes = " ".join([c for c in shot["modo"].split() if c] + (["duas"] if "\n" in shot["titulo"] else []))
    image = html.escape(shot["arquivo"])
    alt = (f"Foto real de {html.escape(slug.replace('-', ' '))}" if shot.get("foto_real")
           else f"Cartela tipográfica de catálogo para {html.escape(slug.replace('-', ' '))}")
    if full:
        style = ""
    else:
        style = f"style=\"--img-w:1060px;--img-x:-26px;--img-y:-70px\""
    sign = ""
    return f'''<section id="plano-{index:02}" class="clip cena {classes} {shot['tema']}"
 data-start="{start:.6f}" data-duration="{duration:.6f}" data-track-index="0">
 <div class="moldura" aria-hidden="true"></div>
 <div class="janela" data-layout-allow-overflow><div class="image-motion" data-layout-allow-overflow>
 <img src="assets/{image}" alt="{alt}" {style}>
 </div></div><h2 class="titulo"><span>{title}</span></h2>{sign}<div class="lamina" aria-hidden="true"></div></section>'''


def build(project, product):
    copy_common(project)
    transcripts, aligned, voice_path = read_audio(project, product)
    script = " ".join(transcripts)
    (project / "narracao.txt").write_text(script + "\n")
    cue_lines = [cue for text in transcripts for cue in split_cues(text)]
    aligned_tokens = [{"text": token, "start": w["start"], "end": w["end"]}
                      for w in aligned for token in norm_tokens(w["text"])]
    if norm_tokens(" ".join(cue_lines)) != [token for w in aligned_tokens for token in norm_tokens(w["text"])]:
        raise ValueError("Caption phrases do not match voice alignment")
    (project / "legendas.txt").write_text("\n".join(cue_lines) + "\n")
    with wave.open(str(voice_path), "rb") as audio:
        voice_duration = audio.getnframes() / audio.getframerate()
    length = math.ceil((voice_duration + LEAD + 1.18) * FPS) / FPS

    local_images = sorted((project / "assets").glob("galeria-*"), key=lambda p: int(re.search(r"(\d+)", p.stem).group(1)))
    if not local_images:
        if product.get("images"):
            raise ValueError("Product photos were listed but did not download")
        card = project / "assets" / "catalogo-sem-foto.svg"
        card.write_text('''<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">
<defs><linearGradient id="bg" x2="0.18" y2="1"><stop stop-color="#32101f"/><stop offset="1" stop-color="#110d16"/></linearGradient><radialGradient id="glow"><stop stop-color="#9f7150" stop-opacity=".48"/><stop offset="1" stop-color="#32101f" stop-opacity="0"/></radialGradient></defs>
<rect width="1080" height="1920" fill="url(#bg)"/><circle cx="800" cy="670" r="600" fill="url(#glow)"/>
<circle cx="540" cy="900" r="370" fill="none" stroke="#d0a86e" stroke-opacity=".30" stroke-width="2"/><circle cx="540" cy="900" r="300" fill="none" stroke="#d0a86e" stroke-opacity=".16" stroke-width="2"/>
<path d="M0 1500 Q540 1300 1080 1500" fill="none" stroke="#d0a86e" stroke-opacity=".18" stroke-width="3"/>
<text x="540" y="245" text-anchor="middle" fill="#ead7b5" font-family="sans-serif" font-size="30" letter-spacing="8">CONTAS DE IJEXÁ</text>
<rect x="100" y="100" width="880" height="1720" rx="34" fill="none" stroke="#d0a86e" stroke-opacity=".45" stroke-width="2"/>
</svg>''')
        image_names = [card.name]
        middle_image = card.name
        photo_real = False
    else:
        image_names = [p.name for p in local_images]
        middle_image=upright_detail_image(project/"assets"/image_names[min(1,len(image_names)-1)],product)
        photo_real = True
    description = product.get("description_clean", "")
    detail = " ".join((re.split(r"[,.;]", description)[0].strip() or product["title"]).split()[:4])
    shots = [
        {"fala": " ".join(plain(product["audio_blocks"][0]).split()[:4]), "titulo": display_title(product["title"]),
         "arquivo": image_names[0], "foco": [.5,.5], "zoom":1.0, "tema":"vinho", "modo":"abertura inteira", "foto_real":photo_real},
        {"fala": " ".join(plain(product["audio_blocks"][1]).split()[:4]), "titulo": detail_title(description),
         "arquivo": middle_image, "foco":[.5,.5], "zoom":1.0, "tema":"papel", "modo":"inteira", "foto_real":photo_real},
        {"fala": " ".join(plain(product["audio_blocks"][2]).split()[:4]), "titulo":"Mande um direct\nou WhatsApp",
         "arquivo": image_names[0], "foco":[.5,.5], "zoom":1.0, "tema":"noite", "modo":"final", "foto_real":photo_real},
    ]
    normalized = [token for w in aligned for token in norm_tokens(w["text"])]
    starts=[]
    for shot in shots:
        needle=norm_tokens(shot["fala"])
        pos=next((j for j in range(len(normalized)-len(needle)+1) if normalized[j:j+len(needle)]==needle),None)
        if pos is None: raise ValueError(f"Scene phrase not aligned: {shot['fala']}")
        starts.append(aligned_tokens[pos]["start"] + LEAD)
    starts[0]=0
    starts=[round(t*FPS)/FPS for t in starts]
    scenes=[scene_html(shot,i+1,starts[i],(starts[i+1] if i+1<len(starts) else length)-starts[i],product['slug'])
            for i,shot in enumerate(shots)]

    first=0; cues=[]; srt=[]
    for i,text in enumerate(cue_lines,1):
        count=sum(len(norm_tokens(word)) for word in text.split()); stop=first+count
        start=aligned_tokens[first]["start"]+LEAD
        next_start=aligned_tokens[stop]["start"]+LEAD if stop<len(aligned_tokens) else length
        end=min(next_start,max(start+.88,aligned_tokens[stop-1]["end"]+LEAD+.09))
        cues.append(f'<p id="legenda-{i}" class="clip legenda" data-start="{start:.6f}" data-duration="{end-start:.6f}" data-track-index="1">{html.escape(text)}</p>')
        srt.append(f"{i}\n{timecode(start)} --> {timecode(end)}\n{text}\n")
        first=stop
    template=(project/"modelo.html.in").read_text()
    template=template.replace("Pombagira Sete Saias | Contas de Ijexá",html.escape(product["title"]))
    template=template.replace("@DURACAO@",f"{length:.6f}").replace("@CENAS@","\n".join(scenes)).replace("@LEGENDAS@","\n".join(cues))
    template=template.replace('data-composition-id="sete-saias"',f'data-composition-id="{product["slug"]}"')
    (project/"index.html").write_text(template)
    motion=(project/"motion.js").read_text().replace('window.__timelines["sete-saias"]',f'window.__timelines["{product["slug"]}"]')
    (project/"motion.js").write_text(motion)
    (project/"planos.json").write_text(json.dumps(shots,ensure_ascii=False,indent=2)+"\n")
    (project/(product["slug"]+".srt")).write_text("\n".join(srt))
    (project/"tempos-fish.json").write_text(json.dumps(aligned,ensure_ascii=False,indent=2)+"\n")
    (project/"galeria-fontes.json").write_text(json.dumps(product["images"],ensure_ascii=False,indent=2)+"\n")
    source_urls = product.get("source_urls", [product["url"]])
    source_lines = "\n".join(f"- {url}" for url in source_urls)
    visual_note = ("fotografias reais da ficha pública" if product.get("images") else
                   "cartelas tipográficas, pois a ficha pública não apresenta foto da peça")
    (project/"PROJETO.md").write_text(
        f"# {product['title']}\n\nProjeto vertical 9:16 feito com {visual_note} e locução em três blocos, "
        f"com alinhamentos e legendas separados. Referências usadas na revisão do texto:\n\n{source_lines}\n\n"
        "Arquivos centrais: `index.html`, `visual.css`, `motion.js`, `planos.json`, `narracao.txt`, "
        "arquivos de áudio em `audio/`, e fotos em `assets/`. Render local com `npx hyperframes render . --output video.mp4`.\n"
    )
    with tempfile.TemporaryDirectory() as temporary:
        premaster=pathlib.Path(temporary)/"premaster.wav"
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(voice_path),"-stream_loop","-1","-i",str(project/"assets/trilha.wav"),
          "-filter_complex", "[0:a]aresample=48000,highpass=f=70,acompressor=threshold=0.16:ratio=2.2:attack=10:release=130,volume=1.40,adelay=100:all=1[voz];"
          f"[1:a]aresample=48000,volume=0.09,afade=t=in:d=0.35,afade=t=out:st={length-1.3}:d=1.28[mus];"
          "[voz][mus]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.88:level=0:latency=1", "-t",f"{length:.6f}",str(premaster)],check=True)
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(premaster),"-af","loudnorm=I=-16:TP=-1.5:LRA=9","-ar","48000",str(project/"assets/mix.wav")],check=True)
    return length


def render(product, quality, do_check=True):
    project=ROOT/"produtos"/product["slug"]
    ready=all((project/"audio"/f"bloco-{i:02}.wav").exists() for i in range(1,4))
    if not ready: return "waiting_audio"
    video=ROOT/"entregas"/(product["slug"]+".mp4")
    video.parent.mkdir(parents=True,exist_ok=True)
    archive=ROOT/"entregas"/(product["slug"]+"-projeto.zip")
    if video.exists() and archive.exists() and (project/"index.html").exists():
        return "existing"
    if video.exists() and not archive.exists():
        # A timed-out HyperFrames render can leave an incomplete MP4 behind.
        video.unlink()
    length=build(project,product)
    if do_check:
        check=subprocess.run(["npx","hyperframes","check","--json",str(project)],capture_output=True,text=True)
        (project/"revisao-check.json").write_text(check.stdout or check.stderr)
        try:
            report=json.loads(check.stdout)
            errors=sum(report.get(section,{}).get("errorCount",0) for section in ["lint","runtime","layout","motion","contrast","craft","audio"])
        except Exception:
            errors=1
        if check.returncode and errors:
            return f"check_failed:{check.returncode}"
    result=subprocess.run(["npx","hyperframes","render",str(project),"--output",str(video),"--quality",quality,
                           "--protocol-timeout=1200000","--skill","hyperframes"],capture_output=True,text=True)
    (project/"revisao-render.log").write_text(result.stdout+result.stderr)
    if result.returncode: return f"render_failed:{result.returncode}"
    probe=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration:stream=codec_type,width,height,sample_rate","-of","json",str(video)],capture_output=True,text=True)
    if probe.returncode: return "ffprobe_failed"
    metadata=json.loads(probe.stdout)
    (project/"revisao-ffprobe.json").write_text(json.dumps(metadata,indent=2))
    if not any(s.get("codec_type")=="video" and s.get("width")==1080 and s.get("height")==1920 for s in metadata.get("streams",[])):
        return "invalid_video_dimensions"
    if not any(s.get("codec_type")=="audio" for s in metadata.get("streams",[])):
        return "missing_audio"
    decode=subprocess.run(["ffmpeg","-v","error","-i",str(video),"-f","null","-"],capture_output=True,text=True)
    if decode.returncode: return "decode_failed"
    with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
        for path in project.rglob("*"):
            if path.is_file() and ".hyperframes" not in path.parts and path.name not in {"revisao-render.log","revisao-check.json","revisao-ffprobe.json"}:
                z.write(path,path.relative_to(project))
    return f"ok:{length:.1f}s"


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--slug")
    parser.add_argument("--quality",default="standard")
    parser.add_argument("--limit",type=int)
    parser.add_argument("--force",action="store_true")
    parser.add_argument("--check-all",action="store_true")
    parser.add_argument("--include-no-photos",action="store_true",help="also render text-led cards for products without photos")
    args=parser.parse_args()
    targets=[p for p in PRODUCTS if (p["images"] or args.include_no_photos) and p["slug"] not in COMPLETED]
    if args.slug: targets=[p for p in targets if p["slug"]==args.slug]
    if args.limit: targets=targets[:args.limit]
    progress_path=ROOT/"progresso-render.json"
    try:
        previous=json.loads(progress_path.read_text())
    except (OSError, json.JSONDecodeError):
        previous=[]
    results={row["slug"]:row for row in previous if isinstance(row,dict) and "slug" in row}
    for idx,product in enumerate(targets):
        if args.force:
            (ROOT/"entregas"/(product["slug"]+".mp4")).unlink(missing_ok=True)
            (ROOT/"entregas"/(product["slug"]+"-projeto.zip")).unlink(missing_ok=True)
        try:
            result=render(product,args.quality,do_check=args.check_all and idx==0)
        except Exception as error:
            result=f"error:{type(error).__name__}"
        results[product["slug"]]={"slug":product["slug"],"status":result}
        progress_path.write_text(json.dumps(list(results.values()),ensure_ascii=False,indent=2))
        print(product["slug"],result,flush=True)


if __name__=="__main__": main()
