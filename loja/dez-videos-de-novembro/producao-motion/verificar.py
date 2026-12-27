"""Verifica os sidecars, metadados e quadros extraídos dos MP4 entregues."""
from io import BytesIO
from pathlib import Path
import json
import math
import re
import subprocess
import sys

from PIL import Image, ImageChops, ImageDraw, ImageOps, ImageStat

BASE = Path(__file__).resolve().parent
JOB = BASE.parent
DELIVERY = JOB / "entregas"
STAGE_Y, STAGE_WIDTH, STAGE_HEIGHT = 305, 1080, 850
SAMPLE_FPS = 30


def run(*args):
    return subprocess.check_output(list(args), stderr=subprocess.PIPE)


def inspect_streams(path, expected, width, height):
    result = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format",
                            "-of", "json", str(path)))
    video, audio = result["streams"]
    assert (video["codec_name"], video["width"], video["height"], video["pix_fmt"]) == (
        "h264", width, height, "yuv420p"), path
    assert video["r_frame_rate"] == "30/1" and int(video["nb_frames"]) == round(expected*SAMPLE_FPS), path
    assert audio["codec_name"] == "aac" and float(audio["duration"]) >= expected - .1, path
    assert abs(float(result["format"]["duration"])-expected) < .05, path
    return path.stat().st_size


def decode_frame(path, at, width=360, height=640):
    result = run("ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{at:.6f}",
                 "-threads", "1", "-i", str(path), "-frames:v", "1",
                 "-vf", f"scale={width}:{height}:flags=lanczos",
                 "-pix_fmt", "rgb24", "-f", "image2pipe", "-vcodec", "png", "-threads", "1", "-")
    with Image.open(BytesIO(result)) as frame:
        return frame.copy()


def scene_similarity(im, plan, src, at):
    ratio = im.width / STAGE_WIDTH
    width, height = im.width, round(STAGE_HEIGHT * ratio)
    canvas = Image.new("RGB", (width, height), plan["fundo"])
    progress = (at - plan["inicio"]) / (plan["fim"] - plan["inicio"])
    progress = math.sin(max(0, min(progress, 1)) * math.pi / 2)
    if plan["tipo"] == "detail":
        factor = 1.018 + (1.064-1.018)*progress
        scaled_shape = (round(width * factor), round(height * factor))
        expected = ImageOps.fit(src, scaled_shape, method=Image.Resampling.LANCZOS)
    else:
        factor = .997 + (1.012-.997)*progress
        scaled_shape = (round(width*factor), round(height*factor))
        expected = ImageOps.contain(src, scaled_shape, method=Image.Resampling.LANCZOS)
    canvas.paste(expected, ((width-expected.width)//2, (height-expected.height)//2))
    y = round(STAGE_Y*ratio)
    actual = im.crop((0, y, width, y+height))
    d = ImageChops.difference(actual.resize((64,50)), canvas.resize((64,50)))
    return sum(ImageStat.Stat(d).mean) / 3


def save_sheet(path, frames, columns=3):
    w, h = frames[0][1].size
    label_height = 22
    rows = math.ceil(len(frames) / columns)
    canvas = Image.new("RGB", (w * min(columns,len(frames)), (h+label_height) * rows), "#ebe6dc")
    draw = ImageDraw.Draw(canvas)
    for idx, (label, shot) in enumerate(frames):
        x, y = idx % columns * w, idx // columns * (h+label_height)
        draw.text((x+6,y+4), label, fill="#1e1914")
        canvas.paste(shot, (x, y+label_height))
    canvas.save(path, quality=93, subsampling=0)


def exact_caption_text(path, sep):
    text = path.read_text()
    blocks = [b for b in text.strip().split("\n\n") if b.strip() != "WEBVTT"]
    expected = re.compile(rf"^\d\d:\d\d:\d\d{sep}\d\d\d --> \d\d:\d\d:\d\d{sep}\d\d\d$")
    for index, block in enumerate(blocks, 1):
        lines = block.splitlines()
        assert lines[0] == str(index) and expected.match(lines[1]) and 3 <= len(lines) <= 4, path
    return " ".join(" ".join(b.splitlines()[2:]) for b in blocks)


def verify(script, full_decode):
    ident = script["id"]
    folder = BASE / "projetos" / ident
    master, = DELIVERY.glob(f"{ident}-*-1080.mp4")
    stem = master.name.removesuffix("-1080.mp4")
    light = DELIVERY / f"{stem}-720.mp4"
    montage = json.loads((folder / "montagem.json").read_text())
    duration = montage["duracao"]
    master_size = inspect_streams(master, duration, 1080,1920)
    light_size = inspect_streams(light, duration, 720,1280)
    assert light_size < master_size
    speech = " ".join([line for p in script["sequencia"] for line in p["locucao"]] + [script["cta"]["locucao"]])
    assert exact_caption_text(DELIVERY / f"{stem}.srt", ",") == speech
    assert exact_caption_text(DELIVERY / f"{stem}.vtt", r"\.") == speech
    assert all(0 <= start < end <= duration for start,end,_ in montage["legendas"])
    assert montage["cta"] == script["cta"]
    assert montage["fim_inicio"] <= duration-3.0
    shots, errors = [], []
    for number, plan in enumerate(montage["planos"], 1):
        # Check the cut is made before taking its new photograph.
        mid = (plan["inicio"]+plan["fim"]) / 2
        src_file = folder / "assets" / plan["arquivo"]
        with Image.open(src_file) as source:
            for at, index in [(math.ceil(plan["inicio"]*30+0.01)/30,0),
                              (round(mid*30)/30,1),
                              ((math.ceil(plan["fim"]*30)-2)/30,2)]:
                # FFmpeg seeks to the first frame at or after the requested timestamp.
                seek = max(0, at-0.0002)
                frame = decode_frame(master, seek)
                err = scene_similarity(frame, plan, source, at)
                errors.append(err)
                assert err < 12, (ident, number, round(at,3), round(err,1))
                if index == 1:
                    shots.append((f"{mid:04.1f} s  Plano {number}  {'Inteira' if plan['tipo']=='whole' else 'Detalhe'}", frame))
    cta_at = montage["fim_inicio"] + 1.
    shots.append((f"{cta_at:.1f} s  CTA", decode_frame(master, cta_at)))
    save_sheet(BASE / "qa" / f"{ident}-mp4-planos-360.jpg", shots, columns=3 if len(shots)<=6 else 4)
    captions = []
    for start,end,lines in montage["legendas"]:
        at = (start+end)/2
        frame = decode_frame(master,at)
        captions.append((f"{at:04.1f} s",frame.crop((0,381,360,445))))
    save_sheet(BASE / "qa" / f"{ident}-mp4-legendas-360.jpg", captions, columns=3)
    # Check that the 720 export visually matches the master at the closing CTA.
    comparison = ImageChops.difference(decode_frame(master, cta_at), decode_frame(light, cta_at))
    assert sum(ImageStat.Stat(comparison).mean) / 3 < 3
    if full_decode:
        for target in [master, light]:
            run("ffmpeg", "-v", "error", "-xerror", "-threads", "1", "-i", str(target),
                "-map", "0:v", "-map", "0:a", "-f", "null", "-")
    result = dict(id=ident, titulo=script["titulo"], nome=stem, duracao=duration,
                  master_bytes=master_size, leve_bytes=light_size, planos=len(montage["planos"]),
                  legendas=len(montage["legendas"]), diferenca_max=round(max(errors),2),
                  cta=montage["cta"]["link"], decodificado=full_decode)
    print(json.dumps(result, ensure_ascii=False), flush=True)
    (BASE/"qa"/f"{ident}-verificacao.json").write_text(json.dumps(result,ensure_ascii=False,indent=2))


def main():
    scripts = json.loads((JOB / "roteiros.json").read_text())
    chosen = set(sys.argv[1:]) - {"--decode"}
    for script in scripts:
        if not chosen or script["id"] in chosen:
            verify(script, "--decode" in sys.argv[1:])


if __name__ == "__main__":
    main()
