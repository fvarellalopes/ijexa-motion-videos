from pathlib import Path
import shutil
import wave

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "hyperframes" / "assets"
SOURCE = ROOT.parent / "svg-vector-marias-v1" / "input"
FONT_DIR = Path("/usr/share/fonts/opentype/urw-base35")
PHOTOS = {
    "navalha": "maria-navalha-01",
    "navalha-close": "maria-navalha-06",
    "mulambo-close": "maria-mulambo-01",
    "mulambo": "maria-mulambo-02",
}


def isolate_mannequin(photo):
    """Remove near-white background while protecting details inside the bust."""
    rgb = np.asarray(photo, dtype=np.float32)
    low = rgb.min(axis=2)
    chroma = rgb.max(axis=2) - low
    body = ndimage.binary_fill_holes(
        ndimage.binary_closing(rgb.mean(axis=2) < 105, iterations=3)
    )
    difference = np.maximum((246 - low) / 45, (chroma - 7) / 14)
    alpha = np.clip(difference, 0, 1)
    supported = ndimage.binary_dilation(alpha > 0.7, iterations=2)
    alpha = np.where(body, 1, np.where(supported, alpha, 0))
    return Image.fromarray(np.dstack((rgb, alpha * 255)).astype(np.uint8))


def make_score(name, duration, cues, base):
    rate = 48000
    rng = np.random.default_rng(718)
    t = np.arange(round(rate * duration)) / rate
    mix = np.zeros((len(t), 2))
    for channel in range(2):
        phase = channel * 0.34
        for ratio, level in ((1, 0.055), (1.5, 0.035), (2.003, 0.019)):
            mix[:, channel] += level * np.sin(2 * np.pi * base * ratio * t + phase)
        mix[:, channel] *= (0.6 + 0.4 * np.sin(t * 0.65 + phase) ** 2)
    for time, note, level, pan in cues:
        start = round(time * rate)
        n = min(round(rate * 1.1), len(t) - start)
        s = np.arange(n) / rate
        strike = np.minimum(s / .008, 1)
        tone = np.sin(2 * np.pi * note * s) * np.exp(-s * 7)
        tone += .25 * np.sin(2 * np.pi * note * 2.68 * s) * np.exp(-s * 16)
        texture = .16 * rng.normal(size=n) * np.exp(-s * 58)
        mix[start:start+n] += ((tone + texture) * strike * level)[:, None] * [1-pan, pan]
    mix *= (np.minimum(t / .055, 1) * np.clip((duration - t) / .42, 0, 1))[:, None]
    with wave.open(str(ASSETS / f"{name}.wav"), "wb") as audio:
        audio.setparams((2, 2, rate, 0, "NONE", "not compressed"))
        audio.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    for name, source in PHOTOS.items():
        with Image.open(SOURCE / f"{source}-2048.png") as photo:
            photo = photo.convert("RGB")
            photo.thumbnail((1536, 1536), Image.Resampling.LANCZOS)
            photo.save(ASSETS / f"{name}.jpg", quality=96, subsampling=0)
            if not name.endswith("-close"):
                isolate_mannequin(photo).save(ASSETS / f"{name}-recorte.png")
    for name, source in {
        "serif.otf": "NimbusRoman-Regular.otf",
        "italico.otf": "NimbusRoman-Italic.otf",
        "sans.otf": "NimbusSans-Regular.otf",
        "estreita.otf": "NimbusSansNarrow-Bold.otf",
    }.items():
        shutil.copyfile(FONT_DIR / source, ASSETS / name)
    make_score("navalha", 10.8, [(0.02, 112, .32, .48), (1.85, 331, .18, .35),
               (3.32, 222, .24, .62), (4.98, 165, .28, .48), (8.02, 248, .19, .62)], 55)
    make_score("mulambo", 9.6, [(0.02, 164, .29, .6), (1.54, 246, .24, .32),
               (3.0, 110, .28, .6), (4.46, 82, .34, .46), (7.23, 219, .14, .7)], 41.2)
    make_score("duas", 8.0, [(time, note, level, pan) for time, note, level, pan in [
        (0.02, 110, .38, .5), (.7, 440, .16, .72), (1.4, 131, .31, .35),
        (2.1, 392, .17, .63), (2.8, 98, .38, .48), (3.5, 330, .2, .32),
        (4.2, 110, .36, .55), (4.9, 494, .15, .68), (5.6, 82, .4, .52),
        (6.3, 165, .17, .35), (7, 247, .13, .64)]], 49)
