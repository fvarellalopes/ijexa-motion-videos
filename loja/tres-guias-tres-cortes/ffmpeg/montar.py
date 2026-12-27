from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "hyperframes" / "assets"
OUT = ROOT / "entrega" / "navalha-e-mulambo-montagem.mp4"
W, H, FPS = 1080, 1920, 30
IVORY = "#fff7eb"
INK = "#2e221b"
BURGUNDY = "#50172a"
VIOLET = "#25172d"


def font(size, face="estreita"):
    return ImageFont.truetype(str(ASSETS / f"{face}.otf"), size)


def credit(canvas, xy, name, size=30, color=IVORY, anchor="la"):
    ImageDraw.Draw(canvas).text(xy, name, font=font(size, "sans"), fill=color, anchor=anchor)


def load(name):
    return Image.open(ASSETS / name).convert("RGB")


def photo(canvas, source, box, region=None, focus=(.5, .5)):
    if region:
        source = source.crop(tuple(round(value * source.width) for value in region))
    x, y, w, h = box
    crop = ImageOps.fit(source, (w, h), Image.Resampling.LANCZOS, centering=focus)
    canvas.paste(crop, (x, y))


def panels(top, bottom, reverse=False):
    canvas = Image.new("RGB", (W, H), VIOLET if reverse else BURGUNDY)
    photo(canvas, top, (0, 0, W, 789), (.10, .10, .90, .66), (.5, .3))
    photo(canvas, bottom, (0, 1010, W, 910), (.15, .43, .85, .99), (.5, .86))
    return canvas


def detail(source, region, color, title, reverse=False):
    canvas = Image.new("RGB", (W, H), IVORY)
    photo(canvas, source, (0, 336, W, 1584), region, (.5, .62 if reverse else .52))
    d = ImageDraw.Draw(canvas)
    d.text((132, 226), title, font=font(78), fill=color)
    d.line((134, 321, 798, 321), fill="#b78d58", width=2)
    return canvas


def full_portrait(nav, mul):
    canvas = Image.new("RGB", (W, H), "#fffcf7")
    # Original pale-background photographs. The photo edge dissolves into the paper only.
    for item, center, bounds in ((nav, 295, (.15, .85)), (mul, 785, (.22, .78))):
        cropped = item.crop((round(bounds[0]*item.width), 0, round(bounds[1]*item.width), item.height))
        picture = ImageOps.contain(cropped, (474, 696), Image.Resampling.LANCZOS)
        width, height = picture.size
        mask = Image.new("L", picture.size)
        pixels = mask.load()
        for y in range(height):
            for i in range(width):
                pixels[i, y] = min(255, round(255 * min(y, height-1-y, i, width-1-i) / 13))
        canvas.paste(picture, (center-width//2, 343), mask)
    d = ImageDraw.Draw(canvas)
    d.text((540, 220), "Duas guias.", font=font(114, "serif"), fill=INK, anchor="ma")
    d.text((295, 1043), "Maria Navalha", font=font(46, "serif"), fill=INK, anchor="ma")
    d.text((785, 1043), "Maria Mulambo", font=font(46, "serif"), fill=INK, anchor="ma")
    d.line((250, 1100, 830, 1100), fill="#bb9557", width=2)
    credit(canvas, (540, 1134), "CONTAS DE IJEXÁ", color=INK, anchor="ma")
    return canvas


def cover(top, bottom, reverse=False):
    canvas = panels(top, bottom, reverse)
    d = ImageDraw.Draw(canvas)
    d.text((540, 830), "Duas guias." if not reverse else "Mulambo / Navalha",
           font=font(116 if not reverse else 94, "serif"), fill=IVORY, anchor="ma")
    return canvas


def slide_reveal(previous, following, fraction, direction):
    frame = previous.copy()
    eased = 1 - (1 - fraction) ** 4
    extent = round(eased * W)
    left = 0 if direction == 1 else W - extent
    frame.paste(following.crop((left, 0, left + extent, H)), (left, 0))
    return frame


def render():
    nav, nav_close = load("navalha.jpg"), load("navalha-close.jpg")
    mul, mul_close = load("mulambo.jpg"), load("mulambo-close.jpg")
    timeline = [
        (0, cover(nav_close, mul_close), 0),
        (21, detail(nav_close, (.11, .11, .90, .94), BURGUNDY, "MARIA NAVALHA"), 7),
        (42, detail(mul_close, (.10, .04, .91, .95), VIOLET, "MARIA MULAMBO", True), 0),
        (63, cover(mul_close, nav_close, True), 6),
        (84, detail(nav_close, (.27, .30, .73, .98), BURGUNDY, "MARIA NAVALHA", True), 0),
        (105, detail(mul_close, (.26, .39, .74, .99), VIOLET, "MARIA MULAMBO"), 0),
        (126, cover(nav_close, mul_close), 8),
        (147, detail(mul_close, (.10, .09, .90, .88), VIOLET, "MARIA MULAMBO", True), 0),
        (168, full_portrait(nav, mul), 11),
    ]
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
               "-i", str(ASSETS / "duas.wav"), "-map", "0:v:0", "-map", "1:a:0",
               "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-threads", "4",
               "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(OUT)]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        assert encoder.stdin
        for index, (start, picture, transition) in enumerate(timeline):
            end = timeline[index + 1][0] if index + 1 < len(timeline) else 240
            still = picture.tobytes()
            for offset in range(end - start):
                if offset < transition:
                    previous = timeline[index - 1][1]
                    direction = 1 if index % 2 else -1
                    encoder.stdin.write(slide_reveal(previous, picture, (offset + 1) / transition, direction).tobytes())
                else:
                    encoder.stdin.write(still)
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("O FFmpeg encerrou com erro.")


if __name__ == "__main__":
    render()
