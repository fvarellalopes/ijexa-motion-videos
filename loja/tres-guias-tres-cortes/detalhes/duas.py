from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ffmpeg"))
from montar import (ASSETS, BURGUNDY, FPS, H, INK, IVORY, VIOLET, W, cover, font,
                    full_portrait, load, photo, slide_reveal)


def detalhe(source, region, title, label, ink, center_y=.52):
    canvas = Image.new("RGB", (W, H), IVORY)
    photo(canvas, source, (0, 382, W, 1538), region, (.5, center_y))
    pen = ImageDraw.Draw(canvas)
    pen.text((132, 217), title, font=font(70), fill=ink)
    pen.text((134, 305), label, font=font(40, "sans"), fill=INK)
    pen.line((134, 369, 808, 369), fill="#b78d58", width=2)
    return canvas


def render():
    navalha = load("navalha-close.jpg")
    mulambo = load("mulambo-close.jpg")
    timeline = [
        (0, cover(navalha, mulambo), 0),
        (32, detalhe(navalha, (.06, .02, .94, .77), "MARIA NAVALHA",
                     "Contas facetadas e dados", BURGUNDY, .13), 8),
        (95, detalhe(mulambo, (.09, .08, .91, .76), "MARIA MULAMBO",
                     "Rosas roxas e contas pretas", VIOLET, .15), 0),
        (158, detalhe(navalha, (.22, .38, .78, .91), "MARIA NAVALHA",
                      "Chapéu e rosa vermelha", BURGUNDY), 7),
        (221, detalhe(mulambo, (.20, .51, .80, 1), "MARIA MULAMBO",
                      "Rosa preta e cruz", VIOLET, .68), 0),
        (284, full_portrait(load("navalha.jpg"), load("mulambo.jpg")), 11),
    ]
    out = ROOT / "entrega" / "duas-guias-com-detalhes.mp4"
    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
            "-i", "pipe:0", "-i", str(ASSETS / "duas.wav"),
            "-map", "0:v:0", "-map", "1:a:0", "-af", "atempo=0.666667,afade=t=out:st=11.35:d=0.5",
            "-shortest", "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-threads", "3",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as ffmpeg:
        assert ffmpeg.stdin
        frame_count = 356
        for index, (start, picture, transition) in enumerate(timeline):
            end = timeline[index+1][0] if index+1 < len(timeline) else frame_count
            frame = picture.tobytes()
            for offset in range(end-start):
                if offset < transition:
                    previous = timeline[index-1][1]
                    direction = 1 if index % 2 else -1
                    revealed = slide_reveal(previous, picture, (offset+1) / transition, direction)
                    ffmpeg.stdin.write(revealed.tobytes())
                else:
                    ffmpeg.stdin.write(frame)
        ffmpeg.stdin.close()
        if ffmpeg.wait():
            raise RuntimeError("O FFmpeg encerrou com erro.")


if __name__ == "__main__":
    render()
