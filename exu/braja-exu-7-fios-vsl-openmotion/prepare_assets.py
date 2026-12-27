from pathlib import Path
from PIL import Image, ImageOps
import shutil

ROOT = Path(__file__).resolve().parent
ORIGINALS = ROOT / "assets" / "originais"
USE = ROOT / "assets" / "uso"
USE.mkdir(parents=True, exist_ok=True)

# The source photo stays untouched in assets/originais. This copy is upright,
# resized for a vertical master, and saved without EXIF/GPS metadata.
source = Image.open(ORIGINALS / "05-braja-exu-final.jpg")
photo = ImageOps.exif_transpose(source).convert("RGB")
photo.thumbnail((2400, 3200), Image.Resampling.LANCZOS)
photo.save(USE / "foto-real-inteira.jpg", "JPEG", quality=94, optimize=True)

# Keep the product-page images as faithful still references for detail shots.
for src, dst in [
    ("01-braja-exu-hero.png", "foto-site-frente.png"),
    ("03-braja-exu-detail.png", "foto-site-detalhes.png"),
    ("04-braja-exu-pingentes.png", "foto-site-pingentes.png"),
]:
    shutil.copy2(ORIGINALS / src, USE / dst)

print("Prepared local copies:")
for path in sorted(USE.iterdir()):
    with Image.open(path) as image:
        print(f"{path.name}: {image.width}x{image.height}, {path.stat().st_size} bytes")
